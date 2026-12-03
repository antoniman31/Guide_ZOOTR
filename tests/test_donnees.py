"""Niveau rapide : aucun navigateur, bibliothèque standard + node pour la syntaxe et la migration."""
import json, os, re, subprocess, tempfile, unittest
from pathlib import Path

# INDEX permet de viser une copie sabotée pour voir un test échouer (règle « un test ne compte qu'après l'avoir vu échouer »).
INDEX = Path(os.environ.get("INDEX", Path(__file__).resolve().parent.parent / "index.html"))
HTML = INDEX.read_text(encoding="utf-8")
SCRIPT = max(re.findall(r"<script>(.*?)</script>", HTML, re.S), key=len)


class Donnees(unittest.TestCase):
    def test_syntaxe_js(self):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(SCRIPT)
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        os.unlink(f.name)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_fiches(self):
        ids = re.findall(r'^\s*\{ id: "([a-z]+\d+)"', HTML, re.M)
        # 411 : 418 sur la v5.1, moins la Vache #8 (cl91), plus 4 améliorations Mojo (01/12/2026), moins les 10 Grands Poes retirés (03/12/2026) ;
        # un changement voulu se met à jour ici, dans la même PR.
        self.assertEqual(len(ids), 411)
        self.assertEqual(len(set(ids)), len(ids), "ids en double")

    def test_grands_poes_retires_et_ids_non_reutilises(self):
        # Antoni a gardé l'onglet Âmes (mêmes 10 fantômes) et retiré Grands Poes le 03/12/2026. Les ids cl1 à cl10 ne doivent jamais
        # être réutilisés : une ancienne sauvegarde les porte encore (voir la migration oot_sw2_poes).
        self.assertNotRegex(HTML, r'^\s*poes: \[', "le tableau DATA.poes doit avoir disparu")
        self.assertFalse('id: "poes"' in HTML, "l'onglet poes ne doit plus être dans TABS")
        ids = set(re.findall(r'^\s*\{ id: "([a-z]+\d+)"', HTML, re.M))
        self.assertEqual(sorted(ids & {f"cl{i}" for i in range(1, 11)}), [], "ids cl1 à cl10 réutilisés")

    def test_chaque_icone_utilisee_existe(self):
        # Un « <use href="#ic-…"> » vers un symbole absent s'affiche vide, sans aucune erreur : rien d'autre ne le signale.
        utilisees = set(re.findall(r"#(ic-[\w-]+)", HTML)) | set(re.findall(r'icon: "(ic-[\w-]+)"', HTML))
        definies = set(re.findall(r'<symbol id="(ic-[\w-]+)"', HTML))
        self.assertEqual(sorted(utilisees - definies), [], "icônes utilisées mais sans <symbol>")

    def test_icones_material_sont_la_variante_arrondie(self):
        # Règle commune : Material Symbols, variante arrondie. Le tracé de chaque symbole est comparé à celui relevé dans la source
        # officielle (tests/icones_material.json) ; un symbole ni dans cette liste ni dans « hors Material » est un oubli.
        ref = json.loads((Path(__file__).parent / "icones_material.json").read_text(encoding="utf-8"))
        symboles = {m.group(1): re.sub(r"\s+", " ", re.search(r' d="([^"]+)"', m.group(2)).group(1)) if re.search(r' d="', m.group(2)) else None
                    for m in re.finditer(r'<symbol id="(ic-[\w-]+)"[^>]*>(.*?)</symbol>', HTML, re.S)}
        hors = set(ref["_hors_material"]["ids"])
        self.assertEqual(sorted(set(symboles) - set(ref["icones"]) - hors), [], "symbole absent de icones_material.json")
        pas_arrondis = [i for i, v in ref["icones"].items() if symboles.get(i) != v["d"]]
        self.assertEqual(pas_arrondis, [], "symboles dont le tracé n'est pas celui de la variante arrondie officielle")

    def test_chaque_fiche_a_un_texte(self):
        for m in re.finditer(r'^\s*\{ id: "([a-z]+\d+)".*$', HTML, re.M):
            self.assertRegex(m.group(0), r'desc: "[^"]{3,}', m.group(1))

    def test_pas_de_vous_imperatif(self):
        # Style décidé en v4.9 : infinitif, jamais « vous » dans les descriptions.
        for m in re.finditer(r'^\s*\{ id: "([a-z]+\d+)".*?desc: "((?:[^"\\]|\\.)*)"', HTML, re.M):
            self.assertNotRegex(m.group(2), r"(?i)\b(vous|votre|vos)\b", m.group(1))


