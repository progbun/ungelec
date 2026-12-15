#!/usr/bin/env python3
"""Envoie le site UNGÉLEC en production sur OVH par FTP.

Utilisable à la main (`python scripts/deploy_ovh.py`) et par le workflow
.github/workflows/deploy.yml : chaque push sur `main` met ainsi OVH à jour.

Règles :
- envoi uniquement, aucune suppression de fichier distant ;
- identifiants lus dans l'environnement (CI) ou dans le fichier secret local ;
- contrôle de taille après chaque envoi, code de sortie 1 en cas d'écart.
"""
from __future__ import annotations

import ftplib
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_HOST = "ftp.cluster129.hosting.ovh.net"
DEFAULT_USER = "ungeleo"
DEFAULT_PASSWORD_FILE = r"C:\Users\Bunly\.agents\secrets\ovh-ftp-ungelec.txt"
SKIP_SUFFIXES = {".md", ".py", ".pyc", ".sql", ".cjs", ".json"}
SKIP_NAMES = {".gitignore", "installer_site_vm.sh"}
SKIP_DIRS = {"scripts", ".github", ".git", "__pycache__", "sql", "tools", "donnees"}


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


def main() -> int:
    host, user, password = credentials()
    files = files_to_deploy()
    ftp = connect(host, user, password)
    failures: list[str] = []
    try:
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
