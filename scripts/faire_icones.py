#!/usr/bin/env python3
"""Fabrique les icônes de la PWA (monogramme « 100 % ») dans icones/. À relancer seulement si le dessin change : les PNG sont commités.

Dépendance de développement : Playwright (déjà requise par tests/test_navigateur.py). CHROME_PATH vise un Chrome déjà installé."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

SORTIE = Path(__file__).resolve().parent.parent / "icones"
# Couleurs du thème sombre de la page (fond et or), pour que l'icône ressemble à l'appli.
FOND, OR = "#0a1b17", "#e5c158"


def svg(taille, marge):
    # Une icône « maskable » est rognée par Android : le texte reste dans les 80 % centraux (marge plus grande).
    corps = taille * (1 - 2 * marge)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 {taille} {taille}">'
            f'<rect width="{taille}" height="{taille}" fill="{FOND}"/>'
            f'<text x="50%" y="53%" text-anchor="middle" dominant-baseline="middle" fill="{OR}" font-family="Arial, Helvetica, sans-serif" '
            f'font-weight="700" font-size="{corps * 0.30:.0f}">100 %</text></svg>')


def main():
    SORTIE.mkdir(exist_ok=True)
    opts = {"args": ["--no-sandbox"]}
    if os.environ.get("CHROME_PATH"):
        opts["executable_path"] = os.environ["CHROME_PATH"]
    with sync_playwright() as p:
        b = p.chromium.launch(**opts)
        for nom, taille, marge in (("icone-192", 192, 0.08), ("icone-512", 512, 0.08), ("icone-maskable-512", 512, 0.18)):
            pg = b.new_page(viewport={"width": taille, "height": taille})
            pg.set_content(f'<body style="margin:0">{svg(taille, marge)}</body>')
            pg.screenshot(path=str(SORTIE / f"{nom}.png"))
            pg.close()
        b.close()


if __name__ == "__main__":
    main()
