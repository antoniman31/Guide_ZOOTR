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

### Fusion de la pile et mise en ligne — 01/12/2026

#7 (réparation de la CI) fusionnée dans #5, #5 repointée vers `main` puis fusionnée par squash (`2c49818`) ; #2, #3 et #4, reprises dans #5, sont fermées. Premier déploiement par `pages.yml` réussi : la page servie porte `BUILD_INFO = "2c49818"` et `BUILD_DATE = "2026-12-01"`. Section « Mise en ligne » retirée de `RESTE-A-FAIRE.md`. Pas encore ouvert sur appareil réel.

Ancienne section « Mise en ligne » de `RESTE-A-FAIRE.md` :

1. Relire puis fusionner les PR empilées (#2, #3, #4, #5, plus #7) sur le « go » d'Antoni, CI verte avant chaque fusion.
2. Régler Settings › Pages › Source « GitHub Actions ».
3. Vérifier la première exécution de `pages.yml`.
4. Ouvrir le site : la version affichée doit être le commit court et la date du build.

### Corrections de l'audit — 01/12/2026

Audit du site en ligne (Chrome à 360, 412 et 1366 px, clair et sombre, plus lecture du code) : aucune erreur JS, aucune requête tierce, pas de débordement. Corrigé :
- chrono des étapes d'échange calé sur l'heure de fin, plus sur le nombre de tics (Chrome Android ralentit les onglets en arrière-plan) ; la fin s'affiche dans le chrono, plus dans le bandeau d'erreur ;
- fenêtres Réglages, Code et 100 % : le focus y entre, Tab y reste, Échap ferme celle du dessus et rend le focus au bouton d'origine ;
- Réinitialiser confirme avant de télécharger la copie JSON et ne l'annonce que si elle a lieu ;
- une note en cours est enregistrée quand la page passe en arrière-plan ;
- recherche : étiquette pour lecteur d'écran, aide « Rechercher dans <onglet>… » (elle ne fouille que l'onglet ouvert) ; message de migration Skulltulas retiré.
Cinq tests navigateur ajoutés, chacun vu échouer sur le code d'avant. Une seule PR pour ces sujets, à la demande d'Antoni (exception à « une PR, un sujet »).

### Partitions de l'Ocarina — 01/12/2026

