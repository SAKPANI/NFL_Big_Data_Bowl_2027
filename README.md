# 🏈 NFL Big Data Bowl 2027

> **Data Science · Sports Analytics · 10 Hz Player Tracking · NFL Scouting Combine**

Projet réalisé dans le cadre du **NFL Big Data Bowl 2027** (Kaggle), visant à relier les mouvements des prospects mesurés par les capteurs **10 Hz** du *NFL Scouting Combine* (classes de Draft 2023–2025) à leur performance en match de saison régulière NFL (`REG`).

---

## 🎯 Périmètre & Question centrale

**Le freinage au Combine (10 Hz) prédit-il la séparation des receveurs (`WR`) en NFL ?**

- **Population :** 510 prospects au Combine → **107 WR** → **83** présents en saison régulière (`REG`) → **73 WR** avec ≥ 30 mesures valides de `separation_at_pass_forward`.
- **Métrique proposée :** **Break Efficiency Index (`BEI`)**, moyenne standardisée de la décélération maximale autour du *cut* (`peak_decel`) et de la ré-accélération post-minimum sur 0,5 s (`reaccel_05`), lissées par filtre de **Savitzky-Golay** (`window=7, poly=2`) sur trois tracés standardisés (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`).
- **Cible NFL :** `sep_adj` — résidu de `separation_at_pass_forward` ajusté au contexte (`route_ran`, `team_coverage_man_zone`, `cushion`) avec **retrait empirique de Bayes (*Empirical Bayes shrinkage*, `k = 20`)**.

---

## 📁 Structure du repository

```text
NFL_Big_Data_Bowl_2027/
│
├── notebooks/
│   └── nfl_big_data_bowl_2027_complete.ipynb   # Notebook unique complet & autonome (anglais, prêt Kaggle)
│
├── outputs/                                    # 7 figures finales (300 DPI, palette Okabe-Ito)
│   ├── fig0_bei_pipeline.png
│   ├── fig1_survivorship_bias.png
│   ├── fig2_cut_trajectories.png
│   ├── fig3_drill_reliability.png
│   ├── fig4_bei_vs_separation.png
│   ├── fig5_model_comparison.png
│   └── fig6_robustness_power.png
│
├── reports/
│   ├── writeup_nfl_2027.md                     # Writeup officiel Kaggle en anglais (1 745 mots, 9 visuels)
│   ├── writeup_v1.md                           # Version de travail en français
│   └── journal.md                              # Journal de bord méthodologique
│
├── consiges/                                   # Documents de cadrage et méthodologie
├── requirements.txt
├── .gitignore                                  # Bloque nfl-big-data-bowl-2027/, data/, *.parquet, *.csv, .venv/
└── README.md
```

---

## 🧪 Livrables principaux

| Fichier | Rôle |
|---|---|
| [nfl_big_data_bowl_2027_complete.ipynb](notebooks/nfl_big_data_bowl_2027_complete.ipynb) | Notebook unique exécutable de bout en bout (local & Kaggle via `DATA_DIR`), de l'inventaire des 9 CSV bruts jusqu'aux 7 figures finales. |
| [writeup_nfl_2027.md](reports/writeup_nfl_2027.md) | Rapport final en anglais (**1 745 mots** ≤ 2 000, **7 figures + 2 tableaux = 9 visuels** < 10). |

---

## 🛠️ Technologies & Rigueur méthodologique

- **Langage & Outils :** Python 3.12, DuckDB (requêtes économes en mémoire < 8 Go RAM), Pandas, NumPy, SciPy (`savgol_filter`), Statsmodels (`multipletests` FDR), Scikit-learn (`GroupKFold`, `RidgeCV`, `HistGradientBoostingRegressor`, `LogisticRegression`), Matplotlib (palette Okabe-Ito).
- **Zéro fuite de données :** standardisation z-score du `BEI` apprise **strictement *in-fold*** dans chaque pli de validation croisée groupée par joueur (`5 × 10 GroupKFold`).
- **Correction des comparaisons multiples :** Benjamini-Hochberg (`fdr_bh`, `α = 0,05`) sur les 9 tests pré-enregistrés (`H1–H4`).
- **Biais de sélection :** pondération inverse de probabilité d'inclusion (**IPW enrichi** incluant `draft_year`, statut `UDFA` et `draft_round`).

---

## 📌 Résultats clés

1. **Fiabilité intra-exercice vs inter-exercices :** la cinématique 10 Hz est reproductible sur un *même* exercice répété (`FORTY_YARD_DASH` `v_max` : `r = 0,898` ; `COMEBACK_ROUTE_RIGHT` `peak_decel` : `r = 0,820`, `n = 12`), mais s'effondre entre tracés différents (`peak_decel` : `r = 0,000` ; `reaccel_05` : `r = 0,014`).
2. **Lien Combine → NFL (résultat nul rigoureux) :** aucune des 9 hypothèses `H1–H4` n'est significative après correction FDR (`H3a` : `r = +0,021`, IC 95 % `[-0,277, +0,284]`, `p_FDR = 0,969`).
3. **Comparaison au Combine classique :** en validation croisée groupée par joueur (`n = 73`), le modèle classique (`taille`, `poids`, `forty`, `ten_yd_split` avec Ridge) atteint **`R² = +0,147 ± 0,253`** (`MAE = 0,138 yd`), tandis que l'ajout du `BEI` *in-fold* n'apporte aucun gain (`R² = +0,084`, `MAE = 0,143 yd`).
4. **Robustesse & Puissance :** résultat inchangé après correction IPW (`r_ipw = -0,036`) et à tous les seuils de volume ; puissance statistique de 80 % (transformation de Fisher) pour détecter `|r| ≥ 0,323`.
5. **Recommandation NFL :** ne pas évaluer le freinage d'un WR sur une répétition isolée au Combine ; exiger **2 à 3 répétitions** d'un même tracé standardisé, et utiliser les capteurs 10 Hz à l'entraînement pour suivre la régularité mécanique intra-joueur.

---

## 🚧 État du projet

**Statut : ✅ Prêt pour soumission Kaggle**

- [x] Compréhension des données, nettoyage & EDA ciblée (`WR`)
- [x] Feature engineering (`BEI`) & cible NFL (`sep_adj` + *shrinkage* `k=20`)
- [x] Modélisation sans fuite (`GroupKFold`), tests FDR, IPW & puissance
- [x] Regroupement en notebook unique autonome en anglais (`nfl_big_data_bowl_2027_complete.ipynb`)
- [x] 7 figures finales (`outputs/fig0..fig6`) & Writeup officiel (`reports/writeup_nfl_2027.md`, 1 745 mots)
- [ ] Dépôt final sur Kaggle (avant le **6 janvier 2027 à 23h59 UTC**)

---

## 👤 Auteur

**SAKPANI Paguiyedou** — Étudiant en **Intelligence Artificielle & Big Data** (GitHub : `SAKPANI`)

---

## ⚠️ Données

Les données de la compétition appartiennent à la NFL / Kaggle et ne sont pas versionnées dans ce repository (`.gitignore` configuré).
