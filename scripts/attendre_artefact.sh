#!/usr/bin/env bash
# Attend que l'artefact « github-pages » de ce run soit listé par l'API avant de lancer deploy-pages.
# Pourquoi : le 01/12/2026, deploy-pages a cherché l'artefact moins d'une seconde après sa création et l'API ne le listait pas
# encore (« No artifacts named github-pages were found »), alors qu'il existait. Deux déploiements ont échoué de suite.
# Cette étape ne fait JAMAIS échouer le déploiement : si l'artefact reste invisible, elle le dit et laisse deploy-pages essayer.
# La borne par défaut (12 essais, 5 s d'écart) est un choix, pas une mesure : on n'a pas mesuré la durée de la propagation.
# Variables : DEPOT (propriétaire/dépôt), RUN_ID ; facultatives : TENTATIVES, PAUSE (secondes, 0 pour les tests).
set -u
depot="${DEPOT:?DEPOT manquant}"
run="${RUN_ID:?RUN_ID manquant}"
tentatives="${TENTATIVES:-12}"
pause="${PAUSE:-5}"
for i in $(seq 1 "$tentatives"); do
  # Une erreur de l'API (réseau, droits) compte comme « pas encore listé », jamais comme un échec de l'étape.
  n=$(gh api "repos/$depot/actions/runs/$run/artifacts" --jq '[.artifacts[] | select(.name == "github-pages")] | length' 2>/dev/null || echo 0)
  if [ "${n:-0}" -ge 1 ] 2>/dev/null; then
    echo "Artefact github-pages listé après $i essai(s)."
    exit 0
  fi
  sleep "$pause"
done
echo "::warning::Artefact github-pages toujours absent de la liste après $tentatives essais ; deploy-pages va l'essayer quand même."
exit 0