Portée refaite : chaque note est la pastille de sa touche Switch 2 (rond pour Y, X, A ; pilule pour les gâchettes L, R), placée à sa hauteur ; noms des notes en petit dessous. Flèches N64 et ligne « Switch 2 : … » retirées. Séquences et ids inchangés ; les 12 séquences concordent avec la page des chants de Zeldacentral (seule source lue pour les touches). Chant de l'Épouvantail : compositeur de 8 notes, gardé dans `oot_sw2_scarecrow`, inclus dans l'export JSON et le code (ignoré s'il est invalide). Trois tests navigateur ajoutés, vus échouer sur la page d'avant.

### Fiches en liste compacte — 01/12/2026

Option A de la maquette : chaque fiche devient une ligne (60 px mesurés sans prérequis, 80 px avec, contre 160 à 186 px avant, simulation Pixel 7). Case à gauche (vraie case à cocher, verte et cochée quand c'est fait), titre sans le préfixe répété (« #01 — … » ; titre complet gardé pour les lecteurs d'écran et la recherche), ère, lieu, petits indicateurs (Nuit, Chrono, À vérifier, Note), prérequis visibles. La flèche déplie description, avertissement, chrono et note. Les partitions restent visibles sous la ligne des chants. Badge « Obtenu » retiré. Trois tests navigateur ajoutés, vus échouer sur la page d'avant.

Idées retirées de `RESTE-A-FAIRE.md` à la demande d'Antoni : carte interactive (aucune carte libre du remake connue, droits incertains, 418 coordonnées sans source) et petites clés par donjon.

### Skulltulas #18, #99 et #100 tranchées — 01/12/2026

Relecture de la page des Skulltulas de Puissance Zelda : la #18 est bien au Château de Ganon (futur, jour et nuit, Grappin) mais son texte est recopié de la #17, erreur du guide ; la #99 et la #100 sont marquées « (passé) » alors que la #100 demande Bottes des Airs, Super Grappin et chant de l'Épouvantail. Choix d'Antoni : #18 lieu et Grappin du guide avec texte reformulé, #99 Enfant, #100 Adulte (déduction d'après les objets, pas du guide). Les trois fiches de `index.html` étaient déjà ainsi depuis la v5.0 : aucune donnée changée, seul le suivi l'est. « À vérifier » reste sur les trois jusqu'à un test en jeu.

### Contraste de la bande de navigation mesuré — 01/12/2026

Nouveau test `test_contraste_aa_bande_navigation` : la bande défile par pas de 80 % de sa largeur visible et chaque texte qui entre à l'écran est mesuré (AA, clair et sombre), avec la photo de la page entière texte masqué. Refuse de passer si la bande ne défile pas ou si moins de 20 textes sont mesurés. Vu échouer sur une copie sabotée (couleur du compteur des pastilles éclaircie : ratio 1,51 sur la première pastille), passe sur la page actuelle. Aucun changement dans `index.html`. Limite : mesuré sur Chrome Linux seulement, pas sur le S26.

### Seuils de pêche alignés sur Puissance Zelda — 01/12/2026

Sa page des fragments de cœur du remake donne plus de 50 cm à l'étang pour l'enfant (`hc27`) et plus de 60 cm pour l'Écaille d'Or (`eq35`, adulte). Les fiches parlaient de livres (jeu d'origine, un guide tiers) : desc passée en centimètres, les livres et le 55 cm d'un guide restent dans « À vérifier », seul le remake sur Puissance Zelda faisant foi pour le texte. Test `Peche` vu échouer sur le code d'avant. Mojo : ni la page Arbre Mojo ni les quêtes annexes de Puissance Zelda ne couvrent les paliers de Bâtons et Noix, aucune fiche ajoutée. `eq10` (âge du Chant des Tempêtes) : pas de source lue, inchangé.

### PWA : installable et hors ligne — 01/12/2026

Ajout de `manifest.webmanifest`, `sw.js` et `icones/` (monogramme « 100 % » aux couleurs du thème sombre, trois PNG fabriqués par `scripts/faire_icones.py`). Choix d'Antoni : réseau d'abord (connecté, la version déployée est toujours servie ; le cache ne sert que hors ligne), icône en monogramme plutôt qu'un symbole du jeu. Le cache est nommé d'après le commit, injecté au déploiement par `injecter_version.py` ; les anciens caches sont supprimés à l'activation ; `versions/` n'est pas gardé. L'état s'affiche dans Réglages › À propos (« Hors ligne : prêt » seulement une fois le service worker actif). Tests : rapide (manifeste, icônes à la bonne taille, précache de fichiers existants, injection) et lourd (page rechargée hors ligne sur un serveur local). Tous vus échouer sur le code d'avant ou une copie sabotée. Non testé sur S26 ni sur PC.

### Nouvelle icône de la PWA — 01/12/2026

Le monogramme « 100 % » n'a pas plu. Six propositions sans symbole de Nintendo (la Triforce est écartée), puis six autour du nom Guide-ZOOTR ; Antoni a demandé la police du site. Icône retenue : « 100 % » au-dessus d'un filet et de « ZOOTR », en or sur le fond vert du thème sombre, composée en Hylia Serif. `scripts/faire_icones.py` lit le `@font-face` déjà embarqué dans `index.html` : aucune police téléchargée ni ajoutée au dépôt. Seuls les trois PNG changent ; les tailles restent contrôlées par `test_manifeste_et_icones`. Variante choisie par moi (la 5 des propositions, celle que je recommandais) : Antoni n'a donné que la police.

### Icône « GZ » — 01/12/2026

L'icône « 100 % / ZOOTR » n'a pas plu non plus. Après deux planches de six propositions (sans symbole de Nintendo), Antoni a demandé « GZ » dans la police Zelda du site : « GZ » (Guide ZOOTR) en Hylia Serif, or sur le fond vert du thème sombre. Seuls les trois PNG et `scripts/faire_icones.py` changent.

### Écran de démarrage — 01/12/2026

Demande d'Antoni. Un écran dans la page (« GZ », « Ocarina of Time », « Compagnon 100 % », fond et or de l'icône, Hylia Serif déjà embarquée) reste 1 s minimum, puis un fondu de 200 ms ; en mouvement réduit le fondu est coupé mais la seconde reste. Il n'apparaît qu'à l'ouverture à froid (`sessionStorage`, clé `oot_splash_vu`). Choisi parmi quatre maquettes ; une contradiction a été relevée entre « Android seulement » (écran natif, durée non réglable) et « 1 s minimum » : Antoni a tranché pour l'écran dans la page. Trois tests du navigateur (durée, contraste AA, mouvement réduit), vus échouer sur le code d'avant et sur des copies sabotées. Non testé sur appareil réel.

### Réglages › Affichage — 01/12/2026

Premier des quatre lots demandés pour les Réglages (Affichage, taille du texte, sauvegarde, infos). Thème en trois boutons (avec `aria-pressed`, synchrones avec le bouton de l'en-tête), interrupteurs pour l'écran de démarrage (`oot_100_splash`) et les lueurs de fées (`oot_100_fees`). Une écriture refusée par le stockage affiche le bandeau d'erreur. Quatre tests navigateur, vus échouer sur le code d'avant et sur trois copies sabotées. Non testé sur appareil réel.

### Réglages › Taille du texte — 01/12/2026

Deuxième lot des Réglages. Mesure avant de coder : en passant la taille de base à 125 %, les 570 éléments de texte relevés dans la page et les Réglages (à 412 px) suivent tous, donc agir sur la taille de base suffit. Trois crans : normal, grand (115 %), très grand (130 %), mémorisés dans `oot_100_texte` ; une valeur inconnue dans le stockage revient à « normal ». Trois tests navigateur (facteurs, pas de débordement à 412 px, valeur inconnue, zones de 48 px en très grand), vus échouer sur le code d'avant et sur trois copies sabotées. Non testé sur appareil réel ; les partitions et les fiches ouvertes ne sont pas couvertes par un test de débordement.

### Réglages › Sauvegarde — 01/12/2026

Troisième lot des Réglages. Rappel d'export : interrupteur (`oot_100_rappel`) et pas de 25, 50 ou 100 cases (`oot_100_rappel_pas`, valeur inconnue = 50). Date du dernier export JSON (`oot_100_dernier_export`), affichée en heure de Paris quel que soit le fuseau de l'appareil ; le bouton « Plus tard » du rappel n'est pas compté comme un export. « Forcer la mise à jour » désinscrit le service worker, vide les caches `oot-*` et recharge ; refusé hors ligne, sinon la copie hors ligne serait perdue ; la progression (`localStorage`) n'est pas touchée. Cinq tests navigateur, dont les changements d'heure de 2026 (29/03 et 25/10) et un fuseau d'appareil à l'opposé de Paris, vus échouer sur le code d'avant et sur cinq copies sabotées. Limite : la désinscription du service worker n'est pas prouvée par un test. Non testé sur appareil réel.

### Réglages › Infos — 01/12/2026

Quatrième et dernier lot des Réglages. « Copier les infos » (version, état hors ligne, thème, taille du texte, nombre de fiches cochées, navigateur ; aucune progression ni note) ; si le presse-papiers est refusé, le texte est montré sélectionné. Liste des guides consultés dans À propos : Puissance Zelda, Zeldacentral, Zelda Dungeon, Zelda Wiki et Nexzy, noms seulement et sans lien, relevés dans les fiches (un test vérifie que chaque nom y est cité). Trois tests navigateur, vus échouer sur le code d'avant et sur quatre copies sabotées. Non testé sur appareil réel ; le rôle attribué à chaque guide vient des mentions dans les fiches.

### Réglages en cinq cartes repliables — 01/12/2026

Les quatre lots successifs avaient empilé des styles différents (cases à cocher, textes de trois tailles, marges différentes). Maquettes A (cartes), B (liste) et C (repliables) proposées ; Antoni a retenu un mixte A + C. Cinq cartes (Affichage ouverte au départ, Sauvegarde, Application, À propos, Zone sensible), une seule ouverte à la fois, un résumé d'état à droite de chaque titre. Composants communs : rangée de 56 px, vrais interrupteurs (case `role="switch"` de 52 × 30 px), choix à trois boutons de 48 px, texte d'aide unique. Les boutons « i » de Fichier JSON et Code sont remplacés par une ligne d'aide. Cause trouvée du désordre de marges : `.modal-card p` (plus spécifique) écrasait les nouveaux textes ; ils sont préfixés `.reg`. Ids et clés `localStorage` inchangés, aucune migration. Cinq tests ajoutés (une seule section ouverte, résumés, interrupteurs et rangées uniformes, contraste AA des cinq sections en clair et en sombre, aucun débordement aux trois tailles de texte) ; les tests existants des Réglages montrent d'abord les sections (`tout_deplier`) ou ouvrent la leur, sans rien affaiblir. Vus échouer sur le code d'avant et sur six copies sabotées (un premier sabotage de contraste ne mordait pas à cause de la spécificité ci-dessus : corrigé). Non testé sur appareil réel.

### Réglages : textes plus courts — 01/12/2026

Antoni trouvait les Réglages trop bavards. Choix retenus après questions : sources en une ligne de noms, une seule ligne d'avertissement dans Sauvegarde. Retirés : les aides sous Fichier JSON et Code (fusionnées en un avertissement : importer remplace la progression, elle est liée à l'adresse de la page), la ligne « Dernier export » (doublon avec le résumé du titre de la carte), la phrase sous « Réinitialiser » (la confirmation du bouton dit déjà l'essentiel), les messages hors ligne raccourcis (« prêt. », « indisponible (ouvre la page en https). »). Les sources tenaient sur 3 lignes à 412 px avec ma phrase sur « À vérifier » ; les noms seuls tiennent sur 2 (mesuré) : la phrase est retirée. Un test ajouté, `test_reglages_textes_courts`, et `test_dernier_export_en_heure_de_paris` lit maintenant le résumé ; vus échouer sur le code d'avant et sur deux copies sabotées (aide en trop, sources plus longues). Non testé sur appareil réel.

### Icônes sur les cartes de catégorie — 01/12/2026

Demande d'Antoni : repérer une catégorie d'un coup d'œil. Constat : les 27 cartes avaient déjà une icône, mais une règle la masquait sous 420 px (donc, a priori, sur le S26) et plusieurs étaient réutilisées (épée ×3, cœur ×3, clé ×3, coche ×2…). Choix après galerie : disposition A (icône à gauche, 24 px), affichée partout, une icône unique par catégorie, tirée de Material Symbols arrondis (paquet `@material-symbols/svg-400`, noms vérifiés dans le paquet ; `auto_awesome` et `ghost` n'y existent pas, remplacés par `wand_stars` et `mist`). Masques `theater_comedy`, Biggoron `gavel`, Armes `swords`, Donjons `castle` (plus de Triforce sur la carte). Symboles `ic-c-<id>` ajoutés, sept anciens symboles devenus inutilisés retirés, `TABS.icon` aligné. `index.html` passe de 368 735 à 387 098 octets (mesuré). Un test ajouté (27 icônes uniques, présentes, ≥ 24 px, à gauche du titre, sans débordement à 360 et 412 px) ; vu échouer sur le code d'avant et sur trois copies sabotées (masquage sous 420 px, icône dupliquée, icône à droite). Non testé sur appareil réel. Reste : la Triforce de la page (72 × 62 px, `ic-triforce`) existe toujours.

### Fiches liées qui se cochent ensemble — 01/12/2026

Question d'Antoni : des éléments cochés dans une catégorie en recoupent-ils une autre ? Aucun titre n'est identique d'une catégorie à l'autre ; j'ai comparé les descriptions des fiches et cherché sur le web (Zelda Wiki et finalboss.io pour la Course de Dampé, finalboss.io et nintendoeverything.com pour les Big Poes). Onze groupes, chacun lu dans les fiches : Boss #1 à #3 avec leur Réceptacle et leur Pierre, Boss #4 à #8 avec leur Réceptacle et leur Médaillon, Chant #13 avec la Quête #2 (Épouvantail), Chrono #2 avec le Quart de Cœur #13 (Dampé, moins d'une minute), Chrono #1 avec la Vache #9 (maison de Link). Cocher ou décocher une fiche fait de même pour tout son groupe ; une ligne « Se coche avec : … » l'indique dans le détail. Au premier chargement, une fiche liée à une fiche déjà cochée l'est aussi (choix d'Antoni), après une copie de secours (`oot_sw2_save_avant_liens`) et un marqueur `oot_sw2_liens` ; un message dit combien de cases ont été ajoutées. Non liés : les seuils de Skulltulas (10, 20, 30, 40, 50), le Flacon #4 (5 Big Poes), le Bowling Teigneux et l'Archerie à cheval (suites de gains), Arc et Carquois. Non confirmé donc non lié : Flacon #2 et Chrono #4 (Super Cocottes). Grands Poes et Âmes sont les mêmes 10 fantômes (Zeldacentral FR et Puissance Zelda) mais les lieux sont décrits différemment : pas d'appariement sûr, donc une note sur chaque onglet plutôt qu'un lien. Quatre tests ajoutés, vus échouer sur le code d'avant et sur sept copies sabotées. Un premier test avec rechargement de la page échouait une fois sur deux (cause non trouvée, côté test) : remplacé par un appel direct à `loadState()`, stable 8 fois sur 8. Non testé sur appareil réel. L'import d'un fichier JSON n'aligne pas les groupes : l'alignement ne se fait qu'au premier chargement et au clic.

