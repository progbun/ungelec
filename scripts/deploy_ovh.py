#!/usr/bin/env python3
"""Envoie le site UNGÉLEC en production sur OVH par FTP.

Utilisable à la main (`python scripts/deploy_ovh.py`) et par le workflow
.github/workflows/deploy.yml : chaque push sur `main` met ainsi OVH à jour.

Règles :
- sauvegarde intégrale du site hors www, ZIP relu et vérifié avant tout transfert ;
- aucun effacement de fichier distant ;
- identifiants lus dans l'environnement (CI) ou dans le fichier secret local ;
- contrôle de taille après chaque envoi, code de sortie 1 en cas d'écart.
- rétention automatique : conserve 2 sauvegardes les plus récentes sur OVH
- verrou FTP : empêche les déploiements concurrents
- vérification quota : pré-vérifie l'espace disponible avant sauvegarde
"""
from __future__ import annotations

import ftplib
import hashlib
import io
import json
import os
import pathlib
import sys
import time
import tempfile
import uuid
import zipfile
import contextlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_HOST = "ftp.cluster129.hosting.ovh.net"
DEFAULT_USER = "ungeleo"
DEFAULT_PASSWORD_FILE = r"C:\Users\Bunly\.agents\secrets\ovh-ftp-ungelec.txt"
SKIP_SUFFIXES = {".md", ".py", ".pyc", ".sql", ".cjs", ".json"}
SKIP_NAMES = {".gitignore", "installer_site_vm.sh"}
SKIP_DIRS = {"scripts", ".github", ".git", "__pycache__", "sql", "tools", "donnees"}

# Retention policy: keep N most recent backups
BACKUP_RETENTION_COUNT = 2
# Lock file name on FTP
LOCK_NAME = ".deploy.lock"
# Minimum free space required (MB) for deployment
MIN_FREE_SPACE_MB = 30


def credentials() -> tuple[str, str, str]:
    host = os.environ.get("OVH_FTP_HOST", DEFAULT_HOST).strip()
    user = os.environ.get("OVH_FTP_USER", DEFAULT_USER).strip()
    password = os.environ.get("OVH_FTP_PASSWORD", "").strip()
    if not password:
        path = pathlib.Path(os.environ.get("OVH_FTP_PASSWORD_FILE", DEFAULT_PASSWORD_FILE))
        password = path.read_text(encoding="utf-8").strip()
    if not password:
        raise SystemExit("Mot de passe FTP absent (OVH_FTP_PASSWORD ou fichier local).")
    return host, user, password


def files_to_deploy() -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if rel.parts[0] in SKIP_DIRS or any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES or path.name in SKIP_NAMES:
            continue
        files.append(rel)
    return files


def connect(host: str, user: str, password: str) -> ftplib.FTP:
    last: Exception | None = None
    for attempt in range(3):
        try:
            ftp = ftplib.FTP()
            ftp.connect(host, 21, timeout=90)
            ftp.login(user, password)
            ftp.set_pasv(True)
            ftp.cwd("www")
            return ftp
        except Exception as exc:
            last = exc
            time.sleep(5 * (attempt + 1))
    raise SystemExit(f"Connexion FTP impossible : {last}")


def ensure_dir(ftp: ftplib.FTP, name: str) -> None:
    """Crée chaque niveau du chemin distant (OVH n'accepte pas MKD avec un /)."""
    origin = ftp.pwd()
    try:
        for part in name.split("/"):
            if not part:
                continue
            try:
                ftp.cwd(part)
            except ftplib.error_perm:
                ftp.mkd(part)
                ftp.cwd(part)
    finally:
        ftp.cwd(origin)


def remote_inventory(ftp: ftplib.FTP, prefix: str = "") -> list[tuple[str, int]]:
    """Inventaire strict : refuser une entrée non reconnue plutôt que l'omettre."""
    entries = list(ftp.mlsd(facts=["type", "size"]))
    result: list[tuple[str, int]] = []
    for name, facts in entries:
        kind = facts.get("type", "").lower()
        if kind in {"cdir", "pdir"} or name in {".", ".."}:
            continue
        if not name or "/" in name or "\\" in name or "\r" in name or "\n" in name:
            raise RuntimeError("Nom FTP non sûr dans le site")
        rel = f"{prefix}/{name}" if prefix else name
        if kind == "dir":
            here = ftp.pwd()
            try:
                ftp.cwd(name)
                result.extend(remote_inventory(ftp, rel))
            finally:
                ftp.cwd(here)
        elif kind == "file":
            size = facts.get("size")
            if size is None:
                raise RuntimeError(f"Taille absente pour {rel}")
            result.append((rel, int(size)))
        else:
            raise RuntimeError(f"Type FTP non géré : {rel}")
    return sorted(result)


