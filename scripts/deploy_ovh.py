#!/usr/bin/env python3
"""Envoie le site UNGÉLEC en production sur OVH par FTP.

Utilisable à la main (`python scripts/deploy_ovh.py`) et par le workflow
.github/workflows/deploy.yml : chaque push sur `main` met ainsi OVH à jour.

Règles :
- sauvegarde intégrale du site hors www, ZIP relu et vérifié avant tout transfert ;
- aucun effacement de fichier distant ;
- identifiants lus dans l'environnement (CI) ou dans le fichier secret local ;
- contrôle de taille après chaque envoi, code de sortie 1 en cas d'écart.
"""
from __future__ import annotations

import argparse
import ftplib
import hashlib
import io
import json
import os
import pathlib
import re
import sys
import time
import tempfile
import uuid
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_HOST = "ftp.cluster129.hosting.ovh.net"
DEFAULT_USER = "ungeleo"
DEFAULT_PASSWORD_FILE = r"C:\Users\Bunly\.agents\secrets\ovh-ftp-ungelec.txt"
SKIP_SUFFIXES = {".md", ".py", ".pyc", ".sql", ".cjs", ".json"}
SKIP_NAMES = {".gitignore", "installer_site_vm.sh"}
SKIP_DIRS = {"scripts", ".github", ".git", "__pycache__", "sql", "tools", "donnees"}

# --- Exclusions de sécurité (jamais envoyées, jamais supprimées à distance) ---
EXCLUDE_DIRS = {"node_modules", "tests", ".pytest_cache", "__pycache__", "test-results"}
# Vraies pages en production portant le suffixe -preview.html : liste canonique.
# Toute autre *-preview.html est une maquette locale et reste hors production.
CANONICAL_PREVIEW_PAGES: set[str] = set()
# Fichiers de travail local (_*.png), journaux et artefacts d'audit.
EXCLUDE_FILE_PATTERNS = [
    re.compile(r"^_"),                  # brouillons/scratch : _s1.png, _check_phrase.png…
    re.compile(r"-preview\.html$"),     # maquettes locales, sauf liste canonique ci-dessus
    re.compile(r"\.log$"),
]


def is_excluded(rel: pathlib.PurePath) -> tuple[bool, str]:
    """Décide si un chemin du dépôt doit rester hors production (jamais effacé)."""
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        return True, f"exclusion de répertoire {next(p for p in rel.parts if p in EXCLUDE_DIRS)}/"
    if rel.name in CANONICAL_PREVIEW_PAGES:
        return False, ""
    for pattern in EXCLUDE_FILE_PATTERNS:
        if pattern.search(rel.name):
            return True, f"motif d'exclusion {pattern.pattern}"
    return False, ""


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
        skip_dir = rel.parts[0] in SKIP_DIRS or any(part in SKIP_DIRS for part in rel.parts)
        skip_fmt = path.suffix.lower() in SKIP_SUFFIXES or path.name in SKIP_NAMES
        if skip_dir or skip_fmt or is_excluded(rel)[0]:
            continue
        files.append(rel)
    return files


def deploy_plan(root: pathlib.Path) -> tuple[list[str], list[tuple[str, str]]]:
    """Plan déterministe : what would be sent, and what is excluded (with why)."""
    will_send: list[str] = []
    skipped: list[tuple[str, str]] = []
    for path in sorted(root.rglob("*"), key=lambda p: p.as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if rel.parts[0] in SKIP_DIRS or any(part in SKIP_DIRS for part in rel.parts):
            skipped.append((rel.as_posix(), f"répertoire ignoré ({rel.parts[0]})"))
            continue
        if path.suffix.lower() in SKIP_SUFFIXES or path.name in SKIP_NAMES:
            skipped.append((rel.as_posix(), "type/nom ignoré"))
            continue
        excluded, reason = is_excluded(rel)
        if excluded:
            skipped.append((rel.as_posix(), reason))
        else:
            will_send.append(rel.as_posix())
    return will_send, skipped


def dry_run(root: pathlib.Path) -> tuple[list[str], list[tuple[str, str]]]:
    """--dry-run : aucun contact réseau, aucun effacement, liste déterministe."""
    will_send, skipped = deploy_plan(root)
    print(f"DRY-RUN · {len(will_send)} fichier(s) serait envoyé s'il y en a un, {len(skipped)} exclu(s)")
    print("-- Seraient envoyés --")
    for rel in will_send:
        print(f"SEND {rel}")
    print("-- Ignorés (exclusions) --")
    for rel, reason in skipped:
        print(f"SKIP {rel} ({reason})")
    return will_send, skipped


def obsolete_remote_report(remote_files: list[str], local_files: set[str], root: pathlib.Path,
                           backup_path: str | None = None) -> pathlib.Path | None:
    """Liste les fichiers distants obsolètes dans un rapport ; ne supprime JAMAIS."""
    obsolete = sorted(p for p in remote_files if p not in local_files)
    if not obsolete:
        return None
    report = root / "distants-a-exclure-soumis-a-validation.md"
    lines = [
        "# Fichiers distants obsolètes — soumis à validation",
        "",
        "Aucun de ces fichiers n'a été supprimé ni modifié.",
        "Ils sont présentés à Bunly pour accord explicite avant toute décision.",
        "",
    ]
    if backup_path:
        lines += [f"Sauvegarde OVH vérifiée préalable : `{backup_path}`", ""]
    for rel in obsolete:
        lines.append(f"- `www/{rel}`")
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OBSOLETES DISTANTS (rapport, aucune suppression) : {report}")
    return report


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
        except Exception as exc:  # réseau capricieux : on retente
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
    parser = argparse.ArgumentParser(description="Déploiement FTP du site UNGÉLEC sur OVH.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Lister ce qui serait envoyé/ignoré sans aucun contact réseau.")
    args = parser.parse_args()
    if args.dry_run:
        dry_run(ROOT)
        return 0
    host, user, password = credentials()
    files = files_to_deploy()
    ftp = connect(host, user, password)
    failures: list[str] = []
    try:
        # Garde-fou : la sauvegarde OVH archivée ET vérifiée par SHA-256 doit être
        # obtenue AVANT le premier STOR de contenu (backup_current_site lève sinon).
        backup_path = backup_current_site(ftp)
        deployed: set[str] = set()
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
            deployed.add(remote)
        # Aucun effacement : les obsolètes distants sont seulement listés pour validation.
        obsolete_remote_report([rel for rel, _ in remote_inventory(ftp)], deployed, ROOT, backup_path)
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
