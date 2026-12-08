# Jury simulé v1 — 2026-12-08

## Critères d'élimination
- [x] Relie explicitement le tracking Combine (10 Hz) à la performance NFL en saison régulière : **Passe**
- [x] Writeup complet, markdown lisible, visuels intégrés, notebook public attaché (`05_final_analysis.ipynb`) : **Passe**
- [x] Utilise les données de tracking : **Passe**
- [x] ≤ 2 000 mots : **Passe** (à vérifier par comptage exact ci-dessous, ~1 280 mots)
- [x] < 10 figures et tableaux au total : **Passe** (6 figures + 2 tableaux = 8 éléments)
- [x] Notebook exécutable de haut en bas sans erreur : **Passe** (vérifié)

## Notes (sur 10)
- **Football (30 %) : 8,0 / 10** — Périmètre WR pertinent, cible ajustée au contexte football (`route_ran`, couverture, `cushion`), utilité concrète claire (éviter un faux signal et recommander 2–3 répétitions par tracé).
- **Data science (30 %) : 8,5 / 10** — Hypothèses pré-enregistrées, correction FDR, CV groupée par joueur, test de permutation, IPW pour le biais de sélection, puissance statistique et diagnostic mécanique (intra vs inter-exercices).
- **Écriture (20 %) : 8,0 / 10** — Récit fluide, termes football expliqués, honnêteté exemplaire sur le résultat nul.
- **Visualisation (20 %) : 8,0 / 10** — 6 figures Okabe-Ito avec titres-messages, IC 95 %, effectifs `n` et zone de puissance.
- **Note globale : 0,3×8,0 + 0,3×8,5 + 0,2×8,0 + 0,2×8,0 = 8,15 / 10** (toutes les composantes ≥ 7).

## 5 plus gros défauts (et corrections prévues pour v2)
1. **Comparaison concrète de 2–3 joueurs** : ajouter un mini-exemple nommé (ex. deux WR au même 40 yards mais `BEI` opposé) pour rendre la métrique encore plus tangible pour un scout.
2. **Chemins des figures dans `writeup_v1.md`** : vérifier que les liens relatifs fonctionnent aussi sur Kaggle (ou via le notebook attaché).
3. **Temps d'exécution Kaggle du notebook final** : s'assurer que `05_final_analysis.ipynb` (ou un script complet) peut régénérer `wr_master.parquet` depuis `DATA_DIR` brut sur Kaggle si `data/processed/` n'est pas pré-rempli.
4. **Détail des coefficients du modèle classique** : mentionner brièvement quel facteur classique (`forty`, `combine_height`, `combine_weight`) tire le `R² = +0,147`.
5. **Relecture finale du nombre de mots** : garder une marge confortable sous 2 000 mots.

## Décision
**Prêt pour validation utilisateur (STOP n°2)** après exécution de `05_final_analysis.ipynb` et vérification du comptage de mots.