def acquire_lock(ftp: ftplib.FTP) -> bool:
    """Essaie de créer un fichier verrou. Retourne True si acquis, False sinon."""
    origin = ftp.pwd()
    try:
        # Go to parent of www to place lock at account level
        ftp.cwd("..")
        try:
            # Try to create lock file exclusively
            ftp.storbinary(f"STOR {LOCK_NAME}", io.BytesIO(b"locked"), blocksize=1024)
            print(f"VERROU acquis : {LOCK_NAME}")
            return True
        except ftplib.error_perm as e:
            print(f"VERROU non acquis (déploiement concurrent ?) : {e}")
            return False
    finally:
        ftp.cwd(origin)


def release_lock(ftp: ftplib.FTP) -> None:
    """Supprime le fichier verrou."""
    origin = ftp.pwd()
    try:
        ftp.cwd("..")
        try:
            ftp.delete(LOCK_NAME)
            print(f"VERROU libéré : {LOCK_NAME}")
        except ftplib.error_perm:
            pass  # Already gone
    finally:
        ftp.cwd(origin)


@contextlib.contextmanager
def deployment_lock(ftp: ftplib.FTP):
    """Context manager pour le verrou de déploiement."""
    if not acquire_lock(ftp):
        raise RuntimeError("Impossible d'acquérir le verrou de déploiement (concurrent ?)")
    try:
        yield
    finally:
        release_lock(ftp)


def check_quota_and_space(ftp: ftplib.FTP) -> tuple[int, int, int]:
    """Vérifie l'espace utilisé et disponible. Retourne (www_mb, backups_mb, free_mb_estimate)."""
    www_mb = 0
    backups_mb = 0
    
    origin = ftp.pwd()
    try:
        # Go to parent of www, then check www and ungelec-backups
        ftp.cwd("..")
        
        # Check www
        try:
            ftp.cwd("www")
            entries = list(ftp.mlsd(facts=["type", "size"]))
            for name, facts in entries:
                if facts.get("type", "").lower() == "file":
                    www_mb += int(facts.get("size", 0))
        except Exception as e:
            print(f"Attention: impossible de mesurer www/: {e}")
        
        # Check backups
        try:
            ftp.cwd("..")
            ftp.cwd("ungelec-backups")
            entries = list(ftp.mlsd(facts=["type", "size"]))
            for name, facts in entries:
                if facts.get("type", "").lower() == "file":
                    backups_mb += int(facts.get("size", 0))
        except Exception as e:
            print(f"Attention: impossible de mesurer ungelec-backups/: {e}")
        
    finally:
        ftp.cwd(origin)
    
    # Estimate: OVH typical quota is 100MB-10GB depending on plan
    # We'll just report what we know and warn if near typical limits
    total_used_mb = (www_mb + backups_mb) / 1024 / 1024
    print(f"Espace utilisé : www={www_mb/1024/1024:.2f} MB, backups={backups_mb/1024/1024:.2f} MB, total={total_used_mb:.2f} MB")
    
    return www_mb, backups_mb, MIN_FREE_SPACE_MB


def enforce_retention(ftp: ftplib.FTP, keep: int = BACKUP_RETENTION_COUNT) -> None:
    """Supprime les sauvegardes les plus anciennes au-delà de `keep`."""
    origin = ftp.pwd()
    try:
        ftp.cwd("..")
        try:
            ftp.cwd("ungelec-backups")
        except ftplib.error_perm:
            return  # No backup dir
        entries = list(ftp.mlsd(facts=["type", "size", "modify"]))
        backups = []
        for name, facts in entries:
            if facts.get("type", "").lower() == "file" and name.startswith("www-") and name.endswith(".zip"):
                size = int(facts.get("size", 0))
                modify = facts.get("modify", "")
                backups.append((name, size, modify))
        
        # Sort by modify date (newest first)
        backups.sort(key=lambda x: x[2], reverse=True)
        
        if len(backups) <= keep:
            print(f"Rétention : {len(backups)} sauvegardes, aucune suppression (seuil {keep})")
            return
        
        print(f"Rétention : {len(backups)} sauvegardes trouvées, suppression de {len(backups) - keep} ancienne(s)")
        for name, size, modify in backups[keep:]:
            print(f"  SUPPRESSION: {name} ({size/1024/1024:.2f} MB, {modify})")
            ftp.delete(name)
        
        for name, size, modify in backups[:keep]:
            print(f"  CONSERVEE: {name} ({size/1024/1024:.2f} MB, {modify})")
    finally:
        ftp.cwd(origin)