### Import : alignement des fiches liées — 01/12/2026

Trou laissé par la PR des fiches liées : l'import d'un fichier JSON ou d'un code de sauvegarde remplaçait la progression telle quelle, donc un boss coché sans son réceptacle restait incohérent jusqu'au prochain clic. Après le nettoyage des ids, les deux chemins appellent maintenant `aligner()` (union des groupes, comme au premier chargement) et affichent « N case(s) cochée(s) automatiquement » seulement si N > 0. L'annulation existante (`pushUndo`, appelée avant) restaure l'état d'avant l'import. Un test ajouté (JSON incohérent, JSON cohérent sans message, code incohérent) ; vu échouer sur le code d'avant et sur quatre copies sabotées (un premier sabotage visait le mauvais `aligner()`, refait). Non testé sur appareil réel.

### Filtre « À vérifier seulement » — 01/12/2026

Idée retenue par Antoni : les fiches marquées « À vérifier » sont la liste à confirmer en jeu, un filtre évite de les chercher une à une. Une case « À vérifier seulement » à côté de « Masquer cochés » (même style, 48 px), dans un conteneur `.filters-toggles` qui passe à la ligne si la place manque. Elle filtre l'onglet ouvert comme `hideCompleted`, se combine avec la recherche, l'ère et le lieu, et n'est pas mémorisée entre deux ouvertures (pour ne pas laisser un filtre actif par erreur). Un onglet sans fiche à vérifier affiche « Rien à vérifier dans cet onglet. ». Mesuré dans `DATA` : 125 fiches portent le marqueur, 6 dans les Quarts de Cœur, 26 dans Clés & Cartes, 0 dans Biggoron. Un test ajouté (liste filtrée de l'onglet Cœurs, onglet sans fiche, retour à la liste complète, zone tactile ≥ 48 px, barre sans débordement) ; vu échouer sur le code d'avant et sur quatre copies sabotées (filtre sans effet, filtre inversé, message générique, case trop petite ; la première version du dernier sabotage ne mordait pas car la case voisine étirait la rangée : refait via le CSS). Non testé sur appareil réel.