class Peche(unittest.TestCase):
    def fiche(self, ident):
        return re.search(r'^\s*\{ id: "%s".*$' % ident, HTML, re.M).group(0)

    def test_seuils_du_remake_selon_puissance_zelda(self):
        # Puissance Zelda (remake) : plus de 50 cm pour l'enfant, plus de 60 cm pour l'Écaille d'Or. Les livres du jeu d'origine
        # ne restent qu'en mention dans « À vérifier ».
        self.assertIn("plus de 60 cm", self.fiche("eq35").split("verify:")[0])
        self.assertIn("plus de 50 cm", self.fiche("hc27").split("verify:")[0])


class Pwa(unittest.TestCase):
    RACINE = Path(__file__).resolve().parent.parent

    def test_manifeste_et_icones(self):
        import struct
        m = json.loads((self.RACINE / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual(m["display"], "standalone")
        self.assertEqual(m["start_url"], "./")  # relatif : la page est servie sous /Guide_ZOOTR/
        self.assertTrue(any(i.get("purpose") == "maskable" for i in m["icons"]), "pas d'icône maskable")
        for i in m["icons"]:
            png = (self.RACINE / i["src"]).read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n", i["src"])
            largeur, hauteur = struct.unpack(">II", png[16:24])
            self.assertEqual(f"{largeur}x{hauteur}", i["sizes"], i["src"])

    def test_page_contient_l_ecran_de_demarrage(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertIn('id="splash"', html)
        self.assertIn("initSplash();", html)
        self.assertIn("oot_splash_vu", html)

    def test_page_relie_le_manifeste_et_enregistre_le_sw(self):
        self.assertIn('<link rel="manifest" href="manifest.webmanifest">', HTML)
        self.assertIn('register("sw.js")', HTML)
        self.assertIn('id="horsLigne"', HTML)

    def test_sw_precache_des_fichiers_existants(self):
        sw = (self.RACINE / "sw.js").read_text(encoding="utf-8")
        self.assertEqual(sw.count('"oot-__COMMIT__"'), 1)
        liste = re.search(r"const FICHIERS = \[(.*?)\];", sw, re.S).group(1)
        for f in re.findall(r'"\./([^"]*)"', liste):
            if f and f != "index.html":
                self.assertTrue((self.RACINE / f).is_file(), f"précache d'un fichier absent : {f}")


class BordABord(unittest.TestCase):
    """Bord à bord : la page s'étend sous les barres système (viewport-fit=cover), donc les éléments collés aux bords
    gardent une marge sûre (env(safe-area-inset-*)). Sans encoche ces marges valent 0 : la mise en page ne change pas."""

    def bloc(self, selecteur):
        m = re.search(r"(?<![\w.-])" + re.escape(selecteur) + r"\s*\{([^}]*)\}", HTML)
        self.assertIsNotNone(m, selecteur + " introuvable")
        return m.group(1)

    def test_viewport_fit_cover(self):
        meta = re.search(r'<meta name="viewport"[^>]*>', HTML).group(0)
        self.assertIn("viewport-fit=cover", meta)

    def test_marges_sures_sur_les_elements_colles_aux_bords(self):
        self.assertIn("env(safe-area-inset-top", self.bloc(".sticky-nav"), "bande collée en haut")
        self.assertIn("env(safe-area-inset-bottom", self.bloc(".undo-bar"), "barre d'annulation en bas")
        self.assertIn("env(safe-area-inset-bottom", self.bloc(".export-nudge"), "rappel d'export en bas")
        # Côtés (paysage avec encoche) : jetons --marge-g / --marge-d, utilisés par le conteneur et par la bande.
        self.assertRegex(HTML, r"--marge-g:[^;]*env\(safe-area-inset-left")
        self.assertRegex(HTML, r"--marge-d:[^;]*env\(safe-area-inset-right")
        self.assertIn("var(--marge-g)", self.bloc(".container"))
        self.assertIn("var(--marge-d)", self.bloc(".sticky-nav"))


class Signature(unittest.TestCase):
    def test_texte_exact(self):
        # Même texte dans toutes les langues (règle commune « Interface »).
        self.assertIn("Fait par <b>AntoniMan31/Claude Code</b>", HTML)

    def test_version_non_vide(self):
        # Dans le dépôt, la version est un marqueur remplacé au déploiement ; jamais une valeur figée ni vide.
        self.assertIn('const BUILD_INFO = "__COMMIT__";', HTML)
        self.assertIn('const BUILD_DATE = "__DATE__";', HTML)


class Injection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util
        spec = importlib.util.spec_from_file_location("injecter", Path(__file__).resolve().parent.parent / "scripts" / "injecter_version.py")
        cls.inj = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.inj)

    def test_remplace_commit_et_date(self):
        out = self.inj.injecter(HTML, "a1b2c3d", "2026-12-01")
        self.assertIn('const BUILD_INFO = "a1b2c3d";', out)
        self.assertIn('const BUILD_DATE = "2026-12-01";', out)
        self.assertNotIn("__COMMIT__", out)

    def test_refuse_commit_ou_date_invalides(self):
        for commit, date in (("", "2026-12-01"), ("XYZ", "2026-12-01"), ("a1b2c3d", "01/12/2026")):
            with self.assertRaises(ValueError):
                self.inj.injecter(HTML, commit, date)

    def test_refuse_marqueur_absent(self):
        with self.assertRaises(ValueError):
            self.inj.injecter(HTML.replace("__COMMIT__", "v5"), "a1b2c3d", "2026-12-01")

    def test_date_paris_changements_d_heure(self):
        import datetime as dt
        utc = dt.timezone.utc
        cas = [
            (dt.datetime(2026, 12, 1, 8, 0, tzinfo=utc), "2026-12-01"),
            (dt.datetime(2026, 3, 28, 23, 30, tzinfo=utc), "2026-03-29"),   # hiver : UTC+1, minuit passé à Paris
            (dt.datetime(2026, 3, 29, 22, 30, tzinfo=utc), "2026-03-30"),   # été, juste après le passage à l'heure d'été : UTC+2
            (dt.datetime(2026, 10, 24, 22, 30, tzinfo=utc), "2026-10-25"),  # été : UTC+2
            (dt.datetime(2026, 10, 25, 23, 30, tzinfo=utc), "2026-10-26"),  # hiver : UTC+1
        ]
        for instant, attendu in cas:
            self.assertEqual(self.inj.date_paris(instant), attendu, instant.isoformat())
        with self.assertRaises(ValueError):
            self.inj.date_paris(dt.datetime(2026, 12, 1, 8, 0))

    def test_dossier_publie(self):
        with tempfile.TemporaryDirectory() as d:
            sortie = Path(d) / "site"
            self.assertEqual(self.inj.main(["--sortie", str(sortie), "--commit", "a1b2c3d", "--instant", "2026-12-01T08:00:00+00:00"]), 0)
            self.assertIn('const BUILD_INFO = "a1b2c3d";', (sortie / "index.html").read_text(encoding="utf-8"))
            self.assertTrue((sortie / "versions").is_dir())
            # PWA : le service worker publié porte le commit, le manifeste et les icônes suivent.
            sw = (sortie / "sw.js").read_text(encoding="utf-8")
            self.assertIn('const CACHE = "oot-a1b2c3d";', sw)
            self.assertNotIn("__COMMIT__", sw)
            self.assertTrue((sortie / "manifest.webmanifest").is_file())
            self.assertTrue((sortie / "icones" / "icone-512.png").is_file())

    def test_sw_refuse_marqueur_absent_ou_commit_invalide(self):
        with self.assertRaises(ValueError):
            self.inj.injecter_sw("const CACHE = 'x';", "a1b2c3d")
        with self.assertRaises(ValueError):
            self.inj.injecter_sw((Path(__file__).resolve().parent.parent / "sw.js").read_text(encoding="utf-8"), "pas-un-sha")
            self.assertTrue((sortie / ".nojekyll").exists())


class Migration(unittest.TestCase):
    """Rejoue migrateSkIds et SK_MAP dans node, comme au premier chargement de la v5.0."""

    @classmethod
    def setUpClass(cls):
        m_map = re.search(r"^const SK_MAP = (\{.*?\});", SCRIPT, re.S | re.M)
        m_fn = re.search(r"^function migrateSkIds\(obj\) \{.*?^\}", SCRIPT, re.S | re.M)
        assert m_map and m_fn, "SK_MAP ou migrateSkIds introuvable"
        cls.code = f"const SK_MAP = {m_map.group(1)};\n{m_fn.group(0)}\n"
        cls.sk_map = json.loads(m_map.group(1))

    def run_js(self, entree):
        prog = self.code + f"console.log(JSON.stringify(migrateSkIds({json.dumps(entree)})));"
        r = subprocess.run(["node", "-e", prog], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_ancien_vers_nouveau(self):
        # sk1 (Frères Je-Sais-Tout) devient sk5 ; sk4 (salle centrale de l'Arbre Mojo) devient sk1 ; sk13 n'a pas d'équivalent sûr.
        res = self.run_js({"sk1": True, "sk4": True, "sk13": True, "hc1": True})
        self.assertEqual(res["out"], {"sk5": True, "sk1": True, "hc1": True})
        self.assertEqual(res["lost"], 1)

    def test_cibles_uniques_et_existantes(self):
        cibles = list(self.sk_map.values())
        self.assertEqual(len(cibles), len(set(cibles)), "deux anciens ids vers le même nouvel id")
        ids = set(re.findall(r'^\s*\{ id: "(sk\d+)"', HTML, re.M))
        self.assertTrue(set(cibles) <= ids)

    def test_autres_cles_intactes(self):
        res = self.run_js({"cl84": True, "hc7": True})
        self.assertEqual(res["out"], {"cl84": True, "hc7": True})


class Prerequis(unittest.TestCase):
    """Table de correspondance « Faisable maintenant » : chaque prérequis (texte libre des fiches) relié aux fiches d'objets.
    La table attendue est écrite ici, à part, d'après les choix d'Antoni (01/12/2026) : deux listes indépendantes qui doivent concorder."""

    ATTENDU = {
        "Grappin": {"ob9", "ob10"},          # le Super Grappin remplace le Grappin dans le jeu
        "Super Grappin": {"ob10"}, "Boomerang": {"ob8"}, "Bombes": {"ob13"}, "Sac de Bombes": {"ob13"},
        "Épona": {"eq6"},                    # repère : le Chant d'Épona
        "Insecte en flacon": {"eq1", "eq2", "eq3", "eq4", "eq47"},   # n'importe quel flacon
        "Chant de l'Épouvantail": {"eq48"}, "Haricot Magique": {"ob19"}, "Lance-Pierre des Fées": {"ob6"},
        "Monocle de Vérité": {"eq40"}, "Bottes de Plomb": {"eq38"}, "Boléro du Feu": {"eq12"},
        "Chant des Tempêtes": {"eq10"}, "Chant du Temps": {"eq9"}, "Requiem des Esprits": {"eq14"},
        "Masse des Titans": {"ob11"}, "Arc des Fées": {"ob7"}, "Bracelet Goron": {"ob12"}, "Gantelets d'Argent": {"eq42"},
        "Bottes des Airs": {"eq39"}, "Ocarina du Temps": {"ob18"}, "Tunique Goron": {"eq36"}, "Tunique Zora": {"eq37"},
        "Écaille d'Or": {"eq35"}, "Bâton Mojo": {"ob15"},
        "3 Pierres": {"pg33", "pg34", "pg35"}, "4 masques vendus": {"mk2", "mk4", "mk6", "mk8"},
        "Masque Zora rendu": {"mk13"},
    }
    TITRE = {  # fragment attendu (sans accents, minuscules) dans le titre de la fiche visée
        "ob9": "grappin", "ob10": "super grappin", "ob8": "boomerang", "ob13": "sac de bombes", "eq6": "epona",
        "eq1": "flacon", "eq2": "flacon", "eq3": "flacon", "eq4": "flacon", "eq47": "flacon", "eq48": "epouvantail",
        "ob19": "haricot", "ob6": "lance-pierre", "eq40": "monocle", "eq38": "plomb", "eq12": "bolero", "eq10": "tempetes",
        "eq9": "temps", "eq14": "requiem", "ob11": "masse", "ob7": "arc", "ob12": "bracelet goron", "eq42": "gantelets d'argent",
        "eq39": "bottes des airs", "ob18": "ocarina du temps", "eq36": "tunique goron", "eq37": "tunique zora", "eq35": "ecaille d'or",
        "ob15": "baton", "pg33": "emeraude", "pg34": "rubis goron", "pg35": "saphir", "mk2": "vendre", "mk4": "vendre", "mk6": "vendre",
        "mk8": "vendre", "mk12": "goron", "mk13": "zora",
    }

    @classmethod
    def setUpClass(cls):
        data = re.search(r"^const DATA = (\{.*?^\});", SCRIPT, re.S | re.M)
        regles = re.search(r"^const REQ_REGLES = (\{.*?^\});", SCRIPT, re.S | re.M)
        libres = re.search(r"^const REQ_LIBRES = (\[.*?\]);", SCRIPT, re.S | re.M)
        parse = re.search(r"^function reqParse\(txt\) \{.*?^\}", SCRIPT, re.S | re.M)
        assert data and regles and libres and parse, "DATA, REQ_REGLES, REQ_LIBRES ou reqParse introuvable"
        cls.regles = json.loads(regles.group(1))
        cls.libres = json.loads(libres.group(1))
        prog = (f"const DATA = {data.group(1)};\nconst REQ_CACHE = {{}};\n{parse.group(0)}\n"
                "const out = {items: {}, jetons: []};\n"
                "for (const l of Object.values(DATA)) for (const i of l) { out.items[i.id] = i.title; "
                "if (i.req) reqParse(i.req).forEach(alts => alts.forEach(j => out.jetons.push(j))); }\n"
                "console.log(JSON.stringify(out));")
        r = subprocess.run(["node", "-"], input=prog, capture_output=True, text=True)  # par stdin : DATA est trop long pour la ligne de commande
        assert r.returncode == 0, r.stderr
        sortie = json.loads(r.stdout)
        cls.titres, cls.jetons = sortie["items"], set(sortie["jetons"])

    @staticmethod
    def norm(t):
        import unicodedata
        return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))

    def ids_de(self, regle):
        return set(regle.get("un", []) + regle.get("tous", []))

    def test_chaque_jeton_est_connu(self):
        connus = set(self.regles) | set(self.libres)
        self.assertEqual(sorted(self.jetons - connus), [], "prérequis sans règle : ajouter à REQ_REGLES ou REQ_LIBRES")

    def test_les_regles_suivent_la_table_validee(self):
        regles = {j: self.ids_de(r) for j, r in self.regles.items() if "skulltulas" not in r}
        self.assertEqual(regles, self.ATTENDU)
        self.assertEqual(self.regles["50 Skulltulas d'Or"], {"skulltulas": 50})

    def test_les_fiches_visees_existent_et_portent_le_bon_nom(self):
        for jeton, ids in self.ATTENDU.items():
            for i in ids:
                self.assertIn(i, self.titres, f"{jeton} : fiche {i} introuvable")
                self.assertIn(self.TITRE[i], self.norm(self.titres[i]), f"{jeton} : {i} = {self.titres[i]!r}")

    def test_non_bloquants_decides(self):
        self.assertEqual(set(self.libres), {"petite clé", "100 Rubis", "Flamme Bleue", "Rien", "Carte Gerudo"})


class FichesAVerifierLot1(unittest.TestCase):
    """Lot 1 des « À vérifier » (03/12/2026) : sources en désaccord notées des deux côtés, fiche confirmée débarrassée de sa mention."""

    @staticmethod
    def ligne(i):
        m = re.search(r'^\s*\{ id: "%s",.*$' % i, SCRIPT, re.M)
        assert m, i
        return m.group(0)

    def test_eq18_confirmee_sans_ameliorée(self):
        l = self.ligne("eq18")
        self.assertNotIn("verify:", l)
        self.assertNotIn("améliorée", l, "les guides ne disent pas « améliorée »")

    def test_mk13_sans_prerequis_inventé(self):
        l = self.ligne("mk13")
        self.assertNotIn("req:", l, "l'ordre d'emprunt n'est fixé par aucun guide")
        self.assertIn("verify:", l)

    def test_mentions_citent_les_sources(self):
        attendu = {"mk6": ["FinalBoss", "VGC", "KeenGamer", "Zeldacentral"], "mk13": ["FinalBoss", "KeenGamer"],
                   "eq44": ["VGC", "Zeldacentral"], "ob5": ["RPG Site", "Puissance Zelda"]}
        for i, sources in attendu.items():
            l = self.ligne(i)
            v = re.search(r'verify: "([^"]*)"', l)
            self.assertTrue(v, f"{i} : mention absente")
            for s in sources:
                self.assertIn(s, v.group(1), f"{i} : source {s} non citée")


class FichesAVerifierQuartsDeCoeur(unittest.TestCase):
    """Lot « quarts de cœur » des « À vérifier » (03/12/2026) : chaque mention cite qui dit quoi ; le texte des fiches ne change pas."""
    SOURCES = {
        "hc4": ["VGC", "RPG Site", "KeenGamer", "FinalBoss", "rochers"],
        "hc11": ["KeenGamer", "FinalBoss", "Zeldacentral", "20 Rubis"],
        "hc12": ["KeenGamer", "RPG Site", "FinalBoss", "fleurs"],
        "hc27": ["VGC", "FinalBoss", "KeenGamer", "RPG Site", "55 cm"],
        "hc30": ["KeenGamer", "VGC", "FinalBoss", "RPG Site", "caisse"],
        "hc33": ["VGC", "FinalBoss", "RPG Site", "KeenGamer", "750"],
    }

    def test_mentions_citent_les_sources(self):
        for i, attendus in self.SOURCES.items():
            m = re.search(r'^\s*\{ id: "%s",.*?verify: "([^"]*)"' % i, SCRIPT, re.M)
            self.assertTrue(m, f"{i} : mention absente")
            for a in attendus:
                self.assertIn(a, m.group(1), f"{i} : « {a} » absent de la mention")


class FichesAVerifierEpreuves(unittest.TestCase):
    """Lot « Salle des Ennemis Déchus » (03/12/2026) : la mention cite la source de la récompense et dit ce qui reste ouvert."""

    def test_mentions_citent_keengamer(self):
        for i in ("fo1", "fo2", "fo3"):
            m = re.search(r'^\s*\{ id: "%s",.*?verify: "([^"]*)"' % i, SCRIPT, re.M)
            self.assertTrue(m, f"{i} : mention absente")
            self.assertIn("KeenGamer", m.group(1), f"{i} : source non citée")
            self.assertIn("non officiels", m.group(1), f"{i} : la mention sur les noms doit rester")


class FichesAVerifierEquipement(unittest.TestCase):
    """Lot « équipement, chants et sacs » (03/12/2026) : confirmées par trois guides = mention retirée ; contredites = texte corrigé ;
    partielles = mention qui dit ce que les guides confirment et ce qu'ils ne couvrent pas."""

    @staticmethod
    def ligne(i):
        m = re.search(r'^\s*\{ id: "%s",.*$' % i, SCRIPT, re.M)
        assert m, i
        return m.group(0)

    def test_confirmees_sans_mention(self):
        for i in ("eq32", "eq35", "eq49", "eq50", "eq51", "eq52"):
            self.assertNotIn("verify:", self.ligne(i), f"{i} : confirmée par les guides, la mention doit partir")

    def test_marchands_des_bois_perdus_localises(self):
        self.assertNotIn("ne précise ni l'emplacement", self.ligne("eq49") + self.ligne("eq50"))
        self.assertIn("Clairière des Bois Sacrés", self.ligne("eq50"))

    def test_requiem_appris_a_la_sortie_du_temple(self):
        l = self.ligne("eq14").split("verify:")[0]
        self.assertNotIn("dès la première arrivée", l)
        self.assertIn("sortie", l)

    def test_tunique_goron_sans_tunnels(self):
        l = self.ligne("eq36").split("verify:")[0]
        self.assertNotIn("tunnels", l, "les tunnels concernent le Goron de l'extension de bombes, en enfant")
        self.assertIn("600 Rubis", l)

    def test_mentions_partielles_citent_les_sources(self):
        attendu = {"eq12": ["KeenGamer", "FinalBoss", "VGC"], "eq14": ["Zeldacentral", "VGC", "KeenGamer", "FinalBoss"],
                   "eq28": ["FinalBoss", "KeenGamer", "VGC"], "eq33": ["FinalBoss", "KeenGamer", "VGC"],
                   "eq36": ["Zeldacentral", "FinalBoss", "KeenGamer"], "eq41": ["FinalBoss"], "eq42": ["FinalBoss", "Nabooru"],
                   "eq48": ["KeenGamer", "FinalBoss", "VGC"]}
        for i, sources in attendu.items():
            v = re.search(r'verify: "([^"]*)"', self.ligne(i))
            self.assertTrue(v, f"{i} : mention absente")
            for a in sources:
                self.assertIn(a, v.group(1), f"{i} : « {a} » absent de la mention")


class FichesAVerifierCollecte(unittest.TestCase):
    """Lot « collecte » des « À vérifier » (03/12/2026) : Âmes, coffres à graines et vaches. Rien n'est confirmé par deux guides indépendants,
    donc aucune mention ne part : elles disent ce que les guides lus confirment, contredisent ou ne couvrent pas."""

    @staticmethod
    def verifier(i):
        m = re.search(r'^\s*\{ id: "%s",.*?verify: "([^"]*)"' % i, SCRIPT, re.M)
        assert m, f"{i} : mention absente"
        return m.group(1)

    def test_ames_citent_les_deux_guides(self):
        for i in ["cl%d" % n for n in range(11, 21)]:
            v = self.verifier(i)
            for a in ("KeenGamer", "FinalBoss", "500 points", "20", "30"):
                self.assertIn(a, v, f"{i} : « {a} » absent")

    def test_coffres_a_graines_signalent_l_absence_de_source(self):
        for i in ["cl%d" % n for n in range(93, 106)]:
            v = self.verifier(i)
            self.assertIn("Business Scrub", v)
            self.assertIn("ne mentionne de coffre ou de marchand de graines", v, f"{i} : l'absence de source doit être écrite")

    def test_vaches_citent_leur_source(self):
        attendu = {"cl29": "FinalBoss", "cl88": "FinalBoss", "cl89": "FinalBoss", "cl92": "RPG Site"}
        for i, a in attendu.items():
            self.assertIn(a, self.verifier(i), f"{i} : source non citée")


class AttenteArtefact(unittest.TestCase):
    """Course de timing du 01/12/2026 : l'artefact github-pages était créé moins d'une seconde avant que deploy-pages le cherche,
    et l'API ne le listait pas encore. Le script attend qu'il apparaisse, sans jamais faire échouer le déploiement."""
    RACINE = Path(__file__).resolve().parent.parent
    SCRIPT = RACINE / "scripts" / "attendre_artefact.sh"

    def lancer(self, reponses, tentatives=3):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            (d / "compteur").write_text("0")
            # « gh » factice : chaque appel renvoie la réponse suivante (« E » = l'API échoue), puis 0.
            (d / "gh").write_text('#!/usr/bin/env bash\nn=$(cat "%s/compteur"); echo $((n+1)) > "%s/compteur"\nr=(%s)\nv="${r[$n]:-0}"\n[ "$v" = E ] && exit 1\necho "$v"\n'
                                  % (d, d, " ".join(reponses)))
            (d / "gh").chmod(0o755)
            env = {**os.environ, "PATH": f"{d}:{os.environ['PATH']}", "DEPOT": "a/b", "RUN_ID": "1", "TENTATIVES": str(tentatives), "PAUSE": "0"}
            r = subprocess.run(["bash", str(self.SCRIPT)], env=env, capture_output=True, text=True)
            return r, int((d / "compteur").read_text())

    def test_artefact_deja_liste(self):
        r, appels = self.lancer(["1"])
        self.assertEqual((r.returncode, appels), (0, 1), r.stderr)

    def test_artefact_liste_apres_quelques_essais(self):
        r, appels = self.lancer(["0", "0", "1"])
        self.assertEqual((r.returncode, appels), (0, 3), r.stderr)
        self.assertIn("listé", r.stdout)

    def test_erreurs_de_l_api_comptent_comme_absent(self):
        r, appels = self.lancer(["E", "E", "1"])
        self.assertEqual((r.returncode, appels), (0, 3), r.stderr)

    def test_jamais_vu_n_echoue_pas_et_avertit(self):
        r, appels = self.lancer(["0", "0", "0"])
        self.assertEqual((r.returncode, appels), (0, 3), "le déploiement doit pouvoir essayer quand même")
        self.assertIn("::warning::", r.stdout)

    def test_le_workflow_attend_avant_de_deployer(self):
        yml = (self.RACINE / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertIn("actions: read", yml, "lire la liste des artefacts du run demande cette permission")
        self.assertIn("scripts/attendre_artefact.sh", yml)
        self.assertLess(yml.index("attendre_artefact.sh"), yml.index("actions/deploy-pages"), "l'attente doit précéder le déploiement")


if __name__ == "__main__":
    unittest.main()
