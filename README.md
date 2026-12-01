# Guide_ZOOTR

Checklist 100 % de Zelda: Ocarina of Time (remake Switch 2), en un seul fichier HTML sans dépendance ni serveur tiers. Installable (PWA) et utilisable hors ligne : `manifest.webmanifest`, `sw.js` et `icones/` (« GZ » dans la police du titre) l'accompagnent. Un écran de démarrage (« GZ », titre) s'affiche 1 s à l'ouverture à froid ; il enchaîne avec celui d'Android, généré depuis le manifeste. Réglages › Affichage : thème (Système, Clair, Sombre), écran toujours allumé, écran de démarrage et lueurs de fées, chacun mémorisé, et taille du texte (normal, grand 115 %, très grand 130 %). Réglages › Sauvegarde : rappel d'export (coupable, tous les 25, 50 ou 100 cases), date du dernier export JSON en heure de Paris, et « Forcer la mise à jour » (vide le cache hors ligne et recharge, la progression n'est pas touchée). Réglages › À propos : « Copier les infos » (version, état hors ligne, thème, taille du texte) et la liste des guides consultés.

- **Page** : `index.html`, la version affichée dans Réglages › À propos est le commit court et la date du build, injectés au déploiement. En ligne sur https://antoniman31.github.io/Guide_ZOOTR/ (GitHub Pages, déployé par `pages.yml` après une CI verte sur `main`).
- **Contenu** : 418 éléments dans 27 catégories ; la progression et les notes restent dans le navigateur de l'appareil (export/import JSON ou code de sauvegarde dans Réglages).
- **Sources** : Puissance Zelda et Zeldacentral FR, plus quelques guides tiers ; les fiches douteuses sont marquées « À vérifier ».
- **Anciennes versions** : `versions/` (v3.0 à v5.1), pour mémoire.
- **Non testé** sur appareil réel (Galaxy S26 Ultra, PC Windows).