### Compteur de cœurs et liens directs — 01/12/2026

Tableau de bord : « Cœurs · n / 20 » (3 de départ, un par 4 Quarts de cœur cochés, un par Réceptacle coché) avec le quart en cours et une rangée de cœurs (pleins, puis vides en contour). Fiche dépliée : bouton « Lien » (partage du système s'il existe, sinon copie de l'adresse). Une adresse `…/#id` ouvre l'onglet de la fiche, remet les filtres à zéro, déplie et surligne la fiche ; tout autre contenu après `#` est ignoré. Trois tests navigateur, vus échouer sur la page d'avant. Idée venue de la comparaison avec d'autres checklists du remake (magik-bean/OoT-checklist, clrke/oot-skulltula-map).

### Service worker : délai sur le réseau — 01/12/2026

Mesuré avec un serveur local qui met 25 s à répondre : la page attendait 25,1 s alors que sa copie était en cache (le service worker n'avait pas de limite de temps sur le réseau). Après 3 s sans réponse, il sert maintenant la copie ; la requête continue et remet la copie à jour pour la prochaine ouverture. Sans copie (première visite), il attend le réseau comme avant. « Réseau d'abord » reste le principe. Un test navigateur (serveur à 12 s par requête, page attendue en moins de 8 s), vu échouer avant (12,1 s).

Déploiement du 01/12/2026 après #29 : l'étape `deploy-pages` a échoué (« other side closed », côté GitHub). Relancer l'étape a créé un second artefact `github-pages` dans le même run, d'où un second échec (« Multiple artifacts »). Corrigé en lançant `pages.yml` à la main (`workflow_dispatch`) : à faire ainsi plutôt que relancer le job.

### Maison des Skulltulas — 01/12/2026

En tête de l'onglet Skulltulas : jauge à cinq paliers (10, 20, 30, 40, 50) et une ligne par récompense. Chaque ligne dit « encore n », « À récupérer » (palier atteint, récompense pas cochée) ou « Obtenu » (fiche de la récompense cochée dans son onglet) et ouvre cette fiche. Aucune donnée nouvelle : les récompenses 10 à 50 sont les fiches déjà présentes (Bourse d'Adulte, Écho-Gemme, Bourse de Géant, Missiles Teigneux, Quart de cœur #36) ; paliers concordants chez Puissance Zelda et Zeldacentral, lus en résumé. Le palier 100 (200 rubis par visite, deux guides lus en résumé, sans fiche) est retiré à la demande d'Antoni. `ouvrirFiche` est extraite de l'ouverture par adresse pour servir aux deux. Deux tests navigateur, vus échouer sur la page d'avant.

### Faisable maintenant — 01/12/2026

Les 44 textes de prérequis (37 éléments distincts) sont reliés aux fiches d'objets par la table `REQ_REGLES` (validée par Antoni) : « Grappin » est rempli par le Grappin ou le Super Grappin ; « Épona » par le Chant d'Épona ; « Insecte en flacon » par n'importe quel flacon ; les pierres, les masques vendus et les 50 Skulltulas sont déduits de ce qui est coché. Petite clé, 100 Rubis, Flamme Bleue, « Rien » et Carte Gerudo ne bloquent jamais (`REQ_LIBRES`), de même qu'un prérequis inconnu. Nouvelle case « Faisable maintenant » dans les filtres ; sur chaque fiche bloquée, la ligne du prérequis devient « Il te manque : … » en rouge et se met à jour à chaque case cochée, dans tous les onglets. Tests : 4 en données (chaque prérequis a une règle, la table égale celle écrite à part, les fiches visées portent le bon nom, les non-bloquants), 2 navigateur ; chacun vu échouer avant, les deux contrôles de table vus échouer sur une copie sabotée.

### Décisions sur les données — 01/12/2026

Décidé par Antoni : la Vache #8 (`cl91`, aucune source ne la confirme, la fiche se disait « probablement erronée ») est retirée ; les 4 améliorations Mojo de Zeldacentral sont ajoutées « À vérifier » (`eq49` à `eq52`, source unique lue en résumé) ; le Chant des Tempêtes (`eq10`) reste « Adulte » ; Flacon #2 (`eq2`) et Épreuve chrono #4 (`cl109`) sont liées. Les textes des deux fiches décrivent le même jeu et la même récompense, ce qui satisfait la règle « chaque lien doit se lire dans les deux fiches » (la recommandation de ne pas lier était trop prudente).

Les améliorations #13 et #14 (Masques de Vérité et de Mort devant les Peste Mojo) sont les étapes « Scène de la Forêt » déjà présentes dans la Quête des Masques : elles sont liées à `mk11` et `mk10` pour ne pas compter deux fois un même événement. Total des fiches : 421 (418, moins une, plus quatre), Améliorations 14 (Zeldacentral en compte 14), Vaches 8. Le marqueur `oot_sw2_liens` devient une version (`LIENS_VERSION`, « 2 ») : une sauvegarde déjà alignée se réaligne une fois pour les trois nouveaux groupes. Cinq tests ajoutés ou adaptés, vus échouer avant (le marqueur attendu passe de « 1 » à « 2 »).

Idée écartée à la demande d'Antoni : carte schématique par région. Maquette de 32 régions montrée, non codée ; aucune carte libre du remake connue, droits du fond de carte incertains.

### Groupes réductibles et accès direct à la liste — 01/12/2026

Demande d'Antoni : réduire les catégories par chevrons et arriver directement à la liste quand on touche une catégorie. Les quatre groupes du tableau de bord (Collectibles, Équipement, Progression, Quêtes) ont un titre-bouton de 48 px avec chevron et compteur fait / total, réduits à chaque ouverture (choix d'Antoni : rien de mémorisé). Mesure à 360 px, groupes réduits : tableau de bord 478 px contre 1 602 px, début de la liste à 1 830 px (2 953 px avant, sans compter le décalage dû au compteur de cœurs). Un clic sur une carte de catégorie appelle `chooseTab` : même geste que la bande fixe, onglet puis défilement jusqu'à la barre « Lieu » ; `scrollToContent` défile désormais dans les deux sens (avant, seulement vers le haut, donc jamais depuis le tableau de bord). Trois tests navigateur ajoutés, vus échouer avant ; `page()` déplie les groupes d'office pour que les contrôles de contraste, de focus et de zones tactiles mesurent les mêmes cartes qu'avant.

### Filtres repliables — 01/12/2026

