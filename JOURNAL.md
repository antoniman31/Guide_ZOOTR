# Journal

L'histoire du dépôt : chaque lot s'ajoute en fin de fichier, sous `### Titre — jj/mm/aaaa`.

### Règles et fichiers de suivi — 26/11/2026

`CLAUDE.md`, `README.md`, `JOURNAL.md` et `RESTE-A-FAIRE.md` créés par la propagation de `regles-communes`.

### Ajout du compagnon et préparation de Pages — 01/12/2026

`index.html` (v5.1.0) et `versions/` (v3.0 à v5.1) ajoutés, avec `.nojekyll`. Pages à régler à la main (voir `RESTE-A-FAIRE.md`).

### Règles propres au dépôt — 01/12/2026

Section « Règles propres à ce dépôt » de `CLAUDE.md` complétée : rôle du projet, ids et clés de stockage à ne pas casser, sources.

### Tests et CI — 01/12/2026

`tests/test_donnees.py` (9 tests, niveau rapide) et `tests/test_navigateur.py` (5 tests, niveau lourd), plus `.github/workflows/ci.yml`. Chaque test a été vu échouer sur une copie sabotée. Sur la v5.1, les 14 passent en local : le contraste, le focus et les zones tactiles n'ont donc rien révélé à corriger.

### Version déployée et workflow Pages — 01/12/2026

`BUILD_INFO` et `BUILD_DATE` deviennent des marqueurs remplacés par `scripts/injecter_version.py` (commit court, date du build en heure de Paris, « dev » en local). `pages.yml` déploie `index.html` et `versions/` après une CI verte sur `main`. Tests ajoutés pour l'injection, les changements d'heure et l'affichage ; chacun vu échouer sur une copie sabotée.

### Reste à faire complété — 01/12/2026

`RESTE-A-FAIRE.md` réécrit par thèmes : mise en ligne, tests sur appareil, données à trancher, conformité, idées en attente, dépôt.

### Réparation de la CI — 01/12/2026

`ci.yml` était refusé par GitHub sans lancer un seul job : la valeur `name: lourd (navigateur : …)` contenait « : », que YAML lit comme une clé. Valeur mise entre guillemets. Les `.pyc` commités par erreur sont retirés et un `.gitignore` les exclut.
