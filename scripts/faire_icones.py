#!/usr/bin/env python3
"""Fabrique les icônes de la PWA (« 100 % » et ZOOTR en Hylia Serif, la police du titre du site) dans icones/. À relancer seulement si le dessin change : les PNG sont commités.

Dépendance de développement : Playwright (déjà requise par tests/test_navigateur.py). CHROME_PATH vise un Chrome déjà installé."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

import re
SORTIE = Path(__file__).resolve().parent.parent / "icones"
INDEX = Path(__file__).resolve().parent.parent / "index.html"
# Couleurs du thème sombre de la page (fond et or), pour que l'icône ressemble à l'appli.
FOND, OR = "#0a1b17", "#e5c158"


def police_hylia():
    """@font-face de « Hylia Serif », reprise telle quelle de index.html : la police du titre du site, déjà embarquée, rien de téléchargé."""
    m = re.search(r'@font-face\s*\{\s*font-family: "Hylia Serif";.*?\}', INDEX.read_text(encoding="utf-8"), re.S)
    if not m:
        raise SystemExit("@font-face « Hylia Serif » introuvable dans index.html")
    return m.group(0)


def svg(taille, marge):
    # Une icône « maskable » est rognée par Android : le texte reste dans les 80 % centraux (marge plus grande).
    c = taille * (1 - 2 * marge)
    m = taille / 2
    f = 'font-family="Hylia Serif, Georgia, serif" fill="%s" text-anchor="middle"' % OR
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 {taille} {taille}">'
            f'<rect width="{taille}" height="{taille}" fill="{FOND}"/>'
            f'<text x="{m}" y="{m - c * 0.02:.0f}" font-size="{c * 0.30:.0f}" {f}>100%</text>'
            f'<rect x="{m - c * 0.28:.0f}" y="{m + c * 0.06:.0f}" width="{c * 0.56:.0f}" height="{max(2, c * 0.012):.0f}" fill="{OR}"/>'
            f'<text x="{m}" y="{m + c * 0.30:.0f}" font-size="{c * 0.20:.0f}" {f}>ZOOTR</text></svg>')


def main():
    SORTIE.mkdir(exist_ok=True)
    opts = {"args": ["--no-sandbox"]}
    if os.environ.get("CHROME_PATH"):
        opts["executable_path"] = os.environ["CHROME_PATH"]
    with sync_playwright() as p:
        b = p.chromium.launch(**opts)
        for nom, taille, marge in (("icone-192", 192, 0.08), ("icone-512", 512, 0.08), ("icone-maskable-512", 512, 0.18)):
            pg = b.new_page(viewport={"width": taille, "height": taille})
            pg.set_content(f'<style>{police_hylia()}</style><body style="margin:0">{svg(taille, marge)}</body>')
            pg.evaluate("document.fonts.load('20px \"Hylia Serif\"').then(() => document.fonts.ready)")
            pg.screenshot(path=str(SORTIE / f"{nom}.png"))
            pg.close()
        b.close()


if __name__ == "__main__":
    main()