Demande d'Antoni (maquette validée, choix par questions) : la barre de filtres tenait 436 px avant la liste (filtres 220, ère et « Que faire maintenant ? » 108, « Lieu » 108, mesurés à 360 px, onglet Skulltulas). Elle devient une ligne : recherche + bouton « Filtres » avec une pastille du nombre de filtres actifs (cases, ère, lieu ; pas la recherche). Le panneau, replié à chaque ouverture et rien de mémorisé, contient tout le reste. Choix d'Antoni : pastille seule, sans ligne de rappel des filtres actifs (la maquette proposait cette ligne). Mesuré à 360 px : barre de filtres 48 px repliée, 460 px dépliée ; première fiche à 1 424 px au lieu de 1 847 px (groupes réduits). Effets de bord : l'atterrissage d'un clic sur une carte vise maintenant `#filtersBar` (la barre « Lieu » est dans le panneau, donc invisible) ; le texte d'aide de la recherche devient « Dans <onglet>… » (nom court de la bande) parce que le champ est plus étroit. Deux tests navigateur ajoutés et un adapté (ancre de l'atterrissage), vus échouer avant ; `page()` ouvre le panneau d'office pour que les contrôles de contraste, de focus et de zones tactiles mesurent les mêmes éléments qu'avant.

### Maison des Skulltulas compacte — 01/12/2026

Demande d'Antoni : l'ancienne Maison dépliée (jauge puis liste, qui disaient deux fois la même chose) était trop dense, trop haute et son aspect (jauge, cercles) ne plaisait pas. Quatre variantes montrées (actuelle 388 px ; A étapes verticales 366 ; B tuiles 404 ; C l'action d'abord 310 ; D mini-jauges 414, hauteurs mesurées dans les maquettes), A choisie, puis affinée (une ligne par étape, palier dans le cercle). Choix d'Antoni : couleurs « dorées » (aucun vert), noms complets (montants en rubis gardés, deux noms passent sur deux lignes). Résultat mesuré à 360 px : 70 px repliée (état de départ, rien de mémorisé), 347 px dépliée contre 384 avant. La ligne repliée annonce d'abord ce qu'il y a à récupérer (« À récupérer : Écho-Gemme », « … et 1 autre »), sinon le prochain palier, sinon « Tous les paliers obtenus ». Le trait entre les étapes est doré jusqu'au dernier palier atteint. Deux tests navigateur ajoutés et `page()` ouvre la Maison d'office (`maison=False` pour l'état réel), vus échouer avant.

Découverte en route : la coche d'une étape obtenue n'apparaissait pas parce que le symbole `ic-check` avait été retiré de la page par la PR #25 (retiré comme inutilisé, après que la refonte des fiches avait cessé de l'utiliser). Symbole remis, et nouveau test de données `test_chaque_icone_utilisee_existe` (vu échouer sur `ic-check` avant la correction) : une icône sans symbole s'affiche vide sans aucune erreur.

Déploiement après #35 : l'étape `deploy-pages` a échoué deux fois (run automatique, puis `workflow_dispatch`) avec « No artifacts named github-pages were found ». L'artefact existait (2,2 Mo, non expiré), créé moins d'une seconde avant que l'étape le cherche : GitHub ne l'avait pas encore listé. `githubstatus.com` indiquait « tous systèmes opérationnels ». Aucun changement de notre côté (workflow identique au déploiement réussi 20 minutes plus tôt).

### Pages : attendre l'artefact avant de déployer — 01/12/2026

Les deux échecs de déploiement après #35 (run automatique puis `workflow_dispatch`) venaient d'une course de timing côté GitHub : l'artefact `github-pages` (2,2 Mo) existait mais `deploy-pages` le cherchait moins d'une seconde après sa création, avant que l'API le liste. Le lancement manuel suivant, après #36, a réussi. Nouvelle étape « Attendre que l'artefact soit listé » (`scripts/attendre_artefact.sh`) entre l'envoi et le déploiement : elle interroge l'API jusqu'à voir l'artefact (12 essais de 5 s, borne choisie et non mesurée) et ne fait jamais échouer le déploiement : une erreur de l'API compte comme « pas encore », et si l'artefact reste invisible elle avertit puis laisse `deploy-pages` essayer comme avant. Permission ajoutée : `actions: read` (lecture seule). Cinq tests de données, vus échouer avant : le script avec un faux `gh` (listé tout de suite, après deux essais, erreurs de l'API, jamais vu) et la présence de l'étape avant le déploiement. Impossible à tester hors GitHub : le premier déploiement après la fusion fait foi.

### Ce qui débloque le plus — 01/12/2026

Idée retenue par Antoni parmi cinq (maquette à nombres mesurés sur les 421 fiches). Dans « Que faire maintenant ? », sous les cinq prochaines fiches de l'onglet, cinq objets classés par nombre de fiches restantes dont le prérequis les nomme (à la livraison, sans rien de coché : Grappin 27, Super Grappin 17, Boomerang 15, Bombes 13, Épona 11). Le nombre dit « combien de fiches le nomment », pas « combien il en débloque » : une fiche qui accepte « Grappin ou Boomerang » compte pour les deux, d'où le libellé « Prérequis de n fiches restantes ». Toucher une ligne ouvre la fiche de l'objet (la première non cochée pour « Insecte en flacon », « 3 Pierres »…). Ne figurent ni les prérequis qui ne bloquent jamais ni « 50 Skulltulas ». Le panneau ne se rafraîchissait qu'au rendu de la liste : `updateDashboard` appelle maintenant `refreshNext`, ce qu'un premier test a révélé (« Grappin » restait listé après avoir coché le Super Grappin). Deux tests navigateur, vus échouer avant ; le décompte attendu est calculé dans le test avec sa propre découpe du texte des prérequis.

### Filtre Nuit — 01/12/2026

Idée retenue par Antoni (variante 3B de la maquette). Les 29 fiches « de nuit » sont toutes des Skulltulas (mesuré sur les données) : la case « De nuit seulement » n'apparaît donc que dans un onglet qui a des fiches de nuit, avec leur nombre, et le filtre est ignoré (et ne compte pas dans la pastille) ailleurs, pour qu'une case cochée dans Skulltulas ne vide pas les autres onglets. Le choix reste en place quand on revient dans Skulltulas. Trois tests navigateur, vus échouer avant.

Défaut trouvé en route et corrigé dans la même PR parce qu'il touche la même fonction : `ouvrirFiche` (adresse `#id`, lignes de la Maison, « Ce qui débloque le plus ») remettait à zéro « Masquer cochés » et « À vérifier seulement » mais pas « Faisable maintenant », ajouté plus tard (#32) : avec ce filtre actif, la fiche demandée n'apparaissait pas. Elle remet maintenant aussi à zéro « Faisable maintenant » et « De nuit seulement ». Un quatrième test, vu échouer avant. Règle ajoutée dans `CLAUDE.md` : tout filtre qui peut cacher une fiche doit être remis à zéro dans `ouvrirFiche`.

