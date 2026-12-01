#!/usr/bin/env python3
"""Prépare le dossier publié par GitHub Pages : index.html avec le commit court et la date du build, sw.js avec le commit,
le manifeste, les icônes et versions/.

Bibliothèque standard seulement. Usage : python3 scripts/injecter_version.py --sortie site [--commit SHA] """
import argparse, datetime as dt, os, re, shutil, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo

RACINE = Path(__file__).resolve().parent.parent
MARQUEUR_SW = 'const CACHE = "oot-__COMMIT__";'
MARQUEURS = ('const BUILD_INFO = "__COMMIT__";', 'const BUILD_DATE = "__DATE__";')


def date_paris(instant: dt.datetime) -> str:
    """Date jj de l'instant en heure de Paris, au format ISO (aaaa-mm-jj). Un instant sans fuseau est refusé : il fausserait le jour."""
    if instant.tzinfo is None:
        raise ValueError("instant sans fuseau horaire")
    return instant.astimezone(ZoneInfo("Europe/Paris")).strftime("%Y-%m-%d")


def injecter(html: str, commit: str, date_iso: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{7}", commit):
        raise ValueError(f"commit court attendu (7 hexadécimaux) : {commit!r}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_iso):
        raise ValueError(f"date ISO attendue : {date_iso!r}")
    for m in MARQUEURS:
        # Un marqueur absent ou en double ferait afficher une mauvaise version sans que personne ne le voie.
        if html.count(m) != 1:
            raise ValueError(f"marqueur introuvable ou répété : {m}")
    html = html.replace(MARQUEURS[0], f'const BUILD_INFO = "{commit}";').replace(MARQUEURS[1], f'const BUILD_DATE = "{date_iso}";')
    if "__COMMIT__" in html or "__DATE__" in html:
        raise ValueError("marqueur restant après injection")
    return html


def injecter_sw(sw: str, commit: str) -> str:
    """Le nom du cache du service worker porte le commit : un nouveau déploiement change de cache et l'ancien est supprimé."""
    if not re.fullmatch(r"[0-9a-f]{7}", commit):
        raise ValueError(f"commit court attendu (7 hexadécimaux) : {commit!r}")
    if sw.count(MARQUEUR_SW) != 1:
        raise ValueError("marqueur du cache introuvable ou répété dans sw.js")
    sw = sw.replace(MARQUEUR_SW, f'const CACHE = "oot-{commit}";')
    if "__COMMIT__" in sw:
        raise ValueError("marqueur restant dans sw.js")
    return sw


def commit_court() -> str:
    sha = os.environ.get("GITHUB_SHA") or subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True, check=True).stdout.strip()
    return sha[:7]


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", required=True, type=Path)
    p.add_argument("--commit", default=None)
    p.add_argument("--instant", default=None, help="instant ISO 8601 avec fuseau (tests) ; sinon maintenant")
    a = p.parse_args(argv)
    instant = dt.datetime.fromisoformat(a.instant) if a.instant else dt.datetime.now(dt.timezone.utc)
    commit = a.commit or commit_court()
    html = injecter((RACINE / "index.html").read_text(encoding="utf-8"), commit, date_paris(instant))
    sw = injecter_sw((RACINE / "sw.js").read_text(encoding="utf-8"), commit)
    if a.sortie.exists():
        shutil.rmtree(a.sortie)
    a.sortie.mkdir(parents=True)
    (a.sortie / "index.html").write_text(html, encoding="utf-8")
    (a.sortie / "sw.js").write_text(sw, encoding="utf-8")
    shutil.copy(RACINE / "manifest.webmanifest", a.sortie / "manifest.webmanifest")
    shutil.copytree(RACINE / "icones", a.sortie / "icones")
    shutil.copytree(RACINE / "versions", a.sortie / "versions")
    (a.sortie / ".nojekyll").write_text("", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
