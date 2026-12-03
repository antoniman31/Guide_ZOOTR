# Reste à faire

Mis à jour le 01/12/2026 (décisions sur les données). Les chiffres viennent de mesures sur `index.html` (v5.1) ; rien n'a été testé sur appareil réel.

## À tester sur le S26 et le PC

- Ouverture de https://antoniman31.github.io/Guide_ZOOTR/ : Réglages › À propos doit afficher le commit court et la date du build.
- Thèmes clair et sombre, défilement de l'en-tête et de la bande de navigation.
- Export et import JSON, code de sauvegarde, rappel d'export.
- Migration d'une ancienne sauvegarde (v5.0) : la copie de secours est dans `oot_sw2_save_avant50`.
- Partitions : pastilles lisibles sur le Boléro (8 notes) à la largeur du S26 ; touches conformes au jeu (correspondance relevée sur Zeldacentral seulement).
- Chant de l'Épouvantail : composer 8 notes, recharger la page, exporter puis importer : la mélodie revient.
- Double appui sur le logo AM.31.
- Fiches en liste : cocher d'un doigt sans ouvrir le détail, déplier avec la flèche, titres coupés lisibles, fiches cochées barrées en clair et en sombre.
- Écran toujours allumé (`oot_sw2_wake`), jamais testé sur le S26.
- Chrono d'une étape d'échange (Champignon Suspect) : le lancer, passer sur une autre appli une minute, revenir : il doit avoir avancé d'une minute.
- Au clavier sur le PC : Réglages s'ouvre avec Entrée, Tab reste dans la fenêtre, Échap ramène sur le bouton Réglages.
- Réinitialiser puis Annuler : aucun fichier téléchargé.
- PWA : Réglages › À propos doit afficher « Hors ligne : prêt » ; installer l'appli depuis le menu de Chrome, couper le réseau (mode avion), la relancer : la page et la progression sont là. Icône « GZ » lisible sur l'écran d'accueil, y compris rognée en rond. Après un déploiement, la nouvelle version apparaît au lancement suivant, connecté.
- Écran de démarrage : sur le S26, vérifier l'enchaînement avec celui d'Android (pas de saut de couleur ni de logo), le ressenti de la seconde, et qu'il ne revient pas en revenant sur l'appli déjà ouverte. Si la seconde gêne : la baisser ou le retirer.
- Réglages › Affichage : les trois boutons de thème suivent bien le bouton de l'en-tête ; couper l'écran de démarrage puis relancer l'appli installée ; couper les fées ; les réglages restent après fermeture de l'appli.
- Taille du texte : essayer les trois crans sur le S26, vérifier qu'aucun texte n'est coupé (surtout les fiches ouvertes, la bande de navigation et les partitions) et que les boutons restent faciles à viser.
- Réglages › Sauvegarde : exporter en JSON et vérifier la date affichée (heure de Paris) ; changer le pas du rappel ; « Forcer la mise à jour » avec réseau sur l'appli installée (la page se recharge, la progression est intacte) puis en mode avion (message de refus). Non couvert par un test : la désinscription du service worker elle-même.
- Réglages › À propos : « Copier les infos » sur le S26 (le presse-papiers exige https : sinon le texte s'affiche à copier à la main) ; relire la liste des sources : ce qu'elle attribue à chaque guide vient des mentions dans les fiches, pas d'une relecture des guides.
- Réglages en cinq cartes repliables : vérifier sur le S26 que chaque en-tête et chaque interrupteur se viennent facilement au doigt, que les résumés à droite restent lisibles aux trois tailles de texte, et que l'ouverture d'une carte ne fait pas sauter la fenêtre.
- Réglages après raccourcissement des textes : relire sur le S26 l'avertissement unique de Sauvegarde, les sources sur deux lignes, le texte « prêt. » / « indisponible » de l'état hors ligne, et que le résumé « jamais exportée » ou la date du titre de Sauvegarde suffit sans la ligne retirée.
- Réseau lent : sur le S26, avec un Wi-Fi très faible (ou en s'éloignant du routeur), ouvrir l'appli installée : la page doit s'afficher en 3 à 4 s environ au lieu d'attendre le réseau. Non mesuré sur un vrai réseau, seulement avec un serveur local simulé.
- Maison des Skulltulas (onglet Skulltulas) : repliée à l'ouverture, une ligne qui dit « À récupérer : … » ou le prochain palier ; un appui la déplie en cinq étapes reliées par un trait doré (jusqu'au dernier palier atteint) ; cocher des Skulltulas fait changer les états (« encore n », « À récupérer », « Obtenu ») sans la déplier ni la replier ; toucher une étape ouvre la fiche de sa récompense ; lisible aux trois tailles de texte, noms complets sur deux lignes.
- Tableau de bord : les quatre groupes sont réduits à l'ouverture, chacun se déplie d'un appui sur toute sa ligne (chevron à droite, compteur fait / total) ; toucher une carte (ex. Cœurs) change d'onglet et fait défiler jusqu'à la ligne de recherche sans que les fiches soient coupées par la bande du haut ; le même geste fonctionne avec les pastilles de la bande, y compris depuis le haut de la page.
- Recherche partout : taper « zora » fait apparaître « Cet onglet » / « Partout · n » ; « Partout » groupe les résultats par onglet (premier groupe ouvert, les autres repliés par un appui sur l'en-tête), cocher une fiche depuis un groupe met bien à jour les compteurs ; changer d'onglet remet « Cet onglet » ; la Maison des Skulltulas disparaît pendant une recherche partout.
- Page Lieux : la pastille « Lieux » en fin de bande ouvre la liste (32 lieux, 56 px par ligne au doigt) ; toucher un lieu montre ses fiches groupées par onglet (premier groupe ouvert), cocher met à jour « fait / total » en haut, « Tous les lieux » revient à la liste, toucher un onglet de la bande quitte la page ; les filtres et la recherche s'appliquent dans un lieu.
- Icônes : les 23 icônes Material (coche, chevron, recherche, réglages, cœur, clé…) sont passées en variante arrondie : leur forme change un peu partout (traits plus doux) ; vérifier qu'elles restent reconnaissables et nettes à taille réelle, en clair et en sombre.
- Filtre Nuit : dans Skulltulas, la case « De nuit seulement » avec le nombre 29 ; la cocher ne laisse que les fiches de nuit ; dans un autre onglet (Cœurs…) la case disparaît et la liste n'est pas filtrée ; ouvrir une adresse `#sk1` ou une ligne de la Maison avec un filtre actif montre bien la fiche.
- Ce qui débloque le plus : ouvrir Filtres puis « Que faire maintenant ? » ; sous les cinq prochaines fiches, cinq objets classés (Grappin 27, Super Grappin 17, Boomerang 15… sans rien de coché) ; toucher une ligne ouvre la fiche de l'objet dans son onglet ; cocher le Super Grappin fait disparaître « Grappin » et « Super Grappin » de la liste sans fermer le panneau.
- Filtres repliés à l'ouverture : « Filtres » se déplie d'un appui (les trois cases, l'ère, « Que faire maintenant ? », « Lieu »), la pastille rouge donne le nombre de filtres actifs (essayer « À vérifier seulement » puis refermer : la pastille reste), le champ de recherche reste lisible (« Dans Skulltulas… ») aux trois tailles de texte.
- Fiches liées ajoutées : cocher « Flacon #2 » coche l'épreuve chrono des Super Cocottes ; cocher « Scène de la Forêt — Masque de Mort » coche l'amélioration #14 (et le Masque de Vérité la #13) ; vérifier le compte des Améliorations (14) et des Vaches (8). Sauvegarde déjà alignée : la copie `oot_sw2_save_avant_liens` est réécrite à la première ouverture si des cases s'ajoutent.
- Retrait de Grands Poes : exporter le JSON avant la mise à jour ; à la première ouverture, si des Grands Poes étaient cochés, un message donne leur nombre et la copie `oot_sw2_save_avant_poes` les garde ; le tableau de bord n'a plus de carte Grands Poes et la bande n'a plus la pastille ; Âmes (10 fiches) est intact. Recocher dans Âmes si besoin.
- Faisable maintenant : cocher le Grappin dans Objets, puis ouvrir Skulltulas : les fiches qui le demandent n'affichent plus « Il te manque » ; la case « Faisable maintenant » masque les fiches dont il manque un prérequis ; cocher le Super Grappin seul suffit pour « Grappin » ; les lignes rouges restent lisibles en clair et en sombre.
- Retour visuel à l'appui : sur le S26, poser un doigt sur une fiche, une puce de la bande, une carte du tableau de bord et un bouton : le fond doit s'assombrir ou s'éclaircir légèrement tant que le doigt est posé, en clair et en sombre, sans masquer le texte ; sur le PC, le survol à la souris donne une teinte plus légère.
- Bord à bord : sur le S26, en portrait puis en paysage et en application installée, vérifier que la bande du haut, la barre d'annulation et le rappel d'export ne passent ni sous la barre d'état ni sous la barre de gestes, et que rien n'a bougé ailleurs.
- « Il te manque » : sur le S26, une fiche Skulltula dont le prérequis manque (Grappin, Boomerang…) affiche le texte en gris et la clé en rouge ; vérifier que ça reste lisible et repérable.
- Texte secondaire : sur le S26, la ligne méta et les prérequis des fiches (Skulltulas surtout) sont un peu plus grands (12,8 px au lieu de 12,48) ; vérifier que rien ne déborde ni ne se coupe.
- Grand écran : sur le PC, la liste des fiches doit former une colonne centrée de 840 px (l'en-tête et le tableau de bord restent larges) ; dis-moi si l'ensemble paraît déséquilibré.
- Navigation : avec TalkBack sur le S26, la bande du haut doit annoncer la pastille courante (« page actuelle ») et non « bouton bascule ».
- Compteur de cœurs : cocher des quarts et un réceptacle, le total (sur 20) et le quart en cours suivent, en clair et en sombre.
- Liens directs : bouton « Lien » d'une fiche dépliée sur le S26 (le partage Android s'ouvre) et sur le PC (« Lien copié. ») ; ouvrir l'adresse copiée dans un nouvel onglet : la bonne fiche s'ouvre, dépliée, même si un filtre était actif.
- Filtre « À vérifier seulement » : sur le S26, vérifier que les deux cases de la barre de filtres tiennent (sur une ligne ou deux), se visent au doigt et que la liste filtrée est celle attendue dans Cœurs (6 fiches) et Clés & Cartes (26).
- Import : importer un JSON ou un code où un boss est coché sans son réceptacle ; le message « N case(s) cochée(s) automatiquement » doit s'afficher, et l'annulation doit tout restaurer. Exporter avant.
- Fiches liées : sur le S26, cocher un boss et voir son réceptacle et sa pierre se cocher ; décocher ; lire la ligne « Se coche avec ». Après la première ouverture, vérifier le message du nombre de cases ajoutées et que la progression est juste (copie `oot_sw2_save_avant_liens` gardée). Exporter le JSON avant de mettre à jour.
- Icônes des cartes de catégorie : sur le S26, vérifier que chacune se reconnaît à 24 px (Âmes `mist`, Flèches, Ennemis `target` sont les plus faibles), que les titres de deux lignes ne sont pas coupés, et le rendu en clair comme en sombre.

## Déploiement

- Vérifier au premier déploiement après la fusion de « Pages : attendre l'artefact » que l'étape « Attendre que l'artefact soit listé » est verte et que son journal dit « listé après n essai(s) ». La borne (12 essais de 5 s) est un choix, non mesuré ; si elle ne suffit pas, la relever. Le script ne fait jamais échouer le déploiement : un avertissement jaune dans le journal veut dire que l'artefact est resté invisible.

## Données à trancher

- Prérequis « Faisable maintenant » : « Épona » a pour repère le Chant d'Épona (pas le cheval lui-même) et « Insecte en flacon » vaut n'importe quel flacon coché ; « Carte Gerudo » (1 fiche) a été rangée parmi les prérequis qui ne bloquent jamais, avec petite clé, 100 Rubis, Flamme Bleue et Rien. À confirmer à l'usage (décidé le 03/12/2026 : on laisse tel quel jusqu'à une erreur vue sur le S26).
- Améliorations Mojo (`eq49` à `eq52`) : confirmées le 03/12/2026 par VGC, KeenGamer et FinalBoss (40 rubis ; marchand des Bois Perdus, grotte près de la Clairière des Bois Sacrés, scène de la forêt avec les masques) : « À vérifier » retiré. L'ère reste « Les deux », aucun guide ne la précise. `eq51` et `eq52` sont liées à `mk11` et `mk10`.
- Skulltulas #18, #99 et #100 : tranché le 01/12/2026, les fiches sont déjà telles que choisies (#18 lieu et Grappin du guide avec texte à nous, #99 Enfant, #100 Adulte d'après les objets requis, déduction non confirmée par le guide). Elles gardent « À vérifier » : à confirmer en jeu, puis retirer la mention.
- 13 anciennes Skulltulas sans équivalent sûr après la renumérotation de la v5.0 : leur progression n'a pas été reportée (anciens ids sk13, sk20, sk21, sk40, sk43, sk51, sk57, sk68, sk69, sk72, sk77, sk83, sk97). Décidé le 03/12/2026 : rien dans l'appli, Antoni recoche à la main si besoin.
- Pêche (`eq35`, `hc27`) : `eq35` confirmée le 03/12/2026 (plus de 60 cm, FinalBoss et Puissance Zelda), mention retirée ; `hc27` garde « À vérifier » (50 cm chez VGC et FinalBoss, 55 cm chez KeenGamer et RPG Site). À confirmer en jeu.
- `eq28`, `eq29`, `eq35` : descriptions courtes gardées volontairement.
- 111 fiches portent « À vérifier » (compte fait le 03/12/2026 sur `index.html`) : 38 collectibles (`cl`), 26 Clés et Cartes (`ck`, d'après le jeu d'origine), 23 Réceptacles (`pg`), 9 équipements (`eq`), 6 quarts de cœur (`hc`), 3 Skulltulas, 3 ennemis (`fo`), 2 masques, 1 objet. Faits le 03/12/2026 : fiches isolées, quarts de cœur, épreuves (Skulltulas laissées telles quelles), équipement, chants et sacs (`eq32`, `eq35`, `eq49` à `eq52` confirmées ; `eq14` et `eq36` corrigées d'après trois guides ; le reste avec mentions et sources). `pg50` et `cl67` inchangées. Collecte (`cl`) : mentions précisées le 03/12/2026 pour les Âmes, les coffres à graines (aucune source lue ne les confirme) et quatre vaches ; `pg` laissées telles quelles. Décision d'Antoni du 03/12/2026 : les 23 `pg` (dont 22 aux stratégies détaillées par FinalBoss seul ; `pg50` laissée aussi) et les 26 `ck` (clés d'après le jeu d'origine) restent « À vérifier » telles quelles, faute de source indépendante lisible en entier ; les `cl` non couvertes par une page lue (`cl35` à `cl38`, `cl87`, `cl90`, `cl106` à `cl109`) aussi. Les rouvrir seulement si un guide du remake les détaille, ou après un essai en jeu.
- Noms français non confirmés dans le remake : Sœurs Poe, Sombre Link, Poing de fer, masques.

## Conformité aux règles communes

- Une PR qui touche l'interface finit par la liste « à vérifier sur le S26 ou le PC » : la section ci-dessus la tient à jour.


## Dépôt

- `original.html` (le compagnon d'origine, v2.1) n'est pas poussé : décidé le 03/12/2026 de ne pas l'ajouter.
- `versions/` pèse 7,4 Mo et sera publié avec la page, dépôt public : à alléger si le site devient lent.

