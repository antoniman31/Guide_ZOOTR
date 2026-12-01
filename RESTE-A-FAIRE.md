# Reste à faire

Mis à jour le 01/12/2026 (partitions de l'Ocarina). Les chiffres viennent de mesures sur `index.html` (v5.1) ; rien n'a été testé sur appareil réel.

## À tester sur le S26 et le PC

- Ouverture de https://antoniman31.github.io/Guide_ZOOTR/ : Réglages › À propos doit afficher le commit court et la date du build.
- Thèmes clair et sombre, défilement de l'en-tête et de la bande de navigation.
- Export et import JSON, code de sauvegarde, rappel d'export.
- Migration d'une ancienne sauvegarde (v5.0) : la copie de secours est dans `oot_sw2_save_avant50`.
- Partitions : pastilles lisibles sur le Boléro (8 notes) à la largeur du S26 ; touches conformes au jeu (correspondance relevée sur Zeldacentral seulement).
- Chant de l'Épouvantail : composer 8 notes, recharger la page, exporter puis importer : la mélodie revient.
- Double appui sur le logo AM.31.
- Écran toujours allumé (`oot_sw2_wake`), jamais testé sur le S26.
- Chrono d'une étape d'échange (Champignon Suspect) : le lancer, passer sur une autre appli une minute, revenir : il doit avoir avancé d'une minute.
- Au clavier sur le PC : Réglages s'ouvre avec Entrée, Tab reste dans la fenêtre, Échap ramène sur le bouton Réglages.
- Réinitialiser puis Annuler : aucun fichier téléchargé.

## Données à trancher

- Écarts de comptage avec Zeldacentral (tableau « Totaux ») : Améliorations 10 contre 14, Quêtes secondaires 3 contre 6, Équipement, Objets et Masques découpés autrement. Rapport fiche par fiche à faire depuis les sous-pages Zeldacentral et Puissance Zelda, avant tout ajout.
- Vache #8 (`cl91`, Forteresse Gerudo) : aucune source lue ne la confirme ; la garder « À vérifier » ou la retirer (la case cochée disparaîtrait, exporter avant).
- Skulltula #18 (texte du guide identique à la #17), #99 et #100 (le guide dit « Enfant », la #100 demande des objets d'adulte).
- 13 anciennes Skulltulas sans équivalent sûr après la renumérotation de la v5.0 : leur progression n'a pas été reportée (anciens ids sk13, sk20, sk21, sk40, sk43, sk51, sk57, sk68, sk69, sk72, sk77, sk83, sk97). À recocher à la main si besoin.
- Pêche (`eq35`) : seuil en livres sur la fiche, 50 cm enfant et 60 cm adulte chez Puissance Zelda.
- Ère de `eq10` (Adulte alors que la description parle aussi d'enfant).
- `eq28`, `eq29`, `eq35` : descriptions courtes gardées volontairement.
- 125 fiches portent « À vérifier » : 49 dans les collectibles (préfixe `cl`), 26 Clés et Cartes (`ck`, d'après le jeu d'origine), 23 Réceptacles (`pg`, dont les boss d'eau, d'ombre et d'esprit appuyés sur FinalBoss.io seul), 12 équipements, 6 quarts de cœur, 3 Skulltulas, 3 ennemis, 2 masques, 1 objet.
- Noms français non confirmés dans le remake : Sœurs Poe, Sombre Link, Poing de fer, masques.

## Conformité aux règles communes

- Contraste de la bande de navigation (chips qui défilent) : hors de l'écran sur la photo, non mesuré par les tests ; à regarder à la main.
- Une PR qui touche l'interface finit par la liste « à vérifier sur le S26 ou le PC » : la section ci-dessus la tient à jour.

## En attente d'un « ok » d'Antoni

- Refonte des fiches : plus compactes, état (coché, à vérifier) lisible d'un coup d'œil, nouveau style ; maquettes HTML d'abord.
- Carte interactive : abandonnée pour l'instant (aucune carte libre du remake connue, droits du fond de carte incertains, 418 coordonnées sans source). Leaflet, libre, s'embarquerait sans serveur tiers si un fond libre apparaît.
- PWA : installable sur le S26 et utilisable hors ligne, sans service tiers.
- Petites clés par donjon (hors 100 % jusqu'ici, choix d'Antoni).
- Pause des fées : abandonnée, à rouvrir seulement si Antoni s'en souvient.

## Dépôt

- `original.html` (le compagnon d'origine, v2.1) n'est pas poussé ; à ajouter seulement si Antoni le veut.
- `versions/` pèse 7,4 Mo et sera publié avec la page, dépôt public : à alléger si le site devient lent.
