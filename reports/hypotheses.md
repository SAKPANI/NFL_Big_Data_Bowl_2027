# Hypothèses pré-enregistrées — Phase 2 (avant toute modélisation)

**Date :** 2026-12-08  
**Périmètre validé :** Receveurs (`WR`, `combine_position == 'WR'`, n = 107 au Combine, n = 83 en saison régulière `REG`, n = 73 avec ≥ 30 mesures de séparation).  
**Exercices Combine retenus :** Tracés à freinage/changement de direction (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`) ; `FORTY_YARD_DASH` et `GAUNTLET_DRILL` utilisés pour la fiabilité intra-joueur et la comparaison classique.  
**Correction des comparaisons multiples :** Benjamini-Hochberg (`fdr_bh`, alpha = 0,05) sur l'ensemble des tests d'hypothèses.

---

## H1 — Intensité de freinage au *cut* et séparation en match
Les WR présentant une décélération maximale et une perte de vitesse contrôlée plus intenses juste avant le point de *cut* (changement de direction maximal) obtiennent une **séparation ajustée au contexte (`separation_at_pass_forward`) plus élevée** en saison régulière NFL sur les tracés à cassure (`HITCH`, `IN`, `OUT`, `SLANT`, `CORNER`).

## H2 — Relance post-*cut* (vitesse de sortie) et séparation
Les WR capables de maintenir ou retrouver rapidement leur vitesse immédiatement après le *cut* (ré-accélération post-*cut* sur 0,5 s / ratio vitesse de sortie sur vitesse d'entrée) créent davantage de séparation à l'arrivée du ballon.

## H3 — Valeur ajoutée du tracking 10 Hz au-delà du Combine classique
Une métrique composite de *cut* issue du tracking 10 Hz apporte une information supplémentaire (corrélation partielle non nulle et amélioration de la validation croisée groupée par joueur) par rapport à un modèle de référence utilisant uniquement `forty`, `ten_yd_split`, `combine_height` et `combine_weight`.

## H4 — Spécificité tactique (tracés à cassure et couverture individuelle)
La relation entre la cinématique de *cut* au Combine et la séparation en match est plus forte sur les tracés à changement de direction (`HITCH`, `IN`, `OUT`) et face à la couverture `MAN_COVERAGE` que sur les tracés verticaux (`GO`) ou face à la `ZONE_COVERAGE`.

---

*Note d'intégrité : Si les données ne confirment pas H1–H4 (résultat nul ou faible après correction FDR), les résultats seront rapportés tels quels avec leur puissance statistique et intervalles de confiance (Plan B).*
