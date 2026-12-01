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
        # 418 : nombre mesuré sur la v5.1 ; un changement voulu se met à jour ici, dans la même PR.
        self.assertEqual(len(ids), 418)
        self.assertEqual(len(set(ids)), len(ids), "ids en double")

    def test_chaque_fiche_a_un_texte(self):
        for m in re.finditer(r'^\s*\{ id: "([a-z]+\d+)".*$', HTML, re.M):
            self.assertRegex(m.group(0), r'desc: "[^"]{3,}', m.group(1))

    def test_pas_de_vous_imperatif(self):
        # Style décidé en v4.9 : infinitif, jamais « vous » dans les descriptions.
        for m in re.finditer(r'^\s*\{ id: "([a-z]+\d+)".*?desc: "((?:[^"\\]|\\.)*)"', HTML, re.M):
            self.assertNotRegex(m.group(2), r"(?i)\b(vous|votre|vos)\b", m.group(1))


class Signature(unittest.TestCase):
    def test_texte_exact(self):
        # Même texte dans toutes les langues (règle commune « Interface »).
        self.assertIn("Fait par <b>AntoniMan31/Claude Code</b>", HTML)

    def test_version_non_vide(self):
        m = re.search(r'const BUILD_INFO = "([^"]*)"', HTML)
        self.assertIsNotNone(m)
        self.assertTrue(m.group(1).strip(), "BUILD_INFO vide")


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


if __name__ == "__main__":
    unittest.main()