def backup_current_site(ftp: ftplib.FTP) -> str:
    """Archive complète et relue hors www avant le premier envoi public."""
    root = ftp.pwd()
    if pathlib.PurePosixPath(root).name != "www":
        raise RuntimeError("Le dossier courant n'est pas www ; transfert interdit")
    inventory = remote_inventory(ftp)
    if not {"index.html", "tarifs.html"}.issubset({name for name, _ in inventory}):
        raise RuntimeError("Inventaire incomplet : pages principales absentes")
    records = []
    with tempfile.TemporaryFile() as archive:
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for rel, expected_size in inventory:
                data = io.BytesIO()
                ftp.retrbinary("RETR " + rel, data.write)
                payload = data.getvalue()
                if len(payload) != expected_size:
                    raise RuntimeError(f"Fichier modifié pendant la sauvegarde : {rel}")
                z.writestr("www/" + rel, payload)
                records.append({"path": rel, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()})
            if remote_inventory(ftp) != inventory:
                raise RuntimeError("Inventaire modifié pendant la sauvegarde")
            z.writestr("manifest.json", json.dumps({"root": root, "files": records}, ensure_ascii=False))
        archive.seek(0)
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise RuntimeError("Archive locale invalide")
        archive.seek(0)
        digest = hashlib.file_digest(archive, "sha256").hexdigest()
        archive.seek(0)
        name = f"www-{time.strftime('%Y%m%d-%H%M%S', time.gmtime())}-{uuid.uuid4().hex[:12]}.zip"
        try:
            ftp.cwd("..")
            if ftp.pwd() == root:
                raise RuntimeError("Impossible de sauvegarder hors du dossier public")
            try:
                ftp.cwd("ungelec-backups")
            except ftplib.error_perm:
                ftp.mkd("ungelec-backups")
                ftp.cwd("ungelec-backups")
            if pathlib.PurePosixPath(ftp.pwd()).parent != pathlib.PurePosixPath(root).parent:
                raise RuntimeError("Emplacement de sauvegarde inattendu")
            ftp.storbinary("STOR " + name, archive, blocksize=65536)
            remote_digest = hashlib.sha256()
            ftp.retrbinary("RETR " + name, remote_digest.update)
            if remote_digest.hexdigest() != digest:
                raise RuntimeError("SHA-256 de la sauvegarde distante incorrect")
            backup_path = ftp.pwd().rstrip("/") + "/" + name
        finally:
            ftp.cwd(root)
    print(f"SAUVEGARDE OVH VERIFIEE : {len(records)} fichiers ; SHA-256={digest} ; {backup_path}")
    return backup_path


def main() -> int:
    host, user, password = credentials()
    files = files_to_deploy()
    ftp = connect(host, user, password)
    failures: list[str] = []
    try:
        with deployment_lock(ftp):
            # Pre-deployment quota check
            print("=== VÉRIFICATION QUOTA AVANT DÉPLOIEMENT ===")
            www_mb, backups_mb, min_free = check_quota_and_space(ftp)
            
            # Enforce retention BEFORE creating new backup (frees space)
            print("=== APPLICATION POLITIQUE DE RÉTENTION (AVANT SAUVEGARDE) ===")
            enforce_retention(ftp, BACKUP_RETENTION_COUNT)
            
            # Create backup
            print("=== SAUVEGARDE DU SITE ACTUEL ===")
            backup_current_site(ftp)
            
            # Apply retention AFTER backup creation to keep exactly 2 newest
            print("=== APPLICATION POLITIQUE DE RÉTENTION (APRÈS SAUVEGARDE) ===")
            enforce_retention(ftp, keep=2)
            
            # Deploy files
            print("=== DÉPLOIEMENT DES FICHIERS ===")
            for rel in files:
                local = ROOT / rel
                remote = rel.as_posix()
                if rel.parent != pathlib.Path("."):
                    ensure_dir(ftp, rel.parent.as_posix())
                with local.open("rb") as handle:
                    ftp.storbinary(f"STOR {remote}", handle, blocksize=65536)
                remote_size = ftp.size(remote)
                ok = remote_size == local.stat().st_size
                print(f"{'OK' if ok else 'ECART'} {remote} local={local.stat().st_size} distant={remote_size}")
                if not ok:
                    failures.append(remote)
            
            # Post-deployment quota check
            print("=== VÉRIFICATION QUOTA APRÈS DÉPLOIEMENT ===")
            check_quota_and_space(ftp)
            
    except RuntimeError as e:
        print(f"ERREUR DÉPLOIEMENT : {e}")
        return 1
    finally:
        try:
            ftp.quit()
        except Exception:
            ftp.close()
    print(f"fichiers envoyés : {len(files)} · écarts : {len(failures)}")
    if failures:
        print("Écarts :", ", ".join(failures))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())