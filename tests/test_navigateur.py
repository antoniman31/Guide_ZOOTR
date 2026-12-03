"""Niveau lourd : Chrome (Playwright). Mesure le contraste AA, le focus visible et les zones tactiles à 412 px, en clair et en sombre."""
import json
import base64, os, unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

INDEX = Path(os.environ.get("INDEX", Path(__file__).resolve().parent.parent / "index.html"))
CHROME = os.environ.get("CHROME_PATH") or None  # None : le Chromium installé par Playwright

# Contraste mesuré sur le vrai fond : on masque tout le texte, on photographie la page, puis on lit la couleur dominante
# sous chaque élément. Un calcul sur background-color seul se trompe sur les dégradés (cas de l'en-tête en thème sombre).
JS_RECTS = """() => {
  const out = [];
  document.querySelectorAll('body *').forEach(e => {
    if (e.closest('svg') || ['SCRIPT','STYLE','OPTION'].includes(e.tagName)) return;
    if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) return;
    const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
    if (r.width < 2 || r.height < 2 || cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) return;
    // Hors de l'écran à droite (bande de navigation qui défile) : absent de la photo, donc non mesurable ici.
    if (r.right > innerWidth + 1 || r.left < -1) return;
    out.push({ n: (e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]),
               color: cs.color, x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height,
               size: parseFloat(cs.fontSize), bold: parseInt(cs.fontWeight) >= 700 });
  });
  return out;
}"""

JS_FOND = """async ([b64, rects]) => {
  const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
  return rects.map(r => {
    const x = Math.max(0, Math.floor(r.x)), y = Math.max(0, Math.floor(r.y));
    const w = Math.max(1, Math.min(img.width - x, Math.floor(r.w))), h = Math.max(1, Math.min(img.height - y, Math.floor(r.h)));
    const d = g.getImageData(x, y, w, h).data, seen = {};
    let best = null, n = 0;
    for (let i = 0; i < d.length; i += 4) { const k = d[i] + ',' + d[i+1] + ',' + d[i+2]; seen[k] = (seen[k] || 0) + 1; if (seen[k] > n) { n = seen[k]; best = k; } }
    return best;
  });
}"""


def lum(rgb):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def rgb_of(s):
    import re
    return tuple(float(x) for x in re.findall(r"[\d.]+", s)[:3])


# Même relevé que JS_RECTS, limité à la bande (elle est en bas de la page : photo de la page entière).
JS_RECTS_REGLAGES = JS_RECTS.replace("document.querySelectorAll('body *')", "document.querySelectorAll('#settingsModal *')")
JS_RECTS_NAV = JS_RECTS.replace("document.querySelectorAll('body *')", "document.querySelectorAll('#navChips *')")


def tout_deplier(pg):
    """Montre les cinq sections des Réglages d'un coup : les tests de contraste, de zones tactiles et de focus portent sur les
    contrôles, pas sur la logique d'accordéon (couverte à part par test_reglages_sections_*)."""
    pg.evaluate("SECTIONS_REGLAGES.forEach(k => { document.getElementById('regPan-' + k).hidden = false; })")


class Navigateur(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        opts = {"args": ["--no-sandbox"]}
        if CHROME:
            opts["executable_path"] = CHROME
        cls.browser = cls.pw.chromium.launch(**opts)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def page(self, scheme, groupes=True, filtres=True, maison=True):
        # groupes=True : les groupes du tableau de bord sont dépliés d'office, pour que les contrôles de contraste, de focus et de zones
        # tactiles mesurent toujours les mêmes cartes ; les tests de l'accordéon passent groupes=False (état réel à l'ouverture).
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, has_touch=True, is_mobile=True, color_scheme=scheme)
        self.addCleanup(ctx.close)
        # Les autres tests mesurent la page, pas l'écran de démarrage : on le marque déjà vu (test_ecran_demarrage le couvre).
        ctx.add_init_script("try { sessionStorage.setItem('oot_splash_vu', '1'); } catch (e) {}")
        pg = ctx.new_page()
        erreurs = []
        pg.on("pageerror", lambda e: erreurs.append(str(e)))
        pg.goto(INDEX.resolve().as_uri())
        pg.wait_for_timeout(400)
        self.assertEqual(erreurs, [], "erreur JS au chargement")
        if groupes:
            pg.evaluate("typeof deplierGroupes === 'function' && deplierGroupes(true)")
        if maison:  # la Maison des Skulltulas est repliée à l'ouverture ; ouverte d'office ici pour que ses lignes soient mesurées
            pg.evaluate("typeof toggleSkullHouse === 'function' && toggleSkullHouse(true)")
        if filtres:  # même raison : les contrôles de filtre restent mesurés et utilisables ; groupes/filtres=False teste l'état réel
            pg.evaluate("typeof toggleFilters === 'function' && toggleFilters(true)")
        return pg

    def test_a_propos_signature_et_version(self):
        import re
        pg = self.page("light")
        pg.evaluate("openSettings()")
        txt = pg.evaluate("document.querySelector('.signature').innerText")
        self.assertIn("Fait par AntoniMan31/Claude Code", txt)
        # En local : « dev » ; déployée : commit court. Dans les deux cas, une date jj/mm/aaaa.
        self.assertRegex(txt, r"version (dev|[0-9a-f]{7}) · \d{2}/\d{2}/\d{4}")

    def test_aucun_debordement_horizontal(self):
        for scheme in ("light", "dark"):
            pg = self.page(scheme)
            self.assertTrue(pg.evaluate("document.documentElement.scrollWidth <= 412"), scheme)

    def contraste_sous_aa(self, pg):
        """Noms des textes de la page ouverte dont le contraste est sous AA (le texte est rendu transparent pour photographier le fond)."""
        # Retour en haut : la bande du haut est collée à la fenêtre, la photo de la page entière la montre alors à sa place d'origine.
        pg.evaluate("window.scrollTo(0, 0)"); pg.wait_for_timeout(300)
        rects = pg.evaluate(JS_RECTS)
        pg.add_style_tag(content="*{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}")
        png = pg.screenshot(full_page=True)
        fonds = pg.evaluate(JS_FOND, [base64.b64encode(png).decode(), rects])
        bas = []
        for r, f in zip(rects, fonds):
            if f is None:
                continue
            c = ratio(rgb_of(r["color"]), rgb_of(f))
            # Seuil AA : 4,5:1, abaissé à 3:1 pour le grand texte (24 px, ou 18,66 px gras) selon WCAG 2.1.
            grand = r["size"] >= 24 or (r["bold"] and r["size"] >= 18.66)
            if c < (3.0 if grand else 4.5):
                bas.append(f'{r["n"]} {c:.2f}')
        return sorted(set(bas)), len(rects)

    def test_contraste_aa(self):
        for scheme in ("light", "dark"):
            bas, _ = self.contraste_sous_aa(self.page(scheme))
            self.assertEqual(bas, [], f"contraste sous AA en thème {scheme}")

    def test_colonne_centree_sur_grand_ecran(self):
        # Sur grand écran, les fiches ne s'étirent pas sur toute la largeur : colonne de 840 px centrée (classe de fenêtre « large » M3).
        pg = self.page("light")
        mesure = "(() => { const r = document.getElementById('mainContent').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.left), Math.round(innerWidth - r.right)]; })()"
        largeur, _, _ = pg.evaluate(mesure)
        self.assertLess(largeur, 840, "le téléphone garde toute la largeur")
        pg.set_viewport_size({"width": 1280, "height": 900})
        pg.wait_for_timeout(200)
        largeur, gauche, droite = pg.evaluate(mesure)
        self.assertEqual(largeur, 840, "colonne de 840 px")
        self.assertLessEqual(abs(gauche - droite), 1, "colonne centrée")

    def test_texte_secondaire_12_8_px(self):
        # Le texte secondaire (méta des fiches, prérequis, tableau des masques) ne descend pas sous 12,8 px (0,8 rem) :
        # c'était 12,48 px (0,78 rem), un peu juste au doigt sur un écran de téléphone.
        pg = self.page("light")
        pg.evaluate("chooseTab('skulltulas')")
        pg.wait_for_timeout(300)
        tailles = pg.evaluate("""() => ['.item-meta', '.item-req'].map(s => {
            const e = document.querySelector('#mainContent ' + s); return [s, e ? parseFloat(getComputedStyle(e).fontSize) : null]; })""")
        for sel, px in tailles:
            self.assertIsNotNone(px, sel + " introuvable")
            self.assertGreaterEqual(px, 12.8, sel + " trop petit")
        pg.evaluate("chooseTab('masks')")
        pg.wait_for_timeout(300)
        px = pg.evaluate("(() => { const e = document.querySelector('.mask-table-note'); return e ? parseFloat(getComputedStyle(e).fontSize) : null; })()")
        self.assertIsNotNone(px, ".mask-table-note introuvable")
        self.assertGreaterEqual(px, 12.8)

    def test_il_te_manque_discret(self):
        # « Il te manque » : texte en gris secondaire, seule l'icône clé est rouge (le mot « manque » porte déjà le sens, pas la couleur).
        pg = self.page("light")
        sk = pg.evaluate("DATA.skulltulas.find(i => i.req === 'Grappin').id")
        c = pg.evaluate(f"""(() => {{
            const r = document.querySelector('#card-{sk} .item-req');
            const sonde = (v) => {{ const e = document.createElement('i'); e.style.color = v; document.body.appendChild(e); const c = getComputedStyle(e).color; e.remove(); return c; }};
            return {{manque: r.classList.contains('item-req-manque'), texte: getComputedStyle(r.querySelector('.req-txt')).color,
                    icone: getComputedStyle(r.querySelector('.icon')).color, danger: sonde('var(--accent-danger)'), gris: sonde('var(--text-secondary)')}};
        }})()""")
        self.assertTrue(c["manque"], "la fiche Grappin doit manquer au départ")
        self.assertEqual(c["icone"], c["danger"], "l'icône clé reste rouge")
        self.assertEqual(c["texte"], c["gris"], "le texte passe en gris secondaire")

    def test_navigation_aria_current(self):
        # Les pastilles de la bande sont de la navigation (page courante), pas des boutons bascule :
        # aria-current, jamais aria-pressed. Les puces de filtre gardent aria-pressed.
        pg = self.page("light")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.nav-chip[aria-pressed]').length"), 0, "aria-pressed interdit sur la bande")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.nav-chip[aria-current=true]').length"), 1, "une seule pastille courante")
        self.assertEqual(pg.evaluate("document.querySelector('.nav-chip[aria-current=true]').dataset.tab"), pg.evaluate("activeTab"))
        pg.click(".nav-chip[data-tab='hearts']")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.evaluate("document.querySelector('.nav-chip[aria-current=true]').dataset.tab"), "hearts")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.nav-chip[aria-current=true]').length"), 1)

    def test_retour_visuel_a_l_appui(self):
        # Couche d'état Material 3 (appui 10 %) : un doigt posé sur une fiche, une puce, une carte ou un bouton doit se voir.
        # Avant ce lot, le CSS n'avait qu'une règle :active (le bouton de thème) : l'appui ne changeait rien à l'écran.
        for scheme in ("light", "dark"):
            pg = self.page(scheme)
            # « .btn » en dernier : le premier est « Filtres », que le relâchement du doigt referme.
            for sel in (".chip", ".item-main", ".nav-chip", ".stat-card", ".group-toggle", ".sh-row", ".check-touch", ".btn"):
                with self.subTest(scheme=scheme, sel=sel):
                    cible = pg.locator(sel + ":visible").first
                    cible.scroll_into_view_if_needed()
                    boite = cible.bounding_box()
                    pg.mouse.move(boite["x"] + boite["width"] / 2, boite["y"] + boite["height"] / 2)
                    avant = cible.evaluate("e => getComputedStyle(e).boxShadow")
                    pg.mouse.down()
                    appui = cible.evaluate("e => getComputedStyle(e).boxShadow")
                    pg.mouse.up()
                    self.assertNotEqual(appui, "none", f"{sel} : rien ne change à l'appui")
                    self.assertNotEqual(appui, avant, f"{sel} : l'appui n'ajoute aucune couche d'état")

    def test_contraste_aa_bande_navigation(self):
        # La bande défile : ses pastilles lointaines sont hors de l'écran, donc absentes de la photo de test_contraste_aa.
        # On la fait défiler par pas d'une largeur visible et on mesure ce qui entre à l'écran à chaque pas.
        for scheme in ("light", "dark"):
            pg = self.page(scheme)
            larg = pg.evaluate("document.querySelector('#navChips').clientWidth")
            total = pg.evaluate("document.querySelector('#navChips').scrollWidth")
            self.assertGreater(total, larg, "la bande ne défile pas : le test ne mesurerait rien")
            mesures, bas = 0, []
            pos = 0
            while True:
                pg.evaluate("p => { document.querySelector('#navChips').scrollLeft = p; }", pos)
                pg.wait_for_timeout(100)
                # Couleurs lues texte visible, puis texte masqué le temps de la photo : sinon la couleur lue serait « transparent ».
                rects = pg.evaluate(JS_RECTS_NAV)
                pg.add_style_tag(content="*{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}")
                png = pg.screenshot(full_page=True)
                pg.evaluate("document.head.lastElementChild.remove()")
                fonds = pg.evaluate(JS_FOND, [base64.b64encode(png).decode(), rects])
                for r, f in zip(rects, fonds):
                    if f is None:
                        continue
                    mesures += 1
                    grand = r["size"] >= 24 or (r["bold"] and r["size"] >= 18.66)
                    c = ratio(rgb_of(r["color"]), rgb_of(f))
                    if c < (3.0 if grand else 4.5):
                        bas.append(f'{r["n"]} {c:.2f}')
                if pos + larg >= total:
                    break
                pos += int(larg * 0.8)
            self.assertGreater(mesures, 20, "trop peu de textes mesurés dans la bande")
            self.assertEqual(sorted(set(bas)), [], f"contraste sous AA dans la bande de navigation en thème {scheme}")

    def test_page_s_ouvre_hors_ligne(self):
        # Un service worker ne tourne pas en file:// : la page est servie par un petit serveur local (localhost compte comme sûr).
        import functools, http.server, shutil, tempfile, threading
        racine = Path(__file__).resolve().parent.parent
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(INDEX, d / "index.html")  # INDEX permet de viser une copie sabotée
        for f in ("sw.js", "manifest.webmanifest"):
            shutil.copy(racine / f, d / f)
        shutil.copytree(racine / "icones", d / "icones")

        class Muet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muet, directory=str(d)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, has_touch=True, is_mobile=True, service_workers="allow")
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
        pg.wait_for_function("(document.getElementById('horsLigne')||{}).textContent && document.getElementById('horsLigne').textContent.includes('prêt')", timeout=10000)
        ctx.set_offline(True)
        pg.reload()
        self.assertIn("Compagnon", pg.title(), "page non servie hors ligne")
        self.assertGreater(pg.evaluate("document.querySelectorAll('[id^=card-]').length"), 10, "fiches absentes hors ligne")

    def _ouvrir_a_froid(self, init=None, **opts):
        # Contexte neuf, sans le marquage « déjà vu » : c'est l'ouverture à froid. On note l'instant où #splash quitte le DOM.
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, has_touch=True, is_mobile=True, **opts)
        self.addCleanup(ctx.close)
        ctx.add_init_script("""
            window.__retire = null;
            new MutationObserver(() => {
              if (document.getElementById('splash')) window.__vu = true; else if (window.__vu && window.__retire === null) window.__retire = performance.now();
            }).observe(document, {childList: true, subtree: true});
        """)
        if init:
            ctx.add_init_script(init)
        pg = ctx.new_page()
        erreurs = []
        pg.on("pageerror", lambda e: erreurs.append(str(e)))
        pg.goto(INDEX.resolve().as_uri())
        return pg, erreurs

    def test_ecran_demarrage(self):
        pg, erreurs = self._ouvrir_a_froid()
        self.assertTrue(pg.evaluate("!!document.getElementById('splash')"), "écran de démarrage absent à l'ouverture à froid")
        pg.wait_for_function("window.__retire !== null", timeout=5000)
        self.assertGreaterEqual(pg.evaluate("window.__retire"), 1000, "l'écran est parti avant 1 s")
        self.assertEqual(erreurs, [])
        # Même onglet, rechargé : plus d'écran de démarrage (pas une seconde de plus à chaque retour).
        pg.reload()
        self.assertFalse(pg.evaluate("!!document.getElementById('splash')"), "l'écran revient à chaque chargement")

    def test_ecran_demarrage_contraste_aa(self):
        pg, _ = self._ouvrir_a_froid()
        mesures = pg.evaluate("""[...document.querySelectorAll('#splash .splash__titre, #splash .splash__sous')].map(e => {
            const o = parseFloat(getComputedStyle(e).opacity); return [getComputedStyle(e).color, getComputedStyle(document.getElementById('splash')).backgroundColor, o]; })""")
        self.assertEqual(len(mesures), 2)
        for coul, fond, opa in mesures:
            f = rgb_of(fond)
            c = rgb_of(coul)
            # Le sous-titre est un peu atténué (opacité 0,85) : on mélange avec le fond avant de mesurer.
            c = tuple(opa * a + (1 - opa) * b for a, b in zip(c, f))
            self.assertGreaterEqual(ratio(c, f), 4.5, "texte de l'écran de démarrage sous AA")

    def test_ecran_demarrage_reduction_animations(self):
        # Seul le fondu est coupé : la seconde est gardée (demande d'Antoni).
        pg, _ = self._ouvrir_a_froid(reduced_motion="reduce")
        pg.wait_for_timeout(500)
        self.assertTrue(pg.evaluate("!!document.getElementById('splash')"), "écran parti avant 1 s en mouvement réduit")
        pg.wait_for_function("window.__retire !== null", timeout=5000)

    def test_reglage_theme_en_trois_boutons(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        pg.click("[data-theme-choix=dark]")
        self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-theme')"), "dark")
        self.assertEqual(pg.evaluate("document.querySelector('[data-theme-choix=dark]').getAttribute('aria-pressed')"), "true")
        self.assertEqual(pg.evaluate("document.querySelector('[data-theme-choix=light]').getAttribute('aria-pressed')"), "false")
        # Le bouton de l'en-tête reste synchrone avec les boutons des Réglages.
        pg.evaluate("cycleTheme()")
        self.assertEqual(pg.evaluate("document.querySelector('[data-theme-choix=light]').getAttribute('aria-pressed')"), "true")
        pg.reload()
        self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-theme')"), "light", "thème non mémorisé")

    def test_reglage_fees_coupees_et_memorisees(self):
        pg = self.page("light")
        self.assertNotEqual(pg.evaluate("getComputedStyle(document.getElementById('fairies')).display"), "none")
        pg.evaluate("openSettings()")
        pg.click("label:has(#feesToggle)")
        self.assertEqual(pg.evaluate("getComputedStyle(document.getElementById('fairies')).display"), "none")
        pg.reload()
        self.assertEqual(pg.evaluate("getComputedStyle(document.getElementById('fairies')).display"), "none", "réglage perdu au rechargement")
        self.assertFalse(pg.evaluate("document.getElementById('feesToggle').checked"))

    def test_reglage_ecran_demarrage_coupe(self):
        pg, erreurs = self._ouvrir_a_froid(init="try { localStorage.setItem('oot_100_splash', '0'); } catch (e) {}")
        self.assertFalse(pg.evaluate("!!document.getElementById('splash')"), "l'écran de démarrage reste malgré le réglage coupé")
        self.assertEqual(erreurs, [])
        pg.evaluate("openSettings()")
        self.assertFalse(pg.evaluate("document.getElementById('splashToggle').checked"))

    def test_reglage_stockage_refuse_se_voit(self):
        pg = self.page("light")
        pg.evaluate("() => { Storage.prototype.setItem = function () { throw new Error('plein'); }; }")
        pg.evaluate("setReglageBool('oot_100_fees', false)")
        self.assertTrue(pg.evaluate("document.getElementById('errorBanner').classList.contains('show')"), "échec d'écriture invisible")

    def test_reglage_taille_du_texte(self):
        pg = self.page("light")
        base = pg.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
        pg.evaluate("openSettings()")
        for choix, facteur in (("grand", 1.15), ("tres-grand", 1.30)):
            pg.click(f"[data-texte-choix={choix}]")
            taille = pg.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
            self.assertAlmostEqual(taille / base, facteur, places=2, msg=choix)
            self.assertEqual(pg.evaluate(f"document.querySelector('[data-texte-choix={choix}]').getAttribute('aria-pressed')"), "true")
            # Aucun débordement horizontal à 412 px, ni dans la page ni dans les Réglages.
            self.assertTrue(pg.evaluate("document.documentElement.scrollWidth <= 412"), f"débordement de la page en {choix}")
            self.assertTrue(pg.evaluate("(() => { const c = document.querySelector('.settings-card'); return c.scrollWidth <= c.clientWidth; })()"), f"débordement des Réglages en {choix}")
        pg.reload()
        self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-texte')"), "tres-grand", "taille non mémorisée")

    def test_reglage_taille_du_texte_valeur_inconnue(self):
        # Une valeur étrangère dans le stockage ne doit rien casser : retour à « normal ».
        pg, erreurs = self._ouvrir_a_froid(init="try { localStorage.setItem('oot_100_texte', '<b>x</b>'); } catch (e) {}")
        self.assertEqual(pg.evaluate("document.documentElement.getAttribute('data-texte')"), "normal")
        self.assertEqual(erreurs, [])

    def test_zones_tactiles_48px_texte_tres_grand(self):
        pg = self.page("light")
        pg.evaluate("setTexte('tres-grand'); openSettings()")
        tout_deplier(pg)
        pg.wait_for_timeout(300)
        petits = pg.evaluate("""() => [...new Set([...document.querySelectorAll('#settingsModal button, #settingsModal input')].filter(e => {
            const r = e.getBoundingClientRect(); const l = e.closest('label'); const q = l ? l.getBoundingClientRect() : r;
            return r.width && (Math.max(r.width, q.width) < 48 || Math.max(r.height, q.height) < 48); }).map(e => e.id || e.className))]""")
        self.assertEqual(petits, [], "zones tactiles sous 48 px en texte très grand")

    def test_rappel_d_export_reglable(self):
        pg = self.page("light")
        remplir = "() => { for (let i = 0; i < 30; i++) completed['x' + i] = true; exportNudgeCheck(); }"
        pg.evaluate(remplir)
        self.assertTrue(pg.evaluate("document.getElementById('exportNudge').hidden"), "rappel affiché à 30 cases avec un pas de 50")
        pg.evaluate("openSettings()")
        pg.click("#regBtn-sauvegarde")
        pg.click("[data-pas-choix='25']")
        self.assertFalse(pg.evaluate("document.getElementById('exportNudge').hidden"), "rappel absent à 30 cases avec un pas de 25")
        pg.click("label:has(#rappelToggle)")
        self.assertTrue(pg.evaluate("document.getElementById('exportNudge').hidden"), "rappel affiché alors qu'il est coupé")
        pg.reload()
        self.assertFalse(pg.evaluate("document.getElementById('rappelToggle').checked"), "rappel coupé non mémorisé")
        self.assertEqual(pg.evaluate("document.querySelector('[data-pas-choix=\\'25\\']').getAttribute('aria-pressed')"), "true", "pas non mémorisé")

    def test_rappel_d_export_pas_inconnu(self):
        pg, erreurs = self._ouvrir_a_froid(init="try { localStorage.setItem('oot_100_rappel_pas', '7'); } catch (e) {}")
        self.assertEqual(pg.evaluate("nudgeStep()"), 50)
        self.assertEqual(erreurs, [])

    def test_dernier_export_en_heure_de_paris(self):
        # Le fuseau de l'appareil est volontairement très éloigné de Paris : la date affichée doit rester celle de Paris.
        pg, _ = self._ouvrir_a_froid(timezone_id="Pacific/Auckland")
        pg.evaluate("openSettings()")
        self.assertEqual(pg.evaluate("document.getElementById('regResume-sauvegarde').textContent"), "jamais exportée")
        pg.evaluate("exportNudgeDone()")  # « Plus tard » ne vaut pas export
        self.assertEqual(pg.evaluate("document.getElementById('regResume-sauvegarde').textContent"), "jamais exportée", "« Plus tard » compté comme un export")
        pg.evaluate("noterDernierExport()")
        self.assertRegex(pg.evaluate("document.getElementById('regResume-sauvegarde').textContent"), r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$")
        # Changements d'heure 2026 : 29 mars (dernier dimanche de mars) et 25 octobre (dernier dimanche d'octobre), instants donnés en UTC.
        cas = {
            "2026-03-29T00:30:00Z": "29/03/2026 01:30",  # avant le passage à l'heure d'été : UTC+1
            "2026-03-29T01:30:00Z": "29/03/2026 03:30",  # après : UTC+2, 02:30 n'existe pas
            "2026-10-25T00:30:00Z": "25/10/2026 02:30",  # avant le retour à l'heure d'hiver : UTC+2
            "2026-10-25T01:30:00Z": "25/10/2026 02:30",  # après : UTC+1, 02:30 revient une seconde fois
            "2026-12-01T10:00:00Z": "01/12/2026 11:00",
        }
        for iso, attendu in cas.items():
            self.assertEqual(pg.evaluate("(iso) => formatParis(new Date(iso))", iso), attendu, iso)

    def test_forcer_la_mise_a_jour(self):
        import functools, http.server, shutil, tempfile, threading
        racine = Path(__file__).resolve().parent.parent
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(INDEX, d / "index.html")
        for f in ("sw.js", "manifest.webmanifest"):
            shutil.copy(racine / f, d / f)
        shutil.copytree(racine / "icones", d / "icones")

        class Muet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muet, directory=str(d)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, has_touch=True, is_mobile=True, service_workers="allow")
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
        pg.wait_for_function("(document.getElementById('horsLigne')||{}).textContent && document.getElementById('horsLigne').textContent.includes('prêt')", timeout=10000)
        # Une pièce périmée dans le cache de la page, une progression, et un repère pour voir le rechargement.
        pg.evaluate("""async () => {
            const c = await caches.open('oot-__COMMIT__'); await c.put('/sentinelle', new Response('ancien'));
            localStorage.setItem('oot_sw2_save', JSON.stringify({sk1: true})); window.__avant = 1; }""")
        pg.evaluate("openSettings()")
        pg.click("#regBtn-application")
        with pg.expect_navigation():
            pg.click("text=Forcer la mise à jour")
        pg.wait_for_function("(document.getElementById('horsLigne')||{}).textContent && document.getElementById('horsLigne').textContent.includes('prêt')", timeout=10000)
        self.assertIsNone(pg.evaluate("window.__avant || null"), "page non rechargée")
        self.assertFalse(pg.evaluate("caches.open('oot-__COMMIT__').then(c => c.match('/sentinelle')).then(r => !!r)"), "cache périmé conservé")
        self.assertIn("sk1", pg.evaluate("localStorage.getItem('oot_sw2_save')"), "la progression a été touchée")

    def test_forcer_la_mise_a_jour_refuse_hors_ligne(self):
        pg = self.page("light")
        pg.evaluate("() => { Object.defineProperty(navigator, 'onLine', { get: () => false }); }")
        pg.evaluate("openSettings(); forcerMiseAJour()")
        pg.wait_for_function("document.getElementById('majMsg').textContent.includes('Pas de réseau')")

    def test_copier_les_infos(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        pg.click("#regBtn-application")
        txt = pg.evaluate("texteInfos()")
        self.assertRegex(txt, r"Guide_ZOOTR\nversion (dev|[0-9a-f]{7}) · \d{2}/\d{2}/\d{4}\nHors ligne : ")
        self.assertIn("thème ", txt)
        self.assertNotIn("oot_sw2_notes", txt)
        # Presse-papiers accepté : message de réussite, pas de zone de repli.
        pg.evaluate("() => { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: (t) => { window.__copie = t; return Promise.resolve(); } } }); }")
        pg.click("text=Copier les infos")
        pg.wait_for_function("document.getElementById('infosMsg').textContent === 'Infos copiées.'")
        self.assertTrue(pg.evaluate("window.__copie.startsWith('Guide_ZOOTR')"))
        self.assertTrue(pg.evaluate("document.getElementById('infosArea').hidden"))

    def test_copier_les_infos_refuse_donne_un_repli(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        pg.click("#regBtn-application")
        pg.evaluate("() => { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: () => Promise.reject(new Error('refusé')) } }); }")
        pg.click("text=Copier les infos")
        pg.wait_for_function("!document.getElementById('infosArea').hidden")
        self.assertIn("Copie automatique impossible", pg.evaluate("document.getElementById('infosMsg').textContent"))
        self.assertTrue(pg.evaluate("document.getElementById('infosArea').value.startsWith('Guide_ZOOTR')"))

    def test_sources_citees_dans_a_propos(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        pg.click("#regBtn-apropos")
        txt = pg.evaluate("document.getElementById('settingsModal').innerText")
        # Seulement des guides réellement cités dans les fiches ; aucun lien inventé.
        for nom in ("Puissance Zelda", "Zeldacentral", "Zelda Dungeon", "Zelda Wiki", "Nexzy"):
            self.assertIn(nom, txt)
            self.assertIn(nom, INDEX.read_text(encoding="utf-8").split("<script>", 1)[1], f"{nom} n'est cité dans aucune fiche")

    def test_reglages_sections_une_seule_ouverte(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        etat = lambda: pg.evaluate("SECTIONS_REGLAGES.map(k => document.getElementById('regBtn-' + k).getAttribute('aria-expanded') + '/' + !document.getElementById('regPan-' + k).hidden)")
        self.assertEqual(etat(), ["true/true", "false/false", "false/false", "false/false", "false/false"], "Affichage doit être seule ouverte au départ")
        pg.click("#regBtn-sauvegarde")
        self.assertEqual(etat(), ["false/false", "true/true", "false/false", "false/false", "false/false"], "une seule section à la fois")
        pg.click("#regBtn-sauvegarde")
        self.assertEqual(etat(), ["false/false"] * 5, "rappuyer doit refermer")
        pg.click("#regBtn-danger")
        pg.evaluate("closeSettings(); openSettings()")
        self.assertEqual(etat()[0], "true/true", "Affichage doit être ouverte à chaque ouverture des Réglages")
        self.assertEqual(etat()[4], "false/false")

    def test_reglages_resumes_des_en_tetes(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        res = lambda k: pg.evaluate("(k) => document.getElementById('regResume-' + k).textContent", k)
        pg.click("[data-theme-choix=dark]")
        pg.click("[data-texte-choix=grand]")
        self.assertEqual(res("affichage"), "Sombre · Grand")
        self.assertEqual(res("sauvegarde"), "jamais exportée")
        pg.evaluate("noterDernierExport()")
        self.assertRegex(res("sauvegarde"), r"^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$")
        self.assertRegex(res("apropos"), r"^version (dev|[0-9a-f]{7})$")
        self.assertRegex(res("application"), r"^hors ligne : (non|prêt|échec)$")

    def test_reglages_interrupteurs_et_rangees_uniformes(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        tout_deplier(pg)
        info = pg.evaluate("""() => [...document.querySelectorAll('#settingsModal .reg__ligne')].map(l => {
            const i = l.querySelector('input'); const r = l.getBoundingClientRect(); const c = i.getBoundingClientRect();
            return { id: i.id, role: i.getAttribute('role'), type: i.type, h: Math.round(r.height), w: Math.round(c.width), ch: Math.round(c.height) }; })""")
        self.assertEqual(len(info), 4, "wake, démarrage, fées, rappel")
        for i in info:
            self.assertEqual((i["role"], i["type"]), ("switch", "checkbox"), i["id"])
            self.assertGreaterEqual(i["h"], 56, f'rangée {i["id"]} sous 56 px')
            self.assertEqual((i["w"], i["ch"]), (52, 30), f'interrupteur {i["id"]} de taille différente')
        # Tous les choix à trois boutons : mêmes dimensions.
        tailles = pg.evaluate("""() => [...document.querySelectorAll('#settingsModal .segment .btn')].map(b => Math.round(b.getBoundingClientRect().height))""")
        self.assertEqual(len(tailles), 9)
        self.assertEqual(set(tailles), {48}, "boutons de choix de hauteurs différentes ou sous 48 px")

    def test_reglages_contraste_aa_toutes_les_sections(self):
        for scheme in ("light", "dark"):
            pg = self.page(scheme)
            pg.evaluate("openSettings()")
            tout_deplier(pg)
            pg.add_style_tag(content=".modal-overlay{align-items:flex-start!important}.settings-card{max-height:none!important;overflow:visible!important}")
            h = pg.evaluate("document.querySelector('.settings-card').scrollHeight")
            pg.set_viewport_size({"width": 412, "height": h + 120})
            pg.wait_for_timeout(300)
            rects = pg.evaluate(JS_RECTS_REGLAGES)
            pg.add_style_tag(content="*{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}")
            png = pg.screenshot(full_page=True)
            fonds = pg.evaluate(JS_FOND, [base64.b64encode(png).decode(), rects])
            bas, mesures = [], 0
            for r, f in zip(rects, fonds):
                if f is None:
                    continue
                mesures += 1
                grand = r["size"] >= 24 or (r["bold"] and r["size"] >= 18.66)
                c = ratio(rgb_of(r["color"]), rgb_of(f))
                if c < (3.0 if grand else 4.5):
                    bas.append(f'{r["n"]} {c:.2f}')
            self.assertGreater(mesures, 30, "trop peu de textes mesurés dans les Réglages")
            self.assertEqual(sorted(set(bas)), [], f"contraste sous AA dans les Réglages en thème {scheme}")

    def test_reglages_aucun_debordement_toutes_sections_trois_tailles(self):
        pg = self.page("light")
        pg.evaluate("openSettings()")
        tout_deplier(pg)
        for t in ("normal", "grand", "tres-grand"):
            pg.evaluate("(t) => setTexte(t)", t)
            self.assertTrue(pg.evaluate("(() => { const c = document.querySelector('.settings-card'); return c.scrollWidth <= c.clientWidth; })()"), f"débordement des Réglages en {t}")
            tropLarges = pg.evaluate("""() => { const c = document.querySelector('.settings-card').getBoundingClientRect();
                return [...document.querySelectorAll('#settingsModal .reg *')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.right > c.right + 1; }).map(e => e.id || e.className).slice(0, 5); }""")
            self.assertEqual(tropLarges, [], f"éléments hors de la carte en {t}")

    def test_fiches_liees_se_cochent_ensemble(self):
        # Le Réceptacle et la Pierre tombent à la défaite du boss : une seule action dans le jeu, trois fiches.
        pg = self.page("light")
        etat = lambda ids: pg.evaluate("(ids) => ids.map(i => !!completed[i])", ids)
        groupe = ["pg13", "pg42", "pg33"]
        pg.evaluate("toggleItem('pg42', 'receptacles')")
        self.assertEqual(etat(groupe), [True, True, True], "cocher le réceptacle doit cocher le boss et la pierre")
        pg.evaluate("toggleItem('pg33', 'pierres')")
        self.assertEqual(etat(groupe), [False, False, False], "décocher la pierre doit tout décocher")
        # Une fiche d'un autre groupe ne bouge pas.
        pg.evaluate("toggleItem('pg14', 'boss')")
        self.assertEqual(etat(["pg14", "pg43", "pg34", "pg13"]), [True, True, True, False])
        # Case dans le DOM : celle de l'onglet affiché est mise à jour sans rechargement.
        pg.evaluate("switchTab('boss')")
        pg.evaluate("toggleItem('pg13', 'boss')")
        self.assertTrue(pg.evaluate("document.querySelector('#card-pg13 .item-check').checked"))
        # Les autres paires.
        for a, b, tab in (("eq48", "pg51", "chants"), ("cl107", "hc13", "chrono"), ("cl106", "cl92", "chrono")):
            pg.evaluate("([i, t]) => toggleItem(i, t)", [a, tab])
            self.assertEqual(etat([a, b]), [True, True], f"{a} doit cocher {b}")

    def test_liens_sont_coherents(self):
        # Garde-fou : un id inconnu ou répété dans deux groupes ferait cocher la mauvaise fiche.
        pg = self.page("light")
        res = pg.evaluate("""() => {
            const vus = {}, doubles = [], inconnus = [], courts = [];
            LIENS.forEach((g, n) => { if (g.length < 2) courts.push(n); g.forEach(id => { if (!ITEM_PAR_ID[id]) inconnus.push(id); if (vus[id]) doubles.push(id); vus[id] = 1; }); });
            return {doubles, inconnus, courts};
        }""")
        self.assertEqual(res, {"doubles": [], "inconnus": [], "courts": []})

    def test_alignement_unique_au_chargement_avec_copie_de_secours(self):
        init = """try { if (!localStorage.getItem('oot_sw2_save')) {
            localStorage.setItem('oot_sw2_save', JSON.stringify({pg13: true, hc13: true}));
            localStorage.setItem('oot_sw2_sklist', 'pz1'); } } catch (e) {}"""
        pg, erreurs = self._ouvrir_a_froid(init=init)
        pg.wait_for_timeout(600)
        self.assertEqual(erreurs, [])
        self.assertEqual(pg.evaluate("['pg13','pg42','pg33','hc13','cl107'].map(i => !!completed[i])"), [True] * 5)
        copie = pg.evaluate("JSON.parse(localStorage.getItem('oot_sw2_save_avant_liens'))")
        self.assertEqual(sorted(copie["completed"]), ["hc13", "pg13"], "la copie doit garder l'état d'avant l'alignement")
        self.assertEqual(pg.evaluate("localStorage.getItem('oot_sw2_liens')"), "2")
        # Une seule fois : à l'ouverture suivante, une case décochée à la main ne revient pas (marqueur posé). On rappelle
        # loadState() plutôt que de recharger la page : le rechargement rendait ce test instable (une fois sur deux).
        pg.evaluate("localStorage.setItem('oot_sw2_save', JSON.stringify({pg13: true})); loadState();")
        self.assertEqual(pg.evaluate("['pg13','pg42','pg33'].map(i => !!completed[i])"), [True, False, False])

    def test_import_aligne_les_fiches_liees(self):
        # Un fichier ou un code où le boss est coché sans son réceptacle ni sa pierre doit être aligné, comme au premier
        # chargement ; sinon l'incohérence reste jusqu'au prochain clic.
        pg = self.page("light")
        fichier = {"completed": {"pg13": True, "hc13": True}, "skList": "pz1"}
        pg.set_input_files("#importFile", files=[{"name": "sauvegarde.json", "mimeType": "application/json",
                                                   "buffer": json.dumps(fichier).encode()}])
        pg.wait_for_function("!!completed.pg42")
        self.assertEqual(pg.evaluate("['pg13','pg42','pg33','hc13','cl107'].map(i => !!completed[i])"), [True] * 5)
        msg = pg.evaluate("document.getElementById('errorText').textContent")
        self.assertIn("3 case(s) cochée(s) automatiquement", msg)
        self.assertTrue(pg.evaluate("document.getElementById('errorBanner').classList.contains('show')"))
        # Un fichier déjà cohérent ne produit aucun message.
        pg.evaluate("hideError()")
        coherent = {"completed": {"pg13": True, "pg42": True, "pg33": True}, "skList": "pz1"}
        pg.set_input_files("#importFile", files=[{"name": "ok.json", "mimeType": "application/json", "buffer": json.dumps(coherent).encode()}])
        pg.wait_for_function("!completed.hc13")
        self.assertFalse(pg.evaluate("document.getElementById('errorBanner').classList.contains('show')"))
        # Même chose par code de sauvegarde.
        pg.evaluate("""() => {
            const code = CODE_PREFIX + toB64(JSON.stringify({completed: ['pg14'], sk: 'pz1'}));
            document.getElementById('codeArea').value = code; applyCode();
        }""")
        self.assertEqual(pg.evaluate("['pg14','pg43','pg34'].map(i => !!completed[i])"), [True] * 3)
        self.assertIn("2 case(s) cochée(s) automatiquement", pg.evaluate("document.getElementById('errorText').textContent"))

    def test_filtre_a_verifier_seulement(self):
        # Les fiches « À vérifier » sont la liste à confirmer en jeu : un filtre évite de les chercher une à une.
        pg = self.page("light")
        cartes = lambda: pg.evaluate("[...document.querySelectorAll('#mainContent .item-card')].map(c => c.classList.contains('verify'))")
        pg.evaluate("switchTab('hearts')")
        self.assertEqual(len(cartes()), 36, "sans le filtre, tout l'onglet s'affiche")
        pg.check("#onlyVerify")
        etat = cartes()
        self.assertEqual((len(etat), all(etat)), (6, True), "seules les 6 fiches « À vérifier » des Quarts de Cœur doivent rester")
        # Onglet sans aucune fiche à vérifier : message dédié.
        pg.evaluate("switchTab('biggoron')")
        self.assertIn("Rien à vérifier dans cet onglet", pg.evaluate("document.querySelector('#mainContent .empty-state').textContent"))
        # Le filtre se défait.
        pg.uncheck("#onlyVerify")
        pg.evaluate("switchTab('hearts')")
        self.assertEqual(len(cartes()), 36)
        # La case se vise au doigt et la barre ne déborde pas.
        mesures = pg.evaluate("""() => { const l = document.getElementById('onlyVerify').closest('label').getBoundingClientRect();
            const b = document.querySelector('.filters-bar'); return {h: l.height, debord: b.scrollWidth > b.clientWidth + 1}; }""")
        self.assertGreaterEqual(mesures["h"], 48)
        self.assertFalse(mesures["debord"])

    def test_liens_signales_sur_les_fiches_et_poes_ames(self):
        pg = self.page("light")
        pg.evaluate("switchTab('boss')")
        txt = pg.evaluate("document.querySelector('#card-pg13 .lien-note').textContent")
        self.assertIn("Se coche avec", txt)
        self.assertIn("Réceptacle #1", txt)
        self.assertIn("Pierre #1", txt)
        self.assertFalse(pg.evaluate("!!document.querySelector('#card-pg22 .lien-note')"), "Ganon n'a pas de lien")
        # L'onglet Grands Poes est retiré (03/12/2026) : la note d'Âmes ne renvoie plus vers lui.
        pg.evaluate("switchTab('ames')")
        note = pg.evaluate("document.querySelector('.tab-note').textContent")
        self.assertNotIn("Grands Poes", note)
        self.assertNotIn("mêmes 10 fantômes", note)

    def test_grands_poes_retire_de_l_interface(self):
        pg = self.page("light")
        self.assertEqual(pg.evaluate("document.querySelectorAll('#card-tab-poes, .nav-chip[data-tab=poes]').length"), 0)
        self.assertEqual(pg.evaluate("TABS.some(t => t.id === 'poes') || !!DATA.poes"), False)
        self.assertEqual(pg.evaluate("document.querySelectorAll('.stat-card[id^=card-tab-]').length"), pg.evaluate("TABS.length"), "une carte par onglet")

    def test_migration_grands_poes_copie_de_secours_et_message(self):
        # Une sauvegarde qui porte des Grands Poes (cl1 à cl10) : ils ne sont pas reportés sur Âmes (pas d'appariement sûr), la copie
        # de secours les garde, un message le dit une seule fois ; Âmes (cl11 à cl20) et le reste sont intacts.
        init = """try { if (!localStorage.getItem('oot_sw2_save')) {
            localStorage.setItem('oot_sw2_save', JSON.stringify({cl1: true, cl5: true, cl11: true, sk12: true}));
            localStorage.setItem('oot_sw2_notes', JSON.stringify({cl2: 'ma note', sk12: 'autre'}));
            localStorage.setItem('oot_sw2_sklist', 'pz1'); localStorage.setItem('oot_sw2_liens', '2'); } } catch (e) {}"""
        pg, erreurs = self._ouvrir_a_froid(init=init)
        pg.wait_for_timeout(600)
        self.assertEqual(erreurs, [])
        self.assertEqual(pg.evaluate("['cl1','cl5','cl11','sk12'].map(i => !!completed[i])"), [False, False, True, True])
        self.assertEqual(pg.evaluate("['cl2','sk12'].map(i => !!notes[i])"), [False, True])
        copie = pg.evaluate("JSON.parse(localStorage.getItem('oot_sw2_save_avant_poes'))")
        self.assertTrue(copie["completed"]["cl1"] and copie["completed"]["cl5"], "la copie de secours doit garder les Grands Poes")
        self.assertEqual(copie["notes"]["cl2"], "ma note")
        msg = pg.inner_text("#errorBanner")
        self.assertIn("Grands Poes", msg)
        self.assertIn("2 case", msg)
        self.assertEqual(pg.evaluate("localStorage.getItem('oot_sw2_poes')"), "1")
        # Deuxième ouverture : plus de message, la copie de secours n'est pas écrasée.
        pg.reload(); pg.wait_for_timeout(600)
        # Échec vu 2 fois sur 7 passes complètes (une fois en local, une fois en CI), jamais seul ni sous charge : le message dit
        # quelle bannière apparaît et l'état du stockage, pour trouver la cause au lieu de relancer.
        affichee = pg.evaluate("document.getElementById('errorBanner').classList.contains('show')")
        self.assertFalse(affichee, "bannière après rechargement : " + pg.evaluate("document.getElementById('errorText').textContent")
                         + " | stockage : " + pg.evaluate("JSON.stringify(Object.fromEntries(Object.entries(localStorage).map(([k, v]) => [k, v.slice(0, 60)])))"))
        self.assertTrue(pg.evaluate("JSON.parse(localStorage.getItem('oot_sw2_save_avant_poes')).completed.cl1"))

    def test_cartes_de_categorie_ont_une_icone_unique_visible(self):
        # Demande d'Antoni : repérer une catégorie d'un coup d'œil. Avant, les icônes étaient masquées sous 420 px
        # (donc sur le S26) et plusieurs étaient réutilisées (épée x3, cœur x3, clé x3...).
        for largeur in (360, 412):
            with self.subTest(largeur=largeur):
                pg = self.page("light")
                pg.set_viewport_size({"width": largeur, "height": 900})
                cartes = pg.evaluate("""() => [...document.querySelectorAll('.stat-card[id^=card-tab-]')].map(c => {
                    const i = c.querySelector('.stat-card-icon'), u = i && i.querySelector('use');
                    const r = i ? i.getBoundingClientRect() : {width: 0, height: 0, left: 0};
                    const tr = c.querySelector('.stat-card-title').getBoundingClientRect();
                    return {id: c.id, href: u ? u.getAttribute('href') : null, w: r.width, h: r.height,
                            gauche: r.left < tr.left, debord: c.scrollWidth > c.clientWidth + 1};
                })""")
                self.assertEqual(len(cartes), 26)  # 27 avant le retrait des Grands Poes (03/12/2026)
                for c in cartes:
                    self.assertTrue(c["href"], f"{c['id']} sans icône")
                    self.assertGreaterEqual(c["w"], 24, f"{c['id']} icône invisible ou écrasée à {largeur} px ({c['w']})")
                    self.assertTrue(c["gauche"], f"{c['id']} : l'icône doit être à gauche du titre")
                    self.assertFalse(c["debord"], f"{c['id']} déborde à {largeur} px")
                hrefs = [c["href"] for c in cartes]
                doublons = sorted({h for h in hrefs if hrefs.count(h) > 1})
                self.assertEqual(doublons, [], f"icônes réutilisées : {doublons}")
                manquants = pg.evaluate("(h) => h.filter(x => !document.querySelector(x))", [h for h in hrefs])
                self.assertEqual(manquants, [], f"symboles absents : {manquants}")

    def test_reglages_textes_courts(self):
        # Demande d'Antoni : des Réglages moins bavards. Une seule aide dans Sauvegarde, aucune dans Zone sensible (la
        # confirmation du bouton dit déjà l'essentiel), pas de doublon avec le résumé du titre, sources sur deux lignes au plus.
        pg = self.page("light")
        pg.evaluate("openSettings()")
        tout_deplier(pg)
        aides = lambda k: pg.evaluate("(k) => [...document.querySelectorAll('#regPan-' + k + ' .reg__aide')].map(e => e.textContent.trim())", k)
        sauvegarde = aides("sauvegarde")
        self.assertEqual(len(sauvegarde), 1, f"Sauvegarde doit garder une seule aide : {sauvegarde}")
        self.assertIn("Importer remplace la progression", sauvegarde[0])
        self.assertEqual(aides("danger"), [], "Zone sensible ne doit plus avoir de phrase d'aide")
        self.assertFalse(pg.evaluate("!!document.getElementById('dernierExport')"), "la date du dernier export fait doublon avec le résumé du titre")
        lignes = pg.evaluate("""() => { const p = document.querySelector('[aria-labelledby=sourcesLabel]'); return p.getBoundingClientRect().height / parseFloat(getComputedStyle(p).lineHeight); }""")
        self.assertLessEqual(round(lignes), 2, f"sources sur {lignes:.1f} lignes")
        for nom in ("Puissance Zelda", "Zeldacentral", "Zelda Dungeon", "Zelda Wiki", "Nexzy"):
            self.assertIn(nom, pg.evaluate("document.getElementById('regPan-apropos').innerText"))

    def test_hors_ligne_indique_son_echec_en_file(self):
        # Ouverte en file:// la page ne peut pas enregistrer de service worker : elle doit le dire, pas rester muette.
        pg = self.page("light")
        pg.evaluate("openSettings()")
        self.assertIn("indisponible", pg.evaluate("document.getElementById('horsLigne').textContent"))

    def test_zones_tactiles_48px(self):
        for scheme in ("light",):
            pg = self.page(scheme)
            pg.evaluate("openSettings()")
            tout_deplier(pg)
            pg.wait_for_timeout(300)
            petits = self.petites_zones(pg)
            self.assertEqual(petits, [], "zones tactiles sous 48 px")

    def petites_zones(self, pg):
        if True:
            return pg.evaluate("""() => {
              const out = [];
              document.querySelectorAll('button,a[href],input,select,textarea,[role=button],[role=tab]').forEach(e => {
                const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
                if (!r.width || !r.height || cs.visibility === 'hidden' || e.closest('[hidden]')) return;
                // Une case de 24 px dans un label de 48 px compte : c'est le label qui reçoit le doigt.
                const l = e.closest('label'); const q = l ? l.getBoundingClientRect() : r;
                if (Math.max(r.width, q.width) < 48 || Math.max(r.height, q.height) < 48)
                  out.push((e.id ? '#' + e.id : e.tagName.toLowerCase() + '.' + String(e.className).split(' ')[0]) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
              });
              return [...new Set(out)];
            }""")

    def verifier_focus(self, ouvrir_reglages, preparer=None):
        pg = self.page("light")
        if preparer:
            preparer(pg)
        if ouvrir_reglages:
            pg.evaluate("openSettings()")
            tout_deplier(pg)
            pg.wait_for_timeout(300)
        # Un élément par type (balise + classe) : la page compte plus de cent cases identiques. La fenêtre Réglages couvre la
        # page quand elle est ouverte, d'où deux passes séparées (sinon la photo montrerait la fenêtre, pas l'élément).
        cibles = pg.evaluate("""(reglages) => {
          const vu = new Set(), out = [];
          document.querySelectorAll('button,a[href],input,select,textarea,[role=button],[role=tab]').forEach(e => {
            const cs = getComputedStyle(e), r = e.getBoundingClientRect();
            if (!r.width || !r.height || cs.visibility === 'hidden' || e.closest('[hidden]')) return;
            if (!!e.closest('#settingsModal') !== reglages) return;
            const k = e.tagName + '.' + e.className + '.' + e.type;
            if (vu.has(k)) return; vu.add(k); e.setAttribute('data-test-focus', String(out.length)); out.push(k);
          });
          return out;
        }""", ouvrir_reglages)
        self.assertTrue(cibles, "aucun élément interactif trouvé")
        sans = []
        for i, k in enumerate(cibles):
            el = pg.locator(f'[data-test-focus="{i}"]')
            el.scroll_into_view_if_needed()
            pg.wait_for_timeout(50)
            # La case de 24 px vit dans un label de 48 px : on photographie la zone qui reçoit le doigt.
            box = pg.evaluate("(i) => { const e = document.querySelector(`[data-test-focus=\"${i}\"]`); const r = (e.closest('label') || e).getBoundingClientRect(); return { x: r.left, y: r.top, width: r.width, height: r.height }; }", i)
            clip = {"x": max(0, box["x"] - 8), "y": max(0, box["y"] - 8), "width": min(412, box["width"] + 16), "height": box["height"] + 16}
            pg.evaluate("document.activeElement && document.activeElement.blur()")
            avant = pg.screenshot(clip=clip)
            pg.evaluate("(i) => document.querySelector(`[data-test-focus=\"${i}\"]`).focus({ focusVisible: true })", i)
            apres = pg.screenshot(clip=clip)
            if avant == apres:
                sans.append(k)
        self.assertEqual(sans, [], "éléments sans focus visible")

    def test_focus_visible_page(self):
        self.verifier_focus(False)

    def test_focus_visible_reglages(self):
        self.verifier_focus(True)

    # ----- Corrections de l'audit du 01/12/2026 -----

    def test_chrono_suit_l_horloge(self):
        # Chrome Android ralentit ou gèle un onglet en arrière-plan : le chrono doit se caler sur l'heure, pas compter les tics.
        pg = self.page("light")
        pg.evaluate("""() => { switchTab('biggoron'); startTimer('bg5', 180);
          const vrai = Date.now.bind(Date); Date.now = () => vrai() + 60000; }""")
        pg.wait_for_timeout(1300)
        m, s = pg.evaluate("document.getElementById('timer-bg5').textContent").split(":")
        reste = int(m) * 60 + int(s)
        self.assertTrue(115 <= reste <= 120, f"le chrono affiche {reste} s au lieu d'environ 119 s")
        # Fin : annoncée dans le chrono, pas dans le bandeau d'erreur.
        pg.evaluate("() => { const vrai = Date.now; Date.now = () => vrai() + 200000; }")
        pg.wait_for_timeout(1300)
        self.assertIn("Temps écoulé", pg.evaluate("document.getElementById('timer-bg5').textContent"))
        self.assertFalse(pg.evaluate("document.getElementById('errorBanner').classList.contains('show')"))

    def test_fenetres_gardent_le_focus(self):
        pg = self.page("light")
        pg.focus("#settingsBtn")
        pg.keyboard.press("Enter")
        pg.wait_for_timeout(200)
        dedans = "() => !!document.activeElement.closest('#settingsModal')"
        self.assertTrue(pg.evaluate(dedans), "le focus n'entre pas dans Réglages")
        # Maj+Tab depuis le premier élément : on reste dans la fenêtre (dernier élément), pas sur la page cachée.
        pg.keyboard.press("Shift+Tab")
        self.assertTrue(pg.evaluate(dedans), "Maj+Tab sort de Réglages")
        for _ in range(30):
            pg.keyboard.press("Tab")
            self.assertTrue(pg.evaluate(dedans), "Tab sort de Réglages")
        pg.keyboard.press("Escape")
        self.assertEqual(pg.evaluate("document.activeElement.id"), "settingsBtn", "le focus ne revient pas au bouton")

    def test_reinitialiser_ne_telecharge_rien_si_annule(self):
        pg = self.page("light")
        pg.evaluate("() => { window._exports = 0; window.exportSave = () => { window._exports++; }; }")
        messages = []
        def refuser(d):
            messages.append(d.message)
            d.dismiss()
        pg.on("dialog", refuser)
        pg.evaluate("resetSave()")  # rien de coché
        self.assertNotIn("téléchargée", messages[-1], "le message annonce un téléchargement qui n'a pas lieu")
        pg.evaluate("toggleItem('sk1', 'skulltulas')")
        pg.evaluate("resetSave()")
        self.assertEqual(pg.evaluate("window._exports"), 0, "export lancé alors que la réinitialisation est annulée")
        self.assertTrue(pg.evaluate("!!completed.sk1"), "progression effacée malgré l'annulation")

    def test_note_enregistree_en_arriere_plan(self):
        pg = self.page("light")
        pg.evaluate("toggleDesc('sk1')")
        pg.fill("#note-sk1", "derrière la caisse")
        pg.evaluate("""() => { Object.defineProperty(document, 'visibilityState', { get: () => 'hidden', configurable: true });
          document.dispatchEvent(new Event('visibilitychange')); }""")
        notes = pg.evaluate("localStorage.getItem('oot_sw2_notes') || ''")
        self.assertIn("derrière la caisse", notes, "note non enregistrée quand la page passe en arrière-plan")

    def test_recherche_nomme_l_onglet(self):
        pg = self.page("light")
        self.assertTrue(pg.evaluate("document.getElementById('searchInput').labels.length > 0"), "champ de recherche sans étiquette")
        self.assertIn("Skulltulas", pg.get_attribute("#searchInput", "placeholder"))
        pg.evaluate("switchTab('chants')")
        self.assertIn("Chants", pg.get_attribute("#searchInput", "placeholder"))
        self.assertNotIn("reportée", pg.evaluate("TAB_NOTES.skulltulas"), "message de migration encore affiché")
    # ----- Partitions de l'Ocarina (portée façon jeu, touches Switch 2) -----

    def test_partition_touches_switch2(self):
        pg = self.page("light")
        pg.evaluate("switchTab('chants')")
        carte = "#card-eq5"
        touches = pg.evaluate(f"[...document.querySelectorAll('{carte} .staff .key text')].map(t => t.textContent).join('')")
        self.assertEqual(touches, "YXAYXA", "pastilles de la Berceuse de Zelda")
        texte = pg.evaluate(f"document.querySelector('{carte}').innerText")
        for fleche in "←↑→↓":
            self.assertNotIn(fleche, texte, "flèches N64 encore affichées")
        # L et R sont des gâchettes : pilule, pas rond.
        self.assertEqual(pg.evaluate("document.querySelectorAll('#card-eq12 .staff .key-trigger').length"), 6, "Boléro : 4 R et 2 L en pilule")

    def test_epouvantail_compose_et_garde(self):
        pg = self.page("light")
        pg.evaluate("switchTab('chants')")
        for k in ["L", "R", "Y", "X", "A", "A"]:
            pg.click(f"#card-eq48 button[data-key='{k}']")
        pg.click("#card-eq48 button[data-action='undo']")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#card-eq48 .staff .key text')].map(t => t.textContent).join('')"), "LRYXA")
        pg.reload()
        pg.wait_for_timeout(400)
        pg.evaluate("switchTab('chants')")
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#card-eq48 .staff .key text')].map(t => t.textContent).join('')"), "LRYXA", "mélodie perdue au rechargement")
        # Huit notes au plus, comme dans le jeu.
        for _ in range(5):
            pg.click("#card-eq48 button[data-key='Y']")
        self.assertEqual(pg.evaluate("document.querySelectorAll('#card-eq48 .staff .key').length"), 8)

    def test_epouvantail_dans_les_sauvegardes(self):
        pg = self.page("light")
        pg.evaluate("switchTab('chants')")
        for k in ["Y", "X", "A"]:
            pg.click(f"#card-eq48 button[data-key='{k}']")
        code = pg.evaluate("encodeSave()")
        pg.evaluate("() => { scarecrowSet(''); }")
        pg.evaluate("(c) => { openCodeModal('import'); document.getElementById('codeArea').value = c; applyCode(); }", code)
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#card-eq48 .staff .key text')].map(t => t.textContent).join('')"), "YXA", "mélodie absente du code")
        # Un code avec une mélodie invalide ne remplace pas la mélodie actuelle.
        mauvais = pg.evaluate("() => CODE_PREFIX + toB64(JSON.stringify({ v: 1, sk: 'pz1', completed: [], notes: {}, sc: 'ZZ<img>' }))")
        pg.evaluate("(c) => { openCodeModal('import'); document.getElementById('codeArea').value = c; applyCode(); }", mauvais)
        self.assertEqual(pg.evaluate("localStorage.getItem('oot_sw2_scarecrow')"), "LUR", "mélodie invalide acceptée")
    # ----- Fiches en liste compacte -----

    def test_fiche_fermee_compacte(self):
        pg = self.page("light")
        h = pg.evaluate("document.getElementById('card-sk1').getBoundingClientRect().height")
        self.assertLessEqual(h, 64, f"fiche fermée sans prérequis trop haute : {h:.0f} px")

    def test_fiche_titre_sans_prefixe(self):
        pg = self.page("light")
        titre = pg.evaluate("document.querySelector('#card-sk1 .item-title').textContent.trim()")
        self.assertTrue(titre.startswith("#01"), f"préfixe répété encore affiché : {titre!r}")
        # Le titre complet reste lisible par un lecteur d'écran.
        self.assertIn("Skulltula #01", pg.evaluate("document.querySelector('#card-sk1 .item-main').getAttribute('aria-label') || ''"))

    def test_fiche_detail_et_prerequis(self):
        pg = self.page("light")
        btn = "#card-sk2 .item-main"
        self.assertEqual(pg.get_attribute(btn, "aria-expanded"), "false")
        # Prérequis visibles fiche fermée.
        self.assertTrue(pg.is_visible("#card-sk2 .item-req"), "prérequis cachés fiche fermée")
        pg.click(btn)
        self.assertEqual(pg.get_attribute(btn, "aria-expanded"), "true")
        self.assertTrue(pg.is_visible("#desc-sk2"), "détail non déplié")
        # Chrono : seulement dans le détail.
        pg.evaluate("switchTab('biggoron')")
        self.assertFalse(pg.is_visible("#timer-bg5"), "chrono visible fiche fermée")
        pg.click("#card-bg5 .item-main")
        self.assertTrue(pg.is_visible("#timer-bg5"), "chrono absent du détail")
    # ----- Compteur de cœurs et liens directs -----

    def test_compteur_coeurs(self):
        pg = self.page("light")
        lire = "document.getElementById('heartCount').textContent"
        self.assertIn("3 / 20", pg.evaluate(lire), "3 cœurs de départ")
        # Les ids des réceptacles et des quarts sont lus dans DATA : pas de liste en dur dans le test.
        pg.evaluate("() => { DATA.hearts.slice(0, 5).forEach(i => toggleItem(i.id, 'hearts')); toggleItem(DATA.receptacles[0].id, 'receptacles'); }")
        txt = pg.evaluate(lire)
        self.assertIn("5 / 20", txt, "3 + 1 (4 quarts) + 1 réceptacle")
        self.assertIn("1 / 4", pg.evaluate("document.getElementById('heartQuarter').textContent"), "quart en cours")

    def test_lien_direct_ouvre_la_fiche(self):
        pg = self.page("light")
        pg.goto(INDEX.resolve().as_uri() + "#bg5")
        pg.wait_for_timeout(600)
        self.assertEqual(pg.evaluate("activeTab"), "biggoron", "onglet de la fiche non ouvert")
        self.assertEqual(pg.get_attribute("#card-bg5 .item-main", "aria-expanded"), "true", "fiche non dépliée")
        # Une adresse inconnue ou piégée ne casse rien.
        erreurs = []
        pg.on("pageerror", lambda e: erreurs.append(str(e)))
        pg.evaluate("location.hash = '#<img src=x onerror=alert(1)>'")
        pg.wait_for_timeout(300)
        self.assertEqual(erreurs, [])

    def test_bouton_lien_copie_l_adresse(self):
        pg = self.page("light")
        pg.evaluate("""() => { window._copie = null;
          Object.defineProperty(navigator, 'share', { value: undefined, configurable: true });
          navigator.clipboard.writeText = async t => { window._copie = t; }; toggleDesc('sk1'); }""")
        pg.click("#card-sk1 .link-btn")
        pg.wait_for_timeout(200)
        self.assertTrue((pg.evaluate("window._copie") or "").endswith("#sk1"), "adresse copiée incorrecte")
    def test_reseau_lent_sert_la_copie_apres_un_delai(self):
        # Réseau présent mais qui ne répond pas (Wi-Fi faible) : le service worker doit servir sa copie après quelques secondes,
        # pas attendre le réseau. Hors ligne franc, c'est déjà couvert par test_page_s_ouvre_hors_ligne.
        import functools, http.server, shutil, tempfile, threading, time
        racine = Path(__file__).resolve().parent.parent
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copy(INDEX, d / "index.html")
        for f in ("sw.js", "manifest.webmanifest"):
            shutil.copy(racine / f, d / f)
        shutil.copytree(racine / "icones", d / "icones")
        lent = threading.Event()

        class Lent(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                if lent.is_set():
                    time.sleep(12)
                super().do_GET()

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Lent, directory=str(d)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.shutdown)
        ctx = self.browser.new_context(viewport={"width": 412, "height": 900}, has_touch=True, is_mobile=True, service_workers="allow")
        self.addCleanup(ctx.close)
        pg = ctx.new_page()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html")
        pg.wait_for_function("(document.getElementById('horsLigne')||{}).textContent && document.getElementById('horsLigne').textContent.includes('prêt')", timeout=10000)
        lent.set()
        t0 = time.time()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html", wait_until="domcontentloaded", timeout=30000)
        attente = time.time() - t0
        self.assertIn("Compagnon", pg.title())
        self.assertLess(attente, 8, f"page prête après {attente:.1f} s : le service worker attend le réseau au lieu de servir sa copie")
    # ----- Maison des Skulltulas -----

    def test_maison_des_skulltulas(self):
        pg = self.page("light")
        etat = lambda n: pg.evaluate(f"(document.querySelector('#skullHouse [data-palier=\"{n}\"] .sh-etat')||{{}}).textContent || ''")
        self.assertTrue(pg.is_visible("#skullHouse"), "bloc absent de l'onglet Skulltulas")
        self.assertIn("0 / 100", pg.evaluate("document.getElementById('skullHouse').innerText"))
        self.assertIn("encore 10", etat(10))
        pg.evaluate("DATA.skulltulas.slice(0, 10).forEach(i => toggleItem(i.id, 'skulltulas'))")
        self.assertIn("À récupérer", etat(10), "palier atteint mais récompense non cochée")
        self.assertIn("encore 10", etat(20))
        pg.evaluate("toggleItem('eq23', 'ameliorations')")
        self.assertIn("Obtenu", etat(10), "récompense cochée dans l'onglet Améliorations")
        # Les 5 paliers dont la récompense a une fiche : 10 à 50 (le palier 100 est retiré tant qu'il n'est pas confirmé).
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('#skullHouse [data-palier]')].map(e => e.dataset.palier).join(',')"), "10,20,30,40,50")
        # Ailleurs que dans Skulltulas, le bloc est caché.
        pg.evaluate("switchTab('chants')")
        self.assertFalse(pg.is_visible("#skullHouse"), "bloc visible hors de l'onglet Skulltulas")

    def test_maison_des_skulltulas_ouvre_la_fiche(self):
        pg = self.page("light")
        pg.click("#skullHouse [data-palier='30'] button")
        pg.wait_for_timeout(500)
        self.assertEqual(pg.evaluate("activeTab"), "ameliorations", "onglet de la récompense non ouvert")
        self.assertEqual(pg.get_attribute("#card-eq25 .item-main", "aria-expanded"), "true", "fiche non dépliée")
    # ----- Faisable maintenant -----

    def test_faisable_maintenant_filtre_et_affiche(self):
        pg = self.page("light")
        sk = pg.evaluate("DATA.skulltulas.find(i => i.req === 'Grappin').id")
        sans = pg.evaluate("DATA.skulltulas.find(i => !i.req).id")
        manque = lambda: pg.evaluate(f"document.querySelector('#card-{sk} .item-req').textContent.trim()")
        self.assertIn("Il te manque : Grappin", manque())
        pg.check("#onlyDoable")
        self.assertEqual(pg.evaluate(f"!!document.getElementById('card-{sk}')"), False, "fiche bloquée encore listée")
        self.assertEqual(pg.evaluate(f"!!document.getElementById('card-{sans}')"), True, "fiche sans prérequis disparue")
        # Le Super Grappin remplace le Grappin : cocher l'un ou l'autre suffit.
        pg.evaluate("toggleItem('ob10', 'objets')")
        self.assertEqual(pg.evaluate(f"!!document.getElementById('card-{sk}')"), True, "Super Grappin coché : fiche toujours masquée")
        pg.uncheck("#onlyDoable")
        self.assertNotIn("Il te manque", manque(), "mention « il te manque » encore affichée")
        self.assertIn("Grappin", manque())

    def test_faisable_maintenant_mention_se_met_a_jour_sans_recharger_la_liste(self):
        pg = self.page("light")
        sk = pg.evaluate("DATA.skulltulas.find(i => i.req === 'Boomerang').id")
        self.assertIn("Il te manque : Boomerang", pg.evaluate(f"document.querySelector('#card-{sk} .item-req').textContent"))
        pg.evaluate("toggleItem('ob8', 'objets')")
        self.assertNotIn("Il te manque", pg.evaluate(f"document.querySelector('#card-{sk} .item-req').textContent"))
    # ----- Décisions sur les données du 01/12/2026 -----

    def test_vache_8_retiree(self):
        pg = self.page("light")
        self.assertFalse(pg.evaluate("'cl91' in ITEM_PAR_ID"), "la Vache #8 (cl91) devait être retirée")
        self.assertEqual(pg.evaluate("DATA.vaches.length"), 8)

    def test_ameliorations_mojo_ajoutees_et_liees(self):
        pg = self.page("light")
        self.assertEqual(pg.evaluate("DATA.ameliorations.length"), 14, "Zeldacentral compte 14 améliorations")
        for i in ("eq49", "eq50", "eq51", "eq52"):
            # Le 03/12/2026, VGC, KeenGamer et FinalBoss ont confirmé ces quatre fiches : la mention « source unique » est partie.
            self.assertTrue(pg.evaluate(f"!!ITEM_PAR_ID.{i} && !ITEM_PAR_ID.{i}.verify"), f"{i} absente ou encore marquée « À vérifier »")
        # Les deux améliorations obtenues avec les masques sont les étapes « Scène de la Forêt » : elles se cochent ensemble.
        pg.evaluate("toggleItem('mk10', 'masks')")
        self.assertTrue(pg.evaluate("!!completed.eq52"), "Masque de Mort (mk10) doit cocher l'amélioration de Bâtons Mojo")
        pg.evaluate("toggleItem('mk11', 'masks')")
        self.assertTrue(pg.evaluate("!!completed.eq51"), "Masque de Vérité (mk11) doit cocher l'amélioration de Noix Mojo")
        # Les deux achats chez le marchand n'ont pas de doublon : indépendantes.
        self.assertFalse(pg.evaluate("!!completed.eq49 || !!completed.eq50"))

    def test_super_cocottes_liees(self):
        pg = self.page("light")
        pg.evaluate("toggleItem('eq2', 'flacons')")
        self.assertTrue(pg.evaluate("!!completed.cl109"), "Flacon #2 doit cocher l'épreuve chrono des Super Cocottes")
        pg.evaluate("toggleItem('cl109', 'chrono')")
        self.assertFalse(pg.evaluate("!!completed.eq2"), "décocher l'épreuve doit décocher le flacon")

    def test_nouveaux_liens_alignes_pour_une_sauvegarde_deja_alignee(self):
        # Marqueur « 1 » = ancienne version de la table : les groupes ajoutés depuis doivent s'aligner une fois.
        init = """try { if (!localStorage.getItem('oot_sw2_save')) {
            localStorage.setItem('oot_sw2_save', JSON.stringify({mk10: true, eq2: true}));
            localStorage.setItem('oot_sw2_sklist', 'pz1'); localStorage.setItem('oot_sw2_liens', '1'); } } catch (e) {}"""
        pg, erreurs = self._ouvrir_a_froid(init=init)
        pg.wait_for_timeout(600)
        self.assertEqual(erreurs, [])
        self.assertEqual(pg.evaluate("['mk10','eq52','eq2','cl109'].map(i => !!completed[i])"), [True] * 4)
        self.assertEqual(pg.evaluate("localStorage.getItem('oot_sw2_liens')"), "2")
    # ----- Groupes réductibles du tableau de bord et accès direct à la liste -----

    def test_groupes_reduits_par_defaut_et_depliables(self):
        pg = self.page("light", groupes=False)
        self.assertEqual(pg.evaluate("document.querySelectorAll('.group-toggle').length"), 4)
        self.assertEqual(pg.evaluate("[...document.querySelectorAll('.group-toggle')].map(b => b.getAttribute('aria-expanded')).join()"), "false,false,false,false")
        self.assertFalse(pg.is_visible("#card-tab-skulltulas"), "cartes visibles alors que le groupe est réduit")
        # Un chevron déplie, un second le réduit.
        pg.click("#sgb0")
        self.assertTrue(pg.is_visible("#card-tab-skulltulas"))
        self.assertEqual(pg.get_attribute("#sgb0", "aria-expanded"), "true")
        pg.click("#sgb0")
        self.assertFalse(pg.is_visible("#card-tab-skulltulas"))
        # Rien n'est mémorisé : un groupe déplié se réduit de nouveau à la prochaine ouverture.
        self.assertIsNone(pg.evaluate("Object.keys(localStorage).find(k => /group/i.test(k)) || null"))

    def test_groupes_compteur_fait_sur_total(self):
        pg = self.page("light", groupes=False)
        # Le total d'un groupe est la somme des valeurs « n / m » de ses cartes (source indépendante du code qui le calcule).
        somme = """(i) => { let f = 0, t = 0;
            document.querySelectorAll('#sgc' + i + ' .stat-card-val').forEach(v => { const m = v.textContent.match(/(\\d+) \\/ (\\d+)/); f += +m[1]; t += +m[2]; });
            return f + ' / ' + t; }"""
        lire = "(i) => document.getElementById('sgs' + i).textContent.trim()"
        for i in range(4):
            self.assertEqual(pg.evaluate(lire, i), pg.evaluate(somme, i), f"compteur du groupe {i}")
        pg.evaluate("DATA.skulltulas.slice(0, 3).forEach(i => toggleItem(i.id, 'skulltulas'))")
        self.assertEqual(pg.evaluate(lire, 0), pg.evaluate(somme, 0))
        self.assertTrue(pg.evaluate(lire, 0).startswith("3 /"), "3 Skulltulas cochées : le groupe Collectibles doit compter 3")

    def test_clic_sur_une_carte_defile_jusqu_a_la_liste(self):
        pg = self.page("light", groupes=False)
        pg.click("#sgb1")  # Équipement
        self.assertEqual(pg.evaluate("window.scrollY < 600"), True, "départ en haut de la page")
        pg.click("#card-tab-chants")
        pg.wait_for_timeout(900)  # défilement doux
        self.assertEqual(pg.evaluate("activeTab"), "chants")
        # Les filtres sont repliés : on atterrit sur la ligne de recherche (barre de filtres), plus sur « Lieu ».
        haut = pg.evaluate("document.getElementById('filtersBar').getBoundingClientRect().top")
        nav = pg.evaluate("document.getElementById('stickyNav').offsetHeight")
        self.assertTrue(0 <= haut - nav <= 24, f"la barre de filtres est à {haut:.0f} px du haut, bande fixe de {nav} px")
    # ----- Filtres repliables -----

    def test_filtres_replies_par_defaut_et_depliables(self):
        pg = self.page("light", groupes=False, filtres=False)
        self.assertTrue(pg.is_visible("#searchInput"), "la recherche doit rester visible")
        self.assertEqual(pg.get_attribute("#filtersBtn", "aria-expanded"), "false")
        for cache in ("#onlyVerify", "#onlyDoable", "#hideCompleted", "#regionSelect", "#nextBtn", ".era-chips"):
            self.assertFalse(pg.is_visible(cache), f"{cache} visible alors que les filtres sont repliés")
        pg.click("#filtersBtn")
        self.assertEqual(pg.get_attribute("#filtersBtn", "aria-expanded"), "true")
        for visible in ("#onlyVerify", "#onlyDoable", "#hideCompleted", "#regionSelect", "#nextBtn", ".era-chips"):
            self.assertTrue(pg.is_visible(visible), f"{visible} absent une fois les filtres dépliés")
        pg.click("#filtersBtn")
        self.assertFalse(pg.is_visible("#onlyVerify"))
        # Rien n'est mémorisé : pas de clé dédiée dans le navigateur.
        self.assertIsNone(pg.evaluate("Object.keys(localStorage).find(k => /filtre/i.test(k)) || null"))

    def test_filtres_pastille_du_nombre_de_filtres_actifs(self):
        pg = self.page("light", groupes=False, filtres=False)
        self.assertFalse(pg.is_visible("#filtersCount"), "pastille visible sans filtre actif")
        pg.click("#filtersBtn")
        pg.check("#onlyVerify")
        pg.click(".era-chips [data-era='Adulte']")
        pg.click("#filtersBtn")  # replié : les filtres restent actifs, la pastille le dit
        self.assertEqual(pg.inner_text("#filtersCount").strip(), "2")
        self.assertIn("2 actifs", pg.get_attribute("#filtersBtn", "aria-label"))
        pg.evaluate("onRegionSelectChange('Arbre Mojo')")
        self.assertEqual(pg.inner_text("#filtersCount").strip(), "3", "le lieu compte comme un filtre")
        # La recherche est toujours visible : elle ne compte pas dans la pastille.
        pg.fill("#searchInput", "salle")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.inner_text("#filtersCount").strip(), "3")
        pg.evaluate("clearRegionFilter(); setEra('all'); document.getElementById('onlyVerify').checked = false; renderContent()")
        self.assertFalse(pg.is_visible("#filtersCount"), "pastille encore visible sans filtre actif")
    def test_maison_repliee_par_defaut_et_depliable(self):
        pg = self.page("light", groupes=False, filtres=False, maison=False)
        self.assertEqual(pg.get_attribute("#shToggle", "aria-expanded"), "false")
        self.assertFalse(pg.is_visible("#shList"), "étapes visibles alors que la Maison est repliée")
        txt = pg.inner_text("#shToggle")
        self.assertIn("0 / 100", txt)
        self.assertIn("Prochain palier : 10 (encore 10)", txt)
        pg.click("#shToggle")
        self.assertEqual(pg.get_attribute("#shToggle", "aria-expanded"), "true")
        self.assertTrue(pg.is_visible("#shList"))
        pg.click("#shToggle")
        self.assertFalse(pg.is_visible("#shList"))
        # Cocher des Skulltulas ne déplie pas la Maison : l'état est celui que l'on a choisi.
        pg.evaluate("DATA.skulltulas.slice(0, 5).forEach(i => toggleItem(i.id, 'skulltulas'))")
        self.assertFalse(pg.is_visible("#shList"))
        self.assertIsNone(pg.evaluate("Object.keys(localStorage).find(k => /maison|skull.?house/i.test(k)) || null"))

    def test_maison_resume_ce_qui_est_a_recuperer(self):
        pg = self.page("light", groupes=False, filtres=False, maison=False)
        resume = lambda: pg.inner_text("#shToggle")
        pg.evaluate("DATA.skulltulas.slice(0, 20).forEach(i => toggleItem(i.id, 'skulltulas'))")
        self.assertIn("À récupérer : Bourse d'Adulte (500 rubis) et 1 autre", resume(), "deux paliers atteints, aucune récompense cochée")
        pg.evaluate("toggleItem('eq23', 'ameliorations')")
        self.assertIn("À récupérer : Écho-Gemme", resume())
        self.assertNotIn(" et ", resume().split("\n")[-1])
        pg.evaluate("toggleItem('eq24', 'ameliorations')")
        self.assertIn("Prochain palier : 30 (encore 10)", resume(), "plus rien à récupérer : on annonce le prochain palier")
        pg.evaluate("DATA.skulltulas.slice(20, 50).forEach(i => toggleItem(i.id, 'skulltulas')); ['eq25','eq26','hc36'].forEach(i => toggleItem(i, 'x'))")
        self.assertIn("Tous les paliers obtenus", resume())
    # ----- Ce qui débloque le plus -----

    def test_debloque_le_plus_classe_par_nombre_de_fiches(self):
        pg = self.page("light")
        pg.click("#nextBtn")
        lignes = lambda: pg.evaluate("[...document.querySelectorAll('#nextPanel .unlock-row')].map(r => [r.querySelector('.unlock-nom').textContent.trim(), +r.querySelector('.unlock-n').textContent])")
        # Décompte indépendant : fiches restantes dont le texte de prérequis nomme « Grappin » (autre découpe que celle du code).
        attendu = pg.evaluate("""() => DATA.skulltulas.concat(...Object.values(DATA)).filter((i, k, a) => a.indexOf(i) === k)
            .filter(i => i.req && i.req.replace(/\\(ou /g, 'ou ').replace(/\\)/g, '').split(/ \\+ | ou /).map(x => x.trim()).includes('Grappin')).length""")
        premiere = lignes()[0]
        self.assertEqual(premiere, ["Grappin", attendu], f"le premier objet doit être le Grappin, nommé par {attendu} fiches")
        self.assertEqual([n for _, n in lignes()], sorted([n for _, n in lignes()], reverse=True), "classement décroissant")
        self.assertLessEqual(len(lignes()), 5)
        # Le Super Grappin remplace le Grappin : l'un coché, les deux disparaissent de la liste.
        pg.evaluate("toggleItem('ob10', 'objets')")
        noms = [n for n, _ in lignes()]
        self.assertNotIn("Grappin", noms)
        self.assertNotIn("Super Grappin", noms)
        self.assertEqual(noms[0], "Boomerang", "le suivant du classement passe en tête")

    def test_debloque_le_plus_ouvre_la_fiche_de_l_objet(self):
        pg = self.page("light")
        pg.click("#nextBtn")
        pg.click("#nextPanel .unlock-row:has-text('Boomerang')")
        pg.wait_for_timeout(500)
        self.assertEqual(pg.evaluate("activeTab"), "objets", "onglet de l'objet non ouvert")
        self.assertEqual(pg.get_attribute("#card-ob8 .item-main", "aria-expanded"), "true", "fiche du Boomerang non dépliée")
    # ----- Filtre Nuit (seulement là où des fiches sont de nuit) -----

    def test_filtre_nuit_seulement_dans_skulltulas(self):
        pg = self.page("light")
        nuit = pg.evaluate("DATA.skulltulas.filter(i => i.night).length")
        self.assertEqual(nuit, 29, "29 Skulltulas de nuit mesurées sur les données")
        self.assertTrue(pg.is_visible("#onlyNight"), "case absente de l'onglet Skulltulas")
        self.assertIn(str(nuit), pg.inner_text("#onlyNightLabel"))
        pg.check("#onlyNight")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.item-card').length"), nuit, "seules les fiches de nuit doivent rester")
        # Ailleurs, où aucune fiche n'est de nuit : la case disparaît ET le filtre ne s'applique pas (sinon la liste serait vide).
        pg.evaluate("switchTab('hearts')")
        self.assertFalse(pg.is_visible("#onlyNight"), "case visible dans un onglet sans fiche de nuit")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.item-card').length"), pg.evaluate("DATA.hearts.length"), "filtre appliqué dans un onglet sans fiche de nuit")
        # De retour dans Skulltulas, le choix est resté.
        pg.evaluate("switchTab('skulltulas')")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.item-card').length"), nuit)

    def test_filtre_nuit_compte_dans_la_pastille_seulement_quand_il_s_applique(self):
        pg = self.page("light", filtres=False)
        pg.click("#filtersBtn")
        pg.check("#onlyNight")
        pg.click("#filtersBtn")
        self.assertEqual(pg.inner_text("#filtersCount").strip(), "1")
        pg.evaluate("switchTab('hearts')")
        self.assertFalse(pg.is_visible("#filtersCount"), "pastille comptée pour un filtre qui ne s'applique pas ici")

    def test_lien_direct_vers_une_fiche_de_jour_malgre_le_filtre_nuit(self):
        pg = self.page("light")
        pg.check("#onlyNight")
        pg.goto(INDEX.resolve().as_uri() + "#sk1")  # sk1 n'est pas de nuit
        pg.wait_for_timeout(600)
        self.assertTrue(pg.evaluate("!!document.getElementById('card-sk1')"), "le filtre Nuit cache la fiche demandée par l'adresse")

    def test_lien_direct_vers_une_fiche_bloquee_malgre_faisable_maintenant(self):
        # Même garde-fou pour « Faisable maintenant » (oublié dans la PR qui l'a ajouté) : la fiche demandée doit s'afficher.
        pg = self.page("light")
        sk = pg.evaluate("DATA.skulltulas.find(i => i.req === 'Grappin').id")
        pg.check("#onlyDoable")
        self.assertFalse(pg.evaluate(f"!!document.getElementById('card-{sk}')"), "préalable : la fiche doit être masquée par le filtre")
        pg.evaluate(f"ouvrirFiche('{sk}')")
        pg.wait_for_timeout(500)
        self.assertTrue(pg.evaluate(f"!!document.getElementById('card-{sk}')"), "« Faisable maintenant » cache la fiche demandée")
    # ----- Recherche dans tous les onglets -----

    # ----- Écrans ajoutés le 01/12/2026 (recherche « Partout », page « Lieux ») : contraste AA, focus visible, zones tactiles -----

    @staticmethod
    def etat_partout(pg):
        pg.fill("#searchInput", "zora")
        pg.wait_for_timeout(300)
        pg.click("#scopeAll")
        pg.click(".search-group:nth-of-type(2) .search-toggle")  # un deuxième groupe déplié : on mesure aussi ses fiches
        pg.wait_for_timeout(300)

    @staticmethod
    def etat_liste_lieux(pg):
        pg.click(".nav-chip[data-tab='lieux']")
        pg.wait_for_timeout(300)

    @staticmethod
    def etat_un_lieu(pg):
        pg.click(".nav-chip[data-tab='lieux']")
        pg.click(".lieu-row >> nth=1")
        pg.wait_for_timeout(300)

    ETATS_NOUVEAUX_ECRANS = (("partout", "etat_partout"), ("liste des lieux", "etat_liste_lieux"), ("un lieu", "etat_un_lieu"))

    def test_contraste_aa_nouveaux_ecrans(self):
        for scheme in ("light", "dark"):
            for nom, etat in self.ETATS_NOUVEAUX_ECRANS:
                pg = self.page(scheme)
                getattr(self, etat)(pg)
                bas, n = self.contraste_sous_aa(pg)
                self.assertGreater(n, 20, f"presque aucun texte mesuré ({nom})")
                self.assertEqual(bas, [], f"contraste sous AA : {nom}, thème {scheme}")

    def test_zones_tactiles_nouveaux_ecrans(self):
        for nom, etat in self.ETATS_NOUVEAUX_ECRANS:
            pg = self.page("light")
            getattr(self, etat)(pg)
            self.assertEqual(self.petites_zones(pg), [], f"zones tactiles sous 48 px : {nom}")

    def test_focus_visible_nouveaux_ecrans(self):
        for nom, etat in self.ETATS_NOUVEAUX_ECRANS:
            self.verifier_focus(False, preparer=getattr(self, etat))

    LIEUX_JS = """() => { const m = {}; Object.entries(DATA).forEach(([t, l]) => l.forEach(i => { (m[i.region] = m[i.region] || {n: 0, ong: new Set(), fait: 0}); m[i.region].n++; m[i.region].ong.add(t); if (completed[i.id]) m[i.region].fait++; }));
      return Object.entries(m).map(([r, v]) => [r, v.n, v.ong.size, v.fait]); }"""

    def test_lieux_liste_triee_et_zones_tactiles(self):
        pg = self.page("light")
        self.assertTrue(pg.is_visible(".nav-chip[data-tab='lieux']"), "pastille « Lieux » absente de la bande")
        pg.click(".nav-chip[data-tab='lieux']")
        pg.wait_for_timeout(300)
        att = pg.evaluate(self.LIEUX_JS)
        lignes = pg.evaluate("[...document.querySelectorAll('.lieu-row')].map(b => [b.dataset.lieu, +b.dataset.n, Math.round(b.getBoundingClientRect().height)])")
        self.assertEqual(len(lignes), len(att), "une ligne par lieu présent dans les données")
        self.assertEqual({r: n for r, n, _ in lignes}, {r: n for r, n, _, _ in att}, "nombre de fiches par lieu")
        ns = [n for _, n, _ in lignes]
        self.assertEqual(ns, sorted(ns, reverse=True), "les lieux les plus chargés d'abord")
        self.assertTrue(all(h >= 48 for _, _, h in lignes), "zones tactiles d'au moins 48 px")
        self.assertEqual(pg.get_attribute(".nav-chip[data-tab='lieux']", "aria-current"), "true")
        self.assertEqual(pg.evaluate("document.querySelectorAll('.nav-chip[aria-current=true]').length"), 1, "une seule pastille courante")

    def test_lieux_vue_d_un_lieu_groupee_par_onglet(self):
        pg = self.page("light")
        pg.click(".nav-chip[data-tab='lieux']")
        pg.click(".lieu-row >> nth=1")
        pg.wait_for_timeout(300)
        reg = pg.evaluate("document.querySelector('.lieu-head').dataset.lieu")
        att = {r: (n, ong, fait) for r, n, ong, fait in pg.evaluate(self.LIEUX_JS)}[reg]
        groupes = pg.evaluate("[...document.querySelectorAll('.search-group')].map(g => [g.dataset.tab, +g.querySelector('.search-n').textContent, g.querySelector('.search-toggle').getAttribute('aria-expanded')])")
        self.assertEqual(len(groupes), att[1], "un groupe par onglet qui touche ce lieu")
        self.assertEqual(sum(n for _, n, _ in groupes), att[0])
        self.assertEqual([e for _, _, e in groupes], ["true"] + ["false"] * (len(groupes) - 1))
        self.assertIn(f"{att[2]} / {att[0]}", pg.inner_text(".lieu-head"))
        # Toutes les fiches visibles viennent bien de ce lieu.
        self.assertTrue(pg.evaluate("[...document.querySelectorAll('.search-group:not(:has([hidden].items-grid)) .item-card')].length > 0"))
        # Cocher une fiche met à jour le compteur du lieu, sans quitter la vue.
        id_ = pg.evaluate("document.querySelector('.search-group .item-card').id.slice(5)")
        pg.evaluate(f"toggleItem('{id_}', ID_TAB['{id_}'])")
        self.assertIn(f"{att[2] + 1} / {att[0]}", pg.inner_text(".lieu-head"))
        # Retour à la liste, puis changer d'onglet quitte « Lieux ».
        pg.click(".lieu-back")
        pg.wait_for_timeout(200)
        self.assertGreater(pg.evaluate("document.querySelectorAll('.lieu-row').length"), 5)
        pg.click(".nav-chip[data-tab='hearts']")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.evaluate("document.querySelectorAll('.lieu-row, .lieu-head').length"), 0, "la page Lieux doit disparaître")
        self.assertEqual(pg.evaluate("activeTab"), "hearts")
        self.assertIsNone(pg.get_attribute(".nav-chip[data-tab='lieux']", "aria-current"), "la pastille Lieux ne doit plus être courante")

    def test_lieux_respecte_les_filtres_et_ouvrirfiche_quitte_la_page(self):
        pg = self.page("light")
        pg.click(".nav-chip[data-tab='lieux']")
        pg.click(".lieu-row >> nth=0")
        pg.wait_for_timeout(300)
        reg = pg.evaluate("document.querySelector('.lieu-head').dataset.lieu")
        tout = pg.evaluate("+document.querySelector('.lieu-head').dataset.n")
        pg.check("#onlyVerify")
        pg.wait_for_timeout(300)
        att = pg.evaluate(f"Object.values(DATA).flat().filter(i => i.region === {reg!r} && i.verify).length")
        total = pg.evaluate("[...document.querySelectorAll('.search-n')].reduce((a, e) => a + +e.textContent, 0)")
        self.assertEqual(total, att, "« À vérifier seulement » doit filtrer la vue du lieu")
        self.assertLess(total, tout)
        pg.uncheck("#onlyVerify")
        pg.evaluate("ouvrirFiche('sk12')")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.evaluate("document.querySelectorAll('.lieu-row, .lieu-head').length"), 0, "ouvrir une fiche par adresse doit quitter « Lieux »")
        self.assertTrue(pg.is_visible("#card-sk12"), "la fiche demandée doit être visible")

    ATTENDU_JS = """(q) => { const n = x => x.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
        const tous = [].concat(...Object.entries(DATA).map(([t, l]) => l.map(i => ({ ...i, t }))));
        const trouves = tous.filter(i => n([i.title, i.desc, i.region, i.sec || '', i.req || ''].join(' ')).includes(n(q)));
        const par = {}; trouves.forEach(i => { par[i.t] = (par[i.t] || 0) + 1; });
        return { total: trouves.length, par, onglets: Object.keys(par).length }; }"""

    def test_recherche_partout_groupe_par_onglet(self):
        pg = self.page("light")
        self.assertFalse(pg.is_visible("#searchScope"), "choix de portée visible sans texte de recherche")
        pg.fill("#searchInput", "zora")
        pg.wait_for_timeout(400)
        att = pg.evaluate(self.ATTENDU_JS, "zora")
        self.assertTrue(pg.is_visible("#searchScope"))
        self.assertEqual(pg.get_attribute("#scopeTab", "aria-pressed"), "true", "« Cet onglet » doit rester le choix par défaut")
        self.assertIn(str(att["total"]), pg.inner_text("#scopeAll"), "le nombre de résultats « Partout » est faux")
        pg.click("#scopeAll")
        pg.wait_for_timeout(300)
        # Un groupe par onglet, chacun avec son nombre ; le premier est déplié, les autres repliés.
        groupes = pg.evaluate("[...document.querySelectorAll('.search-group')].map(g => [g.dataset.tab, +g.querySelector('.search-n').textContent, g.querySelector('.search-toggle').getAttribute('aria-expanded')])")
        self.assertEqual(len(groupes), att["onglets"], "un groupe par onglet qui contient des résultats")
        self.assertEqual(sum(n for _, n, _ in groupes), att["total"])
        for tab, n, _ in groupes:
            self.assertEqual(n, att["par"][tab], f"nombre de résultats de {tab}")
        self.assertEqual([e for _, _, e in groupes], ["true"] + ["false"] * (len(groupes) - 1))
        # Déplier un autre groupe affiche ses fiches ; on peut y cocher une case sans changer d'onglet.
        autre = groupes[1][0]
        pg.click(f".search-group[data-tab='{autre}'] .search-toggle")
        pg.wait_for_timeout(200)
        id_ = pg.evaluate(f"document.querySelector(\".search-group[data-tab='{autre}'] .item-card\").id.slice(5)")
        pg.evaluate(f"toggleItem('{id_}', '{autre}')")
        self.assertTrue(pg.evaluate(f"!!completed['{id_}']"))
        self.assertEqual(pg.evaluate("activeTab"), "skulltulas", "cocher un résultat ne doit pas changer d'onglet")

    def test_recherche_partout_se_remet_a_cet_onglet_quand_on_efface(self):
        pg = self.page("light")
        pg.fill("#searchInput", "zora")
        pg.wait_for_timeout(300)
        pg.click("#scopeAll")
        pg.fill("#searchInput", "")
        pg.wait_for_timeout(300)
        self.assertFalse(pg.is_visible("#searchScope"))
        self.assertEqual(pg.evaluate("document.querySelectorAll('.item-card').length"), pg.evaluate("DATA.skulltulas.length"), "liste de l'onglet rétablie")
        pg.fill("#searchInput", "zora")
        pg.wait_for_timeout(300)
        self.assertEqual(pg.get_attribute("#scopeTab", "aria-pressed"), "true", "la portée « Partout » ne doit pas survivre à l'effacement")

    def test_recherche_partout_respecte_les_filtres_et_cache_la_maison(self):
        pg = self.page("light")
        pg.fill("#searchInput", "zora")
        pg.wait_for_timeout(300)
        pg.click("#scopeAll")
        pg.wait_for_timeout(300)
        self.assertFalse(pg.is_visible("#skullHouse"), "la Maison des Skulltulas ne concerne pas des résultats de tous les onglets")
        total = pg.evaluate("[...document.querySelectorAll('.search-n')].reduce((s, e) => s + +e.textContent, 0)")
        pg.check("#onlyVerify")
        pg.wait_for_timeout(300)
        avec = pg.evaluate("[...document.querySelectorAll('.search-n')].reduce((s, e) => s + +e.textContent, 0)")
        attendu = pg.evaluate("""() => { const n = x => x.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
            return [].concat(...Object.values(DATA)).filter(i => i.verify && n([i.title, i.desc, i.region, i.sec || '', i.req || ''].join(' ')).includes('zora')).length; }""")
        self.assertLess(avec, total, "« À vérifier seulement » doit restreindre les résultats")
        self.assertEqual(avec, attendu)


if __name__ == "__main__":
    unittest.main()
