# Guide_ZOOTR — règles du projet

## Règles communes (le même bloc dans tous les dépôts d'Antoni, existants et futurs : le modifier ici, c'est le modifier partout)

Décidées par Antoni le 16/11/2026, mises à jour le 25/11/2026. Les règles propres à ce dépôt suivent ce bloc ; en cas de conflit, ce bloc l'emporte.

- **Avec Antoni** : français, tutoiement, réponses courtes, franches, sans flatterie. Il est seul utilisateur (Galaxy S26 Ultra, PC Windows).
- **Proposer d'abord** : présenter un plan détaillé (étapes, fichiers touchés, approche) et ses propres suggestions d'amélioration, attendre un « ok » explicite avant de toucher quoi que ce soit, ne jamais régénérer un fichier de son propre chef. « Pose des questions » veut dire `AskUserQuestion`, avec des choix concrets et un recommandé. Pour une nouvelle fonctionnalité ou une modification de fonctionnalité ou de design : proposer sans coder, poser des questions si besoin et proposer des visuels (maquette HTML simple sans canvas, ou schéma ASCII).
- **Fusion** : PR en brouillon, fusion par squash **seulement sur le « go » d'Antoni**, CI verte. Jamais de fusion de sa propre initiative, même verte.
- **Une PR, un sujet** : une PR ne traite qu'un sujet ; une correction annexe repérée en route est signalée, pas glissée dedans.
- **Branche** : celle que la session impose. Aucun nom de branche n'est écrit dans ce dépôt : l'environnement le change à chaque session.
- **Identité de commit** : `AntoniMan31 <268696974+antoniman31@users.noreply.github.com>`. Jamais l'adresse personnelle d'Antoni : GitHub refuse le push qui l'expose.
- **Noms de modèle** : autorisés (ligne de co-auteur des commits comprise).
- **Secrets** : jamais de clé, de jeton ni de mot de passe dans le dépôt ou la conversation ; ils se saisissent dans l'application ou dans les secrets GitHub/Cloudflare. Jamais d'export de données personnelles ni de `.env` commité.
- **Rien de payant, rien qui piste** : aucun service payant sans l'accord d'Antoni ; ni traqueur, ni statistiques d'usage, ni script ou police chargés depuis un serveur tiers à l'exécution (les appels aux API dont l'appli a besoin restent permis).
- **Tests** : le lint et les tests du dépôt passent avant chaque commit. Un test ne compte qu'après l'avoir **vu échouer** sur le code d'avant. Jamais affaiblir un contrôle pour obtenir du vert (test sauté, seuil baissé, exception sans raison écrite).
- **CI, trois niveaux** : *rapide* (lint, tests unitaires, données) à chaque PR ; *lourd* (navigateur, e2e, Windows, compilation Android) seulement si la PR touche autre chose que des `.md`, sinon le job est marqué « sauté », jamais retiré ; *appareil réel* : une PR qui touche l'interface finit par une courte liste « à vérifier sur le S26 ou le PC ». Sur `main`, tout tourne toujours. Une seule CI par PR. Un test qui échoue au hasard a droit à une relance, puis on en cherche la cause.
- **Interface** : de vrais boutons (jamais un `div` cliquable) ; dans une appli utilisée au doigt, **zones tactiles d'au moins 48 px** (48 dp sous Android) ; contraste et focus vérifiés par l'outil du dépôt. Chaque site ou appli affiche, dans Réglages › À propos, « Fait par AntoniMan31/Claude Code » suivi de la version déployée (commit court et date du build, heure de Paris), même texte dans toutes les langues ; le test du dépôt vérifie le texte et une version non vide.
- **Design** : chaque projet garde son identité visuelle mais partage le même socle : couleurs, tailles et espacements par jetons, jamais en dur ; au moins deux thèmes, clair et sombre, qui suivent le réglage du système et se changent dans l'appli ; contraste du texte d'au moins 4,5:1 (AA), mesuré par l'outil du dépôt ; focus toujours visible ; animations coupées quand le système demande de les réduire ; icônes Material Symbols de Google (variante arrondie), embarquées dans l'appli, sans police ni requête réseau (sous Android, les Material Icons de Compose), jamais d'emoji comme icône, le texte (flèches typographiques, journaux, messages Discord) n'étant pas concerné ; un message d'erreur dit ce qui s'est passé et comment corriger, en une phrase. Une appli hors navigateur (Android, bureau) l'applique avec les moyens de sa plateforme.
- **Robustesse** : une écriture qui peut échouer (stockage, réseau) se voit à l'écran ; toute donnée venue d'un fichier, du stockage ou du réseau est une entrée non fiable. Exporter les données avant toute opération destructive.
- **Heure de Paris** : toute date ou heure affichée, écrite ou calculée l'est en heure de Paris (`Europe/Paris`) ; les changements d'heure sont testés.
- **Versions et API** : vérifier dans la doc officielle les versions à jour avant d'utiliser une librairie ou une API ; jamais de code déprécié sans le signaler.
- **Dépendances** : toute nouvelle librairie ou nouveau service se demande d'abord ; la bibliothèque standard et ce qui est déjà installé passent en premier.
- **Contradiction** : si une demande contredit une règle de ce fichier, le signaler avant d'appliquer.
- **Règles à jour** : avant chaque nouvelle tâche, `git fetch origin`, puis relire le bloc « Règles communes » de `CLAUDE.md` sur la branche par défaut (`git show origin/<branche par défaut>:CLAUDE.md`) ; s'il a changé, appliquer la nouvelle version et le dire en une phrase.
- **Écrit** : commentaires en français qui disent **pourquoi** ; aucun chiffre écrit sans l'avoir mesuré ; ne jamais écrire « ça marche » pour ce qui n'a pas tourné sur l'appareil réel.
- **Suivi, trois fichiers à la racine** : `README.md` dit l'**état actuel** ; `JOURNAL.md` garde l'**histoire** (chaque lot s'y ajoute en fin de fichier, sous `### Titre — jj/mm/aaaa`) ; `RESTE-A-FAIRE.md` dit **ce qui reste**, mis à jour à chaque lot. Un fichier de suivi retiré part en entier dans `JOURNAL.md`, sous « Ancien X.md ».

## Règles propres à ce dépôt

Checklist 100 % de Zelda: Ocarina of Time (remake Switch 2) : un seul fichier `index.html` (HTML, CSS et JS, sans dépendance ni
serveur tiers), plus de quoi l'installer : `manifest.webmanifest`, `sw.js` (service worker, réseau d'abord, cache hors ligne) et `icones/`. Il est publié par GitHub Pages (Settings › Pages › Source « GitHub Actions ») ; `versions/` garde les anciennes pages, pour mémoire.

## Commandes

- `python3 -m unittest -v tests.test_donnees` : niveau rapide (syntaxe JS, 421 fiches, signature, version non vide, migration) ; avant tout commit. Demande `node`.
- `python3 -m unittest -v tests.test_navigateur` : niveau lourd (Chrome via Playwright : contraste AA, focus visible, zones tactiles à 412 px, clair et sombre). Dépendance de développement : `pip install playwright==1.65.2` puis `playwright install chromium`. `CHROME_PATH` vise un Chrome déjà installé.
- `INDEX=/chemin/copie.html` vise une autre copie de la page, pour vérifier qu'un test échoue sur une copie sabotée.
- Pas de lint séparé : `node --check` du script est dans `test_donnees`.
- `python3 scripts/injecter_version.py --sortie site` : fabrique le dossier publié (page avec commit court et date du build, plus `versions/`) ; le workflow `pages.yml` le fait au déploiement, après une CI verte sur `main`.
- `CHROME_PATH=… python3 scripts/faire_icones.py` : refabrique les trois PNG de `icones/` (« GZ » en Hylia Serif, lue dans le `@font-face` de `index.html`) ; à relancer seulement si le dessin change.
- Contrôle à la main : ouvrir `index.html` dans un navigateur, à 360 et 412 px, en clair et en sombre.

## Pièges

- Les ids des fiches (`sk12`, `hc3`, `cl84`…) sont les clés de la progression et des notes, enregistrées dans le navigateur de
  l'appareil : ne jamais les changer ni les réutiliser pour un autre élément sans migration (voir `migrateSkIds` et le marqueur
  `oot_sw2_sklist`).
