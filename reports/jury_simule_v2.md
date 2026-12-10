# Jury simulé v2 (post-audit) — 2026-12-10

## Critères d'élimination
- [x] Relie explicitement le tracking Combine (10 Hz) à la performance NFL en saison régulière : **Passe**
- [x] Writeup complet, markdown lisible, visuels intégrés, notebook public attaché (`05_final_analysis.ipynb`, 100 % autonome) : **Passe**
- [x] Utilise les données de tracking : **Passe**
- [x] ≤ 2 000 mots : **Passe** (comptage exact vérifié après édition)
- [x] < 10 figures et tableaux au total : **Passe** (6 figures + 2 tableaux = 8 éléments)
- [x] Notebook exécutable de haut en bas sans erreur depuis `DATA_DIR` brut : **Passe**

## Notes (sur 10)
- **Football (30 %) : 8,5 / 10** — Périmètre WR pertinent, cible ajustée au contexte (`route_ran`, couverture, `cushion`), comparaison `H4` complète (`cut`, `GO`, `MAN`, `ZONE`), utilité concrète claire.
- **Data science (30 %) : 9,0 / 10** — Cinématique corrigée sur `i_min`, zéro fuite en CV (`BEI` z-scoré *in-fold*), FDR sur les 9 tests, IC bootstrap sur `H3b`, puissance exacte de Fisher (`|r| ≥ 0,323`), IPW enrichi (`draft_year`, `UDFA`, `draft_round`).
- **Écriture (20 %) : 8,5 / 10** — Récit rigoureux, distinction explicite entre absence de preuve (erreur de mesure) et preuve d'absence biologique.
- **Visualisation (20 %) : 8,0 / 10** — 6 figures Okabe-Ito 300 DPI avec titres-messages, IC 95 %, effectifs `n` et zone de puissance.
- **Note globale : 0,3×8,5 + 0,3×9,0 + 0,2×8,5 + 0,2×8,0 = 8,55 / 10**.

## Décision
Toutes les corrections indispensables de l'audit ont été appliquées et vérifiées. Prêt pour présentation finale (STOP n°2).