### Recherche dans tous les onglets — 01/12/2026

Idée retenue par Antoni (n° 5 de la maquette). Sous le champ de recherche, un choix à deux boutons, « Cet onglet » (par défaut) et « Partout · n » ; il n'apparaît que lorsqu'un texte est saisi. En mode « Partout », la recherche passe aussi par les filtres actifs (région, ère, cochés, à vérifier, faisable, nuit), les résultats sont groupés par onglet dans l'ordre des onglets, le premier groupe ouvert et les autres repliés (état perdu à chaque nouvelle recherche), et la Maison des Skulltulas ainsi que la note d'onglet sont masquées. Mesuré à 360 px : « zora » donne 42 fiches dans 15 onglets. Piège rencontré : `.segment`, défini plus bas, imposait trois colonnes au choix ; la règle est donc `.segment.search-scope`. Tests navigateur ajoutés, vus échouer avant.

### Page « Lieux » — 01/12/2026

Idée retenue par Antoni (variante 1A de la maquette). Dernière pastille de la bande : elle ouvre la liste des lieux, triés par nombre de fiches (compte sur les 421 fiches : 32 lieux, Plaine d'Hyrule 32 fiches, Village Cocorico 31 fiches dans 11 onglets), puis un lieu montre ses fiches groupées par onglet avec l'en-tête « Lieu · fait / total » et un bouton de retour. Elle réutilise le rendu groupé de la recherche « Partout » (un seul code pour les deux). Les filtres et la recherche s'appliquent dans un lieu ; sur la liste, la recherche filtre les noms de lieux. Défaut évité : `ouvrirFiche` ne quittait pas la page quand l'onglet de la fiche était déjà l'onglet actif ; la condition tient maintenant compte de `lieuxMode`. Deux symboles ajoutés (`ic-chevron`, `ic-back`). Trois tests navigateur, vus échouer avant (pastille absente).

### Conformité des écrans ajoutés : contraste, focus, zones tactiles, icônes — 03/12/2026

Suite à la question d'Antoni « est-ce qu'on respecte les règles communes ». Écarts relevés : le choix « Cet onglet / Partout » et la page « Lieux » n'avaient que des captures et une mesure des zones tactiles, pas les tests de contraste AA et de focus du dépôt ; et les icônes. Contraste, focus et zones tactiles sont maintenant testés sur trois états (Partout, liste des lieux, un lieu, en clair et en sombre pour le contraste). Ces trois tests passent sur la page actuelle (ces écrans étaient conformes) et ont été vus échouer sur une copie sabotée (contraste 1,83:1 sur le compteur d'un lieu, focus retiré, ligne de 37 px). Le premier essai a signalé 2,53:1 sur la bande du haut : c'était la photo de page entière faite après un défilement ; le test remonte maintenant en haut avant de mesurer.

Icônes : comparaison avec la source officielle (google/material-design-icons, dossier `materialsymbolsrounded`, poids 400) : les 23 icônes Material du site, pas seulement `ic-chevron` et `ic-back` ajoutées le 01/12, étaient des variantes non arrondies. Antoni a choisi de tout migrer dans cette PR. Les tracés de référence sont dans `tests/icones_material.json` et un test de données compare `index.html` à ce fichier (vu échouer avant la migration). Le remplissage (plein ou non) de chaque icône est celui qu'elle avait déjà. Non vérifiées : les 28 icônes de catégorie `ic-c-*` et 4 dessins propres, listés « hors Material » avec la raison.

Aussi tranché avec Antoni : une fusion par go explicite, PR par PR (mon interprétation de « Go pour tt jusqu'à fusion » comme un go pour toute la série était une dérogation à la règle commune) ; la correction de `ouvrirFiche` glissée dans la PR du filtre Nuit reste signalée ici, sans règle de plus.

Suite, 03/12/2026 (même PR, même sujet : conformité des icônes) : relevé de l'origine des icônes de catégorie. Tentative sur environ dix noms Material par icône, en tracé 24 px puis 48 px, arrondi et non arrondi, avec et sans remplissage. Onze `ic-c-*` (biggoron, flacons, fées, flèches, armes, objets, donjons, boss, réceptacles, quêtes, coffres) correspondent exactement à Material Symbols arrondis en taille optique 48 : elles sont entrées dans `tests/icones_material.json` (34 icônes au total). Seize n'ont aucune correspondance exacte ; la silhouette la plus proche, mesurée par recouvrement de masques, ne dépasse pas 0,88 : leur origine reste inconnue, elles sont listées « hors Material » avec cette raison. Rien n'a été changé dans `index.html` pour elles : décision à prendre avec Antoni (les redessiner depuis Material, ce qui change leur aspect, ou les garder). Les quatre dessins propres (triforce, thèmes, engrenage) restent hors liste.

### Icônes de catégorie : origine retrouvée — 03/12/2026

Correction de ma conclusion du même jour dans le lot précédent (« seize sans origine Material »). Comparer les silhouettes (masques à 96 px) a montré que les 16 icônes de catégorie restantes sont bien des Material Symbols arrondis en taille 48 : recouvrement de 1,00 pour quinze (masques, Skulltulas, cœurs, chants, améliorations, équipement, mini-boss, clés, pierres, Poes, potins, pensées, vaches, chrono, ennemis), tracé identique caractère pour caractère pour une (Âmes = `mist`). Mon premier test d'égalité du texte échouait parce que le fichier officiel écrit les chiffres du tracé autrement (arrondis), pas parce que le dessin était autre. Le choix d'Antoni « les redessiner depuis Material » n'a donc plus d'objet : aucune icône du site n'est changée. `tests/icones_material.json` passe à 50 icônes (les quinze en `equivalence: silhouette` avec la raison écrite) ; seuls `ic-triforce`, `ic-theme-*` et `ic-gear` restent hors liste, ce sont des dessins propres. Limite : la mention « 1,00 » vient d'une mesure faite à la main hors dépôt, pas d'un test du dépôt ; le test garde seulement les tracés tels quels.

### Décisions sur les points ouverts — 03/12/2026

Antoni a tranché les points listés dans `RESTE-A-FAIRE.md` : la Triforce de l'en-tête reste (identité visuelle ; la règle qui l'écartait ne visait que l'icône d'installation) ; la pause des fées est retirée de la liste ; `original.html` n'est pas ajouté au dépôt ; les 13 anciennes Skulltulas non reportées ne donnent lieu à rien dans l'appli (il les recoche à la main) ; les prérequis ambigus de « Faisable maintenant » (Épona, Insecte en flacon, Carte Gerudo) restent tels quels jusqu'à une erreur constatée. Décidé aussi, traité dans des lots séparés : retirer l'onglet Grands Poes (garder Âmes), mesurer le poids et le temps de chargement avant de toucher à `versions/`, confirmer les fiches « À vérifier » une catégorie à la fois en commençant par la plus petite. Docs seulement, aucun changement de page.