- Dans le dépôt, `BUILD_INFO` et `BUILD_DATE` sont des marqueurs (`__COMMIT__`, `__DATE__`) remplacés au déploiement : ne jamais y écrire une version à la main. En local, la page affiche « dev ».
- Les données sont dans l'objet `DATA` (un tableau par onglet, listés dans `TABS`). Un onglet est « à sections » si ses éléments ont
  un champ `sec`, dans l'ordre de `SECTION_ORDER`.
- Clés `localStorage` : `oot_sw2_save`, `oot_sw2_notes`, `oot_sw2_celebrated`, `oot_sw2_wake`, `oot_100_theme`,
  `oot_sw2_lastexport`, `oot_sw2_sklist`, `oot_sw2_scarecrow` (mélodie de l'Épouvantail, touches internes `ADRLU`) `oot_100_splash` et `oot_100_fees` (« 0 » = coupé, absent = actif), `oot_100_texte` (`normal`, `grand`, `tres-grand`), `oot_100_rappel` (« 0 » = coupé), `oot_100_rappel_pas` (25, 50 ou 100), `oot_100_dernier_export` (date ISO de l'export JSON ; « Plus tard » sur le rappel n'est pas un export) la copie de secours `oot_sw2_save_avant50`, le marqueur `oot_sw2_liens` (version de `LIENS` déjà alignée, `LIENS_VERSION` : à augmenter quand un groupe est ajouté, l'alignement se refait alors une fois) et la copie `oot_sw2_save_avant_liens`. En `sessionStorage` : `oot_splash_vu` (l'écran de démarrage n'apparaît qu'une fois par onglet ou lancement ; les tests du navigateur le marquent déjà vu).
- Fiches liées : la table `LIENS` (groupes d'ids qui décrivent le même événement du jeu) les coche et décoche ensemble. Un id ne figure que dans un groupe, et `test_liens_sont_coherents` le vérifie. Ne jamais lier par le titre ni deviner une paire : chaque lien doit se lire dans les deux fiches. Grands Poes et Âmes sont les mêmes 10 fantômes (deux sources, deux numérotations) et ne sont pas liés, faute d'appariement sûr.
- La numérotation des Skulltulas suit Puissance Zelda. Les autres guides numérotent autrement : ne pas mélanger les sources sans
  marquer la fiche « À vérifier » (champ `verify`).
- Aucun texte copié d'un guide : toujours reformuler. Pas d'emoji, pas de spoiler.
- Le contraste de la bande de navigation est mesuré en la faisant défiler par pas (`test_contraste_aa_bande_navigation`) ; la bande est en bas de la page, d'où la photo de la page entière.
- `sw.js` contient le marqueur `"oot-__COMMIT__"` (nom du cache), remplacé au déploiement par `injecter_version.py` : ne jamais y écrire un commit à la main. Tout fichier ajouté au précache (`FICHIERS`) doit exister, sinon l'installation du service worker échoue en bloc ; `test_sw_precache_des_fichiers_existants` le vérifie. La progression est dans `localStorage`, jamais dans le cache.
- Tableau de bord : quatre groupes réductibles (`toggleGroup`, `deplierGroupes`), réduits à chaque ouverture, rien de mémorisé. La règle `.stat-cards[hidden]` doit rester : sans elle `display: grid` l'emporte sur `hidden`. Les tests ouvrent la page avec `page(scheme)`, qui déplie les groupes (`groupes=True`) pour que contraste, focus et zones tactiles mesurent toujours les cartes ; l'état réel se teste avec `groupes=False`. Un clic sur une carte ou sur une pastille de la bande passe par `chooseTab` : onglet, puis défilement jusqu'à la barre de filtres `#filtersBar` (`scrollToContent`, dans les deux sens).
- Maison des Skulltulas : repliée à chaque ouverture, rien de mémorisé (`toggleSkullHouse`, `skullOpen`) ; la liste `.sh-list` garde `[hidden]` prioritaire. `page(scheme)` l'ouvre d'office (`maison=True`) ; `maison=False` donne l'état réel. Les paliers viennent de `SKULL_PALIERS` ; le trait est doré jusqu'au dernier palier atteint (`data-haut`, `data-bas`).
- Icônes : chaque `<use href="#ic-…">` doit avoir son `<symbol>` ; sinon l'icône s'affiche vide sans erreur (`test_chaque_icone_utilisee_existe`). Retirer un symbole « inutilisé » demande de vérifier aussi les icônes construites en JavaScript.
- Filtres : une ligne (recherche + bouton « Filtres » avec pastille du nombre de filtres actifs) et un panneau `#filtersPanel` replié à chaque ouverture, rien de mémorisé ; il contient les trois cases, l'ère, « Que faire maintenant ? » et « Lieu ». La recherche ne compte pas dans la pastille. Les règles `.filters-count[hidden]` et `.filters-panel[hidden]` doivent rester (`display` l'emporterait sur `hidden`). `page(scheme)` ouvre le panneau (`filtres=True`) comme il déplie les groupes ; `filtres=False` donne l'état réel. Le texte d'aide de la recherche (« Dans Skulltulas… ») est court parce que le champ est étroit.
- Réglages : cinq cartes repliables (`SECTIONS_REGLAGES`, `fixerSection`, `ouvrirSection`), composants communs `.reg__*` (rangée de 56 px, interrupteur `role="switch"`, `.segment`, `.reg__aide`). Les textes sont préfixés `.reg` : sans cela `.modal-card p` écrase leur taille, leur couleur et leur marge. Les sections repliées sont `hidden` : les tests de contraste, de zones tactiles et de focus les montrent d'abord avec `tout_deplier`.
- Rien n'a été testé sur appareil réel (S26, PC) : ne pas écrire « ça marche ».
