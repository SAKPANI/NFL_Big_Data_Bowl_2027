# Journal de bord

## 2026-11-27
- Lecture obligatoire des fichiers consignes (CAHIER_DES_CHARGES, REGLES_AGENT, FAITS_COMPETITION, CONNAISSANCES_NFL, SKILLS_TECHNIQUES, PLAN_DE_TEMPS, JURY_SIMULE, README).
- Création du mémo agent (reports/memo_agent.md) et du journal (reports/journal.md).
- Récapitulatif mission, livrable, grille, 7 règles, contexte NFL/Combine, décisions initiales.
- Mise à jour du .gitignore pour ignorer les données brutes, dossiers et fichiers volumineux.
- Préparations de l'environnement Python et du requirements.txt prévues.
- Prochaine étape : vérifier le statut git, créer requirements.txt et commencer l'inventaire des fichiers de données (Phase 1).

## 2026-12-08 Phase 1 — Compréhension des données (STOP n°1)
- Fait : Inventaire des 9 fichiers (`nfl-big-data-bowl-2027/`), conversion en Parquet dans `data/processed/` (`combine_tracking`, `player_play`, `game_tracking_2023..2025`), vérification des clés, bornes physiques, appariement Combine ↔ NFL et création/exécution de `notebooks/01_data_understanding.ipynb`.
- Chiffres clés : 510 prospects au Combine (`players.csv`, `combine_results.csv`, `combine_tracking.parquet`) ; 497/510 (97,5 %) présents en match NFL (tous types) et **401/510 (78,6 %) en saison régulière (`REG`)**. Par poste avec volume minimal en `REG` : DB (74 avec ≥50 `cov`), DL (82 avec ≥50 `get_off`), WR (73 avec ≥30 `sep` / 69 avec ≥50 `routes`), OL (66 avec ≥100 `pass_block`), TE (23 avec ≥30 `sep`).
- Décisions prises seul + pourquoi : Utilisation de Python 3.12 (`.venv`) + DuckDB + Parquet par morceaux pour rester sous ~0,16 Go de RAM (contrainte 8 Go respectée). Filtrage obligatoire sur `entity_type == 'PLAYER'` dans `combine_tracking` et `season_type == 'REG'` pour la cible NFL.
- Problèmes / erreurs rencontrés + comment résolus : `combine_tracking` contient des lignes `BALL` (`s` jusqu'à 25,79 yd/s) mélangées aux joueurs ; `three_cone` (64,7 %) et `short_shuttle` (60,6 %) manquent souvent dans `combine_results.csv` ; quelques `s > 13` yd/s dans `game_tracking_2024/2025`. Résolu par filtrage explicite et documentation.
- À valider par le propriétaire : Choix du périmètre (Option A recommandée : **WR × `CURL_ROUTE_RIGHT` / `COMEBACK_ROUTE_RIGHT` / `DAGGER_ROUTE_LEFT` → séparation en match**, vs Option B DL, vs Option C OL).
- Prochaine étape : Phase 2 (nettoyage et EDA ciblée sur le périmètre validé).

## 2026-12-08 Phase 2 — Nettoyage et EDA ciblée (WR)
- Fait : Analyse ciblée du périmètre WR (`src/data/phase2_wr_eda.py` + `notebooks/02_eda.ipynb`), validation du lissage Savitzky-Golay (`fenetre=7, ordre=2`), analyse des tracés NFL `REG`, quantification du biais de sélection et rédaction de `reports/hypotheses.md` avant modélisation.
- Chiffres clés : 107 WR au Combine (103 `CURL_ROUTE_RIGHT`, 98 `COMEBACK_ROUTE_RIGHT`, 107 `DAGGER_ROUTE_LEFT`) ; Savitzky-Golay `win=7` donne corr(s)=0,9992 (MAE=0,058 yd/s) et corr(a)=0,9733 (MAE=0,368 yd/s²). Biais de sélection : 73 WR inclus (`sep >= 30`, pick moyen 118,0, 8 UDFA) vs 34 exclus (pick moyen 197,0, 22 UDFA).
- Décisions prises seul + pourquoi : Choix de `fenetre=7, ordre=2` pour Savitzky-Golay (meilleur compromis fidélité vitesse/accélération) et pré-enregistrement de 4 hypothèses (`H1–H4`) avec correction FDR.
- Problèmes / erreurs rencontrés + comment résolus : Chaînes `"NA"` dans `combine_results.csv` typées en `VARCHAR` par DuckDB → résolu avec `nullstr='NA'`.
- Prochaine étape : Phase 3 — Construction des métriques cinématiques de *cut* au Combine, évaluation de leur fiabilité intra-joueur et construction de la cible NFL ajustée au contexte + *empirical Bayes shrinkage*.

## 2026-12-08 Phase 3 — Feature Engineering (Métrique BEI & Cible NFL)
- Fait : Extraction cinématique sur 335 essais (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`) pour les 107 WR (`src/features/wr_cut_metrics.py`), contrôle de fiabilité intra-exercice et inter-exercices (`src/features/check_reliability.py`), construction de la métrique phare `BEI` (*Break Efficiency Index*) et de la cible `sep_adj` (saison `REG`, ajustée sur `route_ran`, `team_coverage_man_zone`, `cushion` + *shrinkage* `k=20`), et exécution de `notebooks/03_feature_engineering.ipynb`.
- Chiffres clés : 107 WR avec `BEI` ; 83 WR avec séparation en `REG` (73 avec ≥ 30 mesures, 71 avec ≥ 20 sur tracés à cassure). Fiabilité intra-exercice élevée (`FORTY_YARD_DASH` `v_max` r=0,898 ; `COMEBACK_ROUTE_RIGHT` `peak_decel` r=0,820, `v_max` r=0,814), mais faible corrélation inter-exercices (`peak_decel` r=0,000, `v_max` r=0,198 entre `CURL`, `COMEBACK` et `DAGGER`).
- Décisions prises seul + pourquoi : Conservation de la métrique composite `BEI = 0,5 * (peak_decel_z + reaccel_05_z)` agrégée sur les 3 exercices pré-enregistrés (pas de sélection a posteriori d'un seul exercice) et documentation explicite de la faible transférabilité inter-tracés au Combine.
- Problèmes / erreurs rencontrés + comment résolus : Aucun blocage ; le signal inter-exercices faible est un résultat scientifique majeur à rapporter honnêtement.
- Prochaine étape : Phase 4 — Tests des hypothèses `H1–H4` avec correction FDR, modélisation progressive (baseline naïve → Combine classique → + `BEI` → LightGBM), validation croisée groupée par joueur, bootstrap IC 95 %, test de permutation et analyse du biais de sélection (IPW + seuils).

## 2026-12-08 Phase 4 — Modélisation, validation et robustesse (Plan B appliqué)
- Fait : Exécution complète de `src/models/wr_modeling.py` et `notebooks/04_modeling.ipynb` : tests `H1–H4` avec correction FDR, validation croisée groupée par joueur (5×10), test de permutation (200 tirages), sensibilité aux seuils (`15, 30, 50`), pondération IPW et calcul de puissance statistique.
- Chiffres clés : Aucune hypothèse significative après FDR (`|r| <= 0,12`, `p_fdr >= 0,906`). En CV groupée (`n=73`), le modèle Combine classique (Ridge) atteint `R² = +0,147 ± 0,253` (`MAE = 0,138 yd`), contre `R² = +0,102 ± 0,241` avec `BEI` (`p_perm = 1,000`). Robustesse IPW : `r_ipw = +0,038`. Puissance 80 % pour `|r| >= 0,315`.
- Décisions prises seul + pourquoi : Application stricte du **Plan B** (`PLAN_DE_TEMPS.md`) : aucune recherche a posteriori d'un autre sous-groupe ou exercice ; présentation honnête du résultat nul et de son explication mécanique (faible consistance inter-tracés au Combine).
- Problèmes / erreurs rencontrés + comment résolus : `lib_lightgbm.dll` indisponible sous Windows sans VC++ Redistributable → remplacé par `HistGradientBoostingRegressor` (scikit-learn).
- Prochaine étape : Phase 5 — Génération des 6 figures finales (palette Okabe-Ito, haute résolution) dans `reports/figures/`, `notebooks/05_final_analysis.ipynb` et **Jury simulé v1**.

## 2026-12-08 Phase 5 & Phase 6 (pré-STOP n°2) — Figures finales, Writeup et Jury simulé v1
- Fait : Génération des 6 figures finales (palette Okabe-Ito, 300 DPI) dans `reports/figures/`, création de `notebooks/05_final_analysis.ipynb`, rédaction de `reports/writeup_v1.md` et exécution du Jury simulé v1 (`reports/jury_simule_v1.md`).
- Chiffres clés : Note Jury simulé v1 = **8,15 / 10** (Football 8,0 | Data science 8,5 | Écriture 8,0 | Visualisation 8,0). 6 figures + 2 tableaux = 8 éléments (< 10).
- À valider par le propriétaire (STOP n°2) : Validation du writeup, des 6 figures et du notebook avant de figer la version finale Kaggle.

## 2026-12-08 Correction LOT 1 — Cinématique (`reaccel_05` et `v_exit_05`)
- Fait : Correction de `compute_attempt_kinematics` dans `src/features/wr_cut_metrics.py` pour ancrer `reaccel_05` et `v_exit_05` sur la frame réelle du minimum de vitesse (`i_min`) plutôt que sur `i_cut`, avec garde `dt_post > 0` si `i_min` atteint la fin de trajectoire et suppression des variables inutilisées (`post_lo`, `v_at_cut`).
- Prochaine étape : Attente de validation utilisateur pour passer au LOT 2 (Méthodologie).

## 2026-12-10 Corrections LOT 2, LOT 3, LOT 4, LOT 5
- Fait : Application complète des lots 2 à 5 : `H4` étendu à `GO` et `ZONE_COVERAGE`, IC bootstrap sur `H3b`, z-score `BEI` *in-fold* sans fuite dans `wr_modeling.py`, puissance exacte de Fisher (`|r| >= 0,323`), IC 95 % sur la fiabilité (`check_reliability.py`), IPW enrichi (`draft_year`, `is_udfa`, `draft_round_imp`), régénération des 6 figures (`make_figures.py`), transformation de `notebooks/05_final_analysis.ipynb` en notebook 100 % autonome depuis `DATA_DIR` brut, et mise à jour de `writeup_v1.md` + `jury_simule_v2.md`.
- Prochaine étape : Exécution et vérification complète du notebook autonome `05_final_analysis.ipynb` et comptage final des mots avant validation utilisateur.

## 2026-12-10 Regroupement en notebook unique
- Fait : Regroupement de toutes les étapes (Phase 1 ouverture/inventaire, Phase 2 EDA/nettoyage/Savitzky-Golay/biais de sélection, Phase 3 cinématique `BEI`/fiabilité/`sep_adj`, Phase 4 tests `H1–H4`/CV sans fuite/IPW/puissance, Phase 5 les 6 figures finales, synthèse NFL) dans `notebooks/nfl_big_data_bowl_2027_complete.ipynb`, exécuté de bout en bout en 31 s (`MASTER NB OK`). Suppression des 5 anciens notebooks (`01` à `05`) à la demande du propriétaire.