### Retrait de l'onglet Grands Poes — 03/12/2026

Décision d'Antoni (trois réponses : retirer Grands Poes et garder Âmes, accepter la perte de progression avec copie de secours, export fait avant). Les 10 fiches `cl1` à `cl10`, la carte du tableau de bord, la pastille de la bande, l'entrée de `TABS`, la section « Grands Poes » de `SECTION_ORDER` et l'icône `ic-c-poes` sont retirés ; la note d'Âmes ne renvoie plus à l'autre onglet. Le total passe de 421 à 411 fiches et de 27 à 26 catégories. Aucun report de progression de Grands Poes vers Âmes : pas d'appariement sûr, et CLAUDE.md interdit de deviner une paire. Migration une seule fois (marqueur `oot_sw2_poes`) : si la sauvegarde porte des `cl1` à `cl10`, copie de secours `oot_sw2_save_avant_poes` puis nettoyage et message avec le nombre de cases et de notes perdues. Piège trouvé par un test : les notes des Grands Poes étaient déjà jetées par `cleanNotes` au chargement (id inexistant) et donc absentes de la copie de secours ; la migration relit le texte brut du stockage pour les y mettre. Les ids `cl1` à `cl10` ne doivent jamais être réutilisés (un test de données le vérifie). Cinq tests, vus échouer avant : fiches (411), ids non réutilisés, interface sans Grands Poes, note d'Âmes, migration.

### « À vérifier », lot 1 — 03/12/2026

Sources validées par Antoni : FinalBoss.io, VGC, KeenGamer, RPG Site (Zelda Wiki refuse les accès automatiques, HTTP 403). Règle en cas de désaccord : la fiche garde « À vérifier » et la mention dit les deux versions. `eq18` (Grande Fée #2) : échange confirmé par VGC et RPG Site (Attaque Tourbillon, 50 Rubis), mention retirée, « améliorée » retiré du titre et du texte. `mk6` (30 Rubis : FinalBoss, VGC, KeenGamer ; 50 : Zeldacentral), `mk13` (un seul masque emprunté à la fois, aucun ordre fixé), `eq44` (VGC contre Zeldacentral sur la stèle) et `ob5` (RPG Site contre Puissance Zelda) : mentions réécrites avec les sources. `mk13` perd son prérequis « Masque de Goron rendu » (déduction non confirmée) : la règle correspondante de `REQ_REGLES` est retirée. `pg50` et `cl67` : inchangées. Tests : `FichesAVerifierLot1` (vus échouer avant la modification).

### « À vérifier », quarts de cœur — 03/12/2026

Mêmes sources que le lot 1 (FinalBoss.io, VGC, KeenGamer, RPG Site ; Zelda Wiki bloqué). Les six fiches `hc4`, `hc11`, `hc12`, `hc27`, `hc30` et `hc33` gardent « À vérifier » ; leur texte ne change pas, leur mention dit qui donne quoi : rochers de `hc4` non expliqués par les guides, supplément de creusage de `hc11` (5 ou 20 Rubis), tombe de `hc12` sans fleurs dans aucun guide (Chant du Soleil : FinalBoss oui, KeenGamer non), seuil de pêche de `hc27` (50 ou 55 cm), caisse ou coffre de `hc30`, seuil de l'archerie de `hc33` (700, 750 ou 1 000 points, prix d'entrée non confirmé). KeenGamer n'a été lu qu'en partie (résumé pour la fin du guide). Test : `FichesAVerifierQuartsDeCoeur`, vu échouer avant la modification.

### « À vérifier », épreuves et Skulltulas — 03/12/2026

`fo1` à `fo3` (Salle des Ennemis Déchus) : la mention cite KeenGamer pour la récompense (trophée dans la chambre de Link, Forêt Kokiri) et dit que les autres guides lus ne précisent pas où elle s'expose ; la fiche garde « À vérifier » (noms français non officiels). Texte des fiches inchangé. `sk18`, `sk99` et `sk100` : laissées telles quelles, le choix d'Antoni du 01/12/2026 est déjà dans les fiches. Test : `FichesAVerifierEpreuves`, vu échouer avant la modification. Source lue par un résumé de recherche, pas la page entière.

### « À vérifier », équipement, chants et sacs — 03/12/2026

Sources : FinalBoss.io, VGC, KeenGamer (pages lues par un sous-agent, texte complet sauf mention contraire). Six fiches confirmées par trois guides perdent « À vérifier » : `eq32` (Grand Carquois, Cocorico est Kakariko), `eq35` (Écaille d'Or), `eq49` à `eq52` (sacs Mojo) ; `eq49` et `eq50` gagnent leur emplacement (marchand des Bois Perdus ; grotte derrière un rocher à la bombe près de la Clairière des Bois Sacrés), l'ère reste « Les deux ». Deux textes corrigés d'après les guides, mention gardée avec les deux versions : `eq14` (Sheik enseigne le Requiem à la sortie du Temple de l'Esprit, pas à la première arrivée au Colosse) et `eq36` (Goron qui roule arrêté à la bombe, ou boutique à 600 Rubis ; plus de « tunnels à la bombe », qui concernent l'enfant). Mentions réécrites, textes inchangés : `eq12`, `eq28` (3 ou 5 tirs, ordre 40/50), `eq33` (1 400 points, prix non confirmé), `eq41`, `eq42` (côté des coffres et Nabooru non couverts), `eq48` (8 notes ou 6 à 8 ; « #13 » est notre numérotation). Tests : `FichesAVerifierEquipement`, vus échouer avant la modification.

### « À vérifier », collecte (Âmes, coffres à graines, vaches) — 03/12/2026

Sources lues : FinalBoss.io, KeenGamer, RPG Site et VGC (RPG Site lu en entier jusqu'à environ 40 000 caractères, le reste en résumé de modèle). Aucune fiche ne perd « À vérifier » : rien n'est confirmé par deux guides indépendants. `cl11` à `cl20` (Âmes = Grands Poes de la Plaine) : méthode confirmée par KeenGamer et FinalBoss, mais les deux guides ne placent pas les mêmes dix points et aucun ne reprend nos descriptions ; récompenses : flacon à 500 points, Rubis d'or de 200 Rubis à 1 000 ; 20 ou 30 Rubis par Poe. `cl93` à `cl105` (« Coffre à graines », nom de Zeldacentral) : aucune page lue ne parle de coffre ou de marchand de graines, la mention le dit ; fiches et progression intactes. `cl29`, `cl88`, `cl89`, `cl92` : mentions avec les détails de FinalBoss et de RPG Site. Non couvertes par aucune page lue : `cl35` à `cl38` (rangée de Pierres à potin), `cl87`, `cl90`, `cl106` à `cl109`. Pour `pg` (22 fiches) : laissées telles quelles, seul FinalBoss détaille les stratégies. Test : `FichesAVerifierCollecte`, vu échouer avant la modification.

### « À vérifier » : ce qui reste — 03/12/2026

Fin du passage sur les fiches « À vérifier ». Décision d'Antoni : `pg` (23 fiches, dont 22 aux stratégies de donjons et de boss détaillées par FinalBoss.io seul, plus `pg50`) et `ck` (26 fiches, présence des clés d'après le jeu d'origine) restent telles quelles, faute de source indépendante lisible en entier. Compte mesuré sur `index.html` après les lots du jour : 111 fiches marquées (38 `cl`, 26 `ck`, 23 `pg`, 9 `eq`, 6 `hc`, 3 `sk`, 3 `fo`, 2 `mk`, 1 `ob`). Les lots de la journée : fiches isolées (#46), quarts de cœur (#47), épreuves (#48), équipement, chants et sacs (#49), collecte (#50). Aucun code ni donnée de fiche modifié dans ce lot.

### Retour visuel à l'appui (couches d'état Material 3) — 03/12/2026

Audit de l'interface d'après m3.material.io (couches d'état : survol 8 %, appui 10 %) et developer.android.com : le CSS n'avait que 9 règles `:hover` et une seule `:active` (le bouton de thème), donc un doigt posé sur une fiche, une puce ou une carte ne changeait rien à l'écran. Ajout en fin de feuille de style de deux jetons (`--etat-survol`, `--etat-appui`) et d'une ombre intérieure en `color-mix` sur la couleur du texte (survol seulement avec `(hover: hover)`, appui partout) pour fiches, cases, puces, cartes, boutons, groupes, Maison et Lieux. Le focus garde son anneau. Test `test_retour_visuel_a_l_appui`, vu échouer avant la modification. Les cinq autres lots de l'audit (aria-current, colonne à 840 px, texte secondaire, « Il te manque » plus discret, bord à bord) suivent, une PR chacun.

### Navigation : aria-current sur la bande — 03/12/2026

Lot 2 de l'audit UI. Les pastilles de la bande du bas (catégories et « Lieux ») portaient `aria-pressed`, qui dit « bouton bascule » ; c'est de la navigation, donc la pastille de la page courante porte `aria-current="true"` et les autres n'ont aucun des deux attributs. Le style actif suit `aria-current`. Les puces de filtre et les choix des réglages gardent `aria-pressed` (ce sont de vrais boutons bascule). Test `test_navigation_aria_current` vu échouer avant le code ; deux assertions de Lieux adaptées. Non écouté sur lecteur d'écran réel.

### Colonne centrée sur grand écran — 03/12/2026

Lot 3 de l'audit UI. À partir de 840 px de large (classe de fenêtre M3 « large »), la liste des fiches (`main`) tient dans une colonne de 840 px centrée ; avant, elle s'étirait sur 1228 px à 1280 px d'écran (mesuré). Le téléphone n'est pas touché. L'en-tête et le tableau de bord gardent leur largeur : seul `main` est contraint. Test `test_colonne_centree_sur_grand_ecran` vu échouer avant le CSS. À regarder sur le PC.

### Texte secondaire à 0,8 rem — 03/12/2026

Lot 4 de l'audit UI. Le texte secondaire (méta des fiches `.item-meta`, prérequis `.item-req`, en-têtes et note du tableau des masques) passe de 0,78 rem (12,48 px) à 0,8 rem (12,8 px). Les pastilles numériques à taille fixe (`.sh-node`, `.filters-count`) gardent 0,78 rem. Mesuré avant/après (hauteur de `main`, Chromium, défilement non compris) : Skulltulas 9276 → 9565 px à 360 px de large (+289, +3,1 %) et 8247 → 8343 px à 412 px (+96, +1,2 %) ; Équipement 875 → 902 et 798 → 804 ; Masques 1623 → 1674 et 1533 → 1542. Le surcoût vient de lignes qui passent à la ligne suivante. Test `test_texte_secondaire_12_8_px` vu échouer avant le CSS. À regarder sur le S26.

### « Il te manque » plus discret — 03/12/2026

Lot 5 de l'audit UI (maquette validée par Antoni). Sur une fiche dont le prérequis n'est pas rempli, le texte « Il te manque : … » passe du rouge au gris secondaire ; seule l'icône clé reste rouge. Le sens est porté par les mots, pas par la couleur. Prérequis rempli : inchangé (doré). Test `test_il_te_manque_discret` vu échouer avant le CSS ; le contraste du gris reste mesuré par les tests AA existants. À regarder sur le S26.

### Bord à bord (viewport-fit=cover) — 03/12/2026

Lot 6 de l'audit UI. Correction d'une erreur de ma part : la bande de catégories est collée en **haut** (`position: sticky; top: 0`), pas en bas comme je l'ai écrit dans le lot 2 (« bande du bas » dans ce journal et dans `RESTE-A-FAIRE.md` : à lire « bande du haut »). Les éléments fixes en bas sont la barre d'annulation (`.undo-bar`) et le rappel d'export (`.export-nudge`). `viewport-fit=cover` est ajouté et les éléments collés aux bords gardent une marge sûre : haut sur la bande, bas sur la barre d'annulation et le rappel d'export, côtés par les jetons `--marge-g` / `--marge-d` (conteneur et bande). Sans encoche ni barre de gestes ces marges valent 0 : la mise en page ne bouge pas (suites de tests inchangées). Tests `BordABord` vus échouer avant le code. Effet réel **non vérifié** : aucun appareil à encoche ni S26 ici.

### Règles communes mises à jour — 03/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 456a10f), par la propagation automatique.

### Règles communes mises à jour — 03/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 563dd74), par la propagation automatique.

### Règles communes mises à jour — 03/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 3b64bd5), par la propagation automatique.

### Règles communes mises à jour — 03/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 654227d), par la propagation automatique.

### Règles communes mises à jour — 27/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit ee8accc), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 8e29dc6), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 6b69281), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit f2010d7), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 38eb022), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit a8da7ca), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit aa58eae), par la propagation automatique.

### Règles communes mises à jour — 31/12/2026

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 53cb549), par la propagation automatique.

### Règles communes mises à jour — 01/01/2027

Bloc commun de `CLAUDE.md` aligné sur `regles-communes` (BLOC.md, commit 34a7f45), par la propagation automatique.
