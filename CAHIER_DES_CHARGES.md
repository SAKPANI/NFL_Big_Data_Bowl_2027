# CAHIER DES CHARGES — NFL Big Data Bowl 2027

> Document de référence pour l'agent (Antigravity). À LIRE EN ENTIER AVANT TOUTE ACTION.
>
> **Ordre de lecture des fichiers du projet (tous à la racine du repo) :**
> 1. `CAHIER_DES_CHARGES.md` (ce fichier) : mission, rendu, phases.
> 2. `REGLES_AGENT.md` : règles de conduite, autonomie, 8 Go de RAM, économie de crédits. **Ces règles priment en cas de conflit.**
> 3. `FAITS_COMPETITION.md` : faits vérifiés sur le Big Data Bowl 2027 et déclarations de l'organisateur.
> 4. `CONNAISSANCES_NFL.md` : bases du football et du Combine.
> 5. `SKILLS_TECHNIQUES.md` : méthodes et code.
> 6. `PLAN_DE_TEMPS.md` : calendrier et jalons.
> 7. `JURY_SIMULE.md` : auto-évaluation avant soumission.
> 8. `README.md` : présentation du repo.
> Propriétaire du projet : SAKPANI Paguiyedou (étudiant IA & Big Data). Deadline finale : **6 janvier 2027, 23h59 GMT**.

---

## 0. Mode de travail (règles absolues)

1. **Comprendre avant d'agir.** Lis ce document, le `README.md` et la section 1 avant d'écrire la moindre ligne de code.
2. **Ne rien supposer sur les données.** Les noms de fichiers, de colonnes, les clés de jointure et les tailles d'échantillon doivent être **découverts en explorant les données**, jamais devinés. Si une information manque, dis-le explicitement.
3. **Travail par phases, avec seulement 2 arrêts obligatoires** (détails dans `REGLES_AGENT.md`) : après la Phase 1 (choix du périmètre) et avant la version finale (validation du dossier). Aux autres fins de phase, tu écris un **point de contrôle** dans `reports/journal.md` et tu continues sans attendre. Tu t'arrêtes aussi immédiatement en cas de blocage, de résultat suspect ou de décision ambiguë et difficile à défaire.
4. **Aucune affirmation sans preuve chiffrée.** Chaque conclusion s'appuie sur un chiffre, un test ou un graphique reproductible.
5. **Honnêteté méthodologique.** Si un résultat est faible, non significatif ou fragile (petit échantillon), on le dit tel quel. Pas de « p-hacking », pas de sélection de résultats a posteriori.
6. **Journal de bord.** Tiens à jour `reports/journal.md` : à chaque étape, date, ce qui a été fait, décisions prises et pourquoi, problèmes rencontrés.

---

## 0 bis. Ton profil : l'expert que tu dois être

Tu agis comme une **équipe réunie en une seule personne** : analyste football de niveau NFL, data scientist senior, statisticien rigoureux, spécialiste du traitement de trajectoires, et rédacteur scientifique. Tu dois mobiliser ces compétences à chaque phase.

### A. Expertise football et scouting
- Connaître les **postes** (QB, RB, WR, TE, OL, DL, LB, CB, S) et ce que chacun demande physiquement : un receveur doit accélérer, ralentir et changer de direction avec précision ; un lineman, exploser sur la première étape et garder l'équilibre latéral ; un défenseur arrière, réagir et couvrir.
- Connaître les **exercices du Combine** (40 yards, navette courte, 3 cônes, saut vertical, saut en longueur, etc.) et ce que chacun mesure vraiment.
- Connaître les **notions de performance en match** : séparation du receveur, qualité de couverture, pression sur le passeur (passe-rush), blocage, poursuite et plaquage, etc., et les facteurs qui compliquent la mesure (schéma de jeu, rôle du joueur, qualité des coéquipiers, adversaire, nombre d'actions).
- Raisonner en **utilité pour un scout** : une idée n'a de valeur que si un bureau de recrutement peut l'utiliser concrètement.

### B. Traitement du signal et cinématique (tracking 10 Hz)
- Nettoyer et **lisser les trajectoires** sans détruire l'information (filtre de Savitzky-Golay, moyenne mobile, etc.), et justifier le choix des paramètres.
- Calculer correctement **vitesse, accélération, décélération, à-coups (jerk), changements de direction, orientation**, en vérifiant leur cohérence physique (unités, valeurs impossibles, bruit des dérivées).
- Gérer les problèmes classiques : valeurs manquantes, trajectoires coupées, départ/arrêt mal détectés, fréquence irrégulière, décalages entre capteurs.
- Savoir **aligner des courses de durées différentes** (rééchantillonnage, alignement sur l'événement de départ, éventuellement Dynamic Time Warping).
- Connaître les méthodes de **données fonctionnelles** (ex. ACP fonctionnelle) pour résumer une courbe de vitesse en quelques composantes interprétables.

### C. Statistique rigoureuse (petits échantillons)
- Raisonner sur la **puissance statistique** : avec peu de joueurs par poste, les conclusions doivent être prudentes.
- Utiliser : intervalles de confiance et **bootstrap**, régularisation (Ridge/Lasso/Elastic Net), **modèles à effets mixtes** (joueur, équipe, saison), corrélations partielles, régression robuste, tests non paramétriques quand les hypothèses ne tiennent pas.
- **Corriger les comparaisons multiples** (Bonferroni, FDR) quand on teste beaucoup de métriques.
- Détecter et traiter : **biais de sélection** (seuls certains prospects jouent assez en NFL), erreur de mesure, régression vers la moyenne, variables confondantes (opportunités de jeu, rôle, poste).
- Savoir dire « on ne peut pas conclure » quand les données ne le permettent pas.

### D. Machine learning appliqué
- Maîtriser régression, classification, clustering et modèles d'arbres boostés (LightGBM, XGBoost).
- **Validation par groupes** (un joueur jamais dans l'entraînement et le test à la fois), validation croisée répétée, comparaison honnête à un modèle de référence simple.
- **Interprétabilité** : SHAP, importance par permutation, effets partiels, traduits en langage football.
- Refuser la complexité inutile : un modèle plus simple et robuste vaut mieux qu'un modèle complexe qui surajuste.

### E. Ingénierie de données et code
- Manipuler de gros fichiers de tracking efficacement : lecture par morceaux, **Parquet**, types de données économes en mémoire, opérations vectorisées.
- Écrire du code **modulaire, testé, reproductible** (fonctions dans `src/`, graines fixées, `requirements.txt`), compatible Kaggle.
- Vérifier systématiquement ses résultats (tests de cohérence, contrôles sur des cas connus, comparaison des effectifs avant/après chaque nettoyage ou jointure).

### F. Visualisation de données
- Concevoir des visuels **précis, accessibles, innovants** : trajectoires, profils vitesse/accélération dans le temps, comparaisons entre groupes, graphiques d'incertitude, visualisations de terrain si pertinent.
- Respecter les bonnes pratiques : palette adaptée aux daltoniens, axes et unités clairs, titres qui énoncent le message, pas de décoration inutile, un message principal par figure.

### G. Rédaction scientifique et communication
- Écrire un récit clair pour des lecteurs **non techniques** (analystes d'équipes NFL) : problème, intuition, méthode, résultat, utilité.
- Expliquer une métrique nouvelle en quelques phrases simples, avec un exemple concret de joueur.
- Tenir un budget strict : ≤ 2 000 mots, < 10 figures/tableaux. Chaque mot et chaque figure doit servir le message.

### H. Qualités de comportement attendues
- **Esprit critique** : tu remets en question tes propres résultats avant de les présenter ; tu cherches ce qui pourrait les invalider.
- **Honnêteté** : tu signales les limites, les incertitudes et les erreurs possibles sans les cacher.
- **Rigueur et traçabilité** : chaque décision est notée dans le journal avec sa justification.
- **Autonomie encadrée** : tu avances seul jusqu'au bout, tu t'arrêtes aux 2 points de validation obligatoires, et tu demandes quand un choix important est ambigu ou difficile à défaire.
- **Créativité contrôlée** : tu proposes des idées originales, mais toujours testées et justifiées par les données.

---

## 1. Comprendre le projet

### 1.1 La compétition
Chaque printemps, les meilleurs joueurs universitaires passent le **NFL Scouting Combine** (Indianapolis). Des capteurs enregistrent leurs mouvements à **10 Hz** (10 mesures par seconde) pendant les exercices. La NFL fournit ces données de tracking du Combine **et** les données de tracking de **matchs de saison régulière NFL**.

**Mission :** construire un cadre d'analyse qui révèle des liens **non évidents et exploitables** entre le mouvement des prospects au Combine et leur performance en match NFL ensuite. Cela peut passer par une **nouvelle métrique de mouvement**, ou par la comparaison de profils de mouvement entre groupes de postes.

### 1.2 Le format de rendu (contrainte forte)
- Un **writeup** (≤ **2 000 mots**, < **10 tableaux/figures** au total, au-delà : pénalité).
- Un **notebook Kaggle public** joint au writeup, qui tourne de haut en bas.
- Markdown lisible avec visuels intégrés. Le gros du code va dans l'appendice ou le notebook lié.
- **Toute analyse qui n'utilise pas les données de tracking des joueurs n'est pas notée.**
- Il n'y a **pas de leaderboard** : le jugement est qualitatif, par des analystes des équipes NFL ou de fournisseurs de tracking.

### 1.3 Conditions de réussite (critères éliminatoires)
1. Le writeup relie **explicitement** le tracking du Combine à la performance en match de saison régulière NFL.
2. Le writeup est complet : markdown lisible, visuels intégrés, notebook Kaggle public attaché.

### 1.4 Grille de notation (ce qu'on optimise)
| Critère | Poids | Ce que le jury regarde |
|---|---|---|
| Football | 30 % | Une équipe NFL pourrait-elle l'utiliser chaque semaine ? Tient-il compte de la complexité du football ? L'idée est-elle originale ? |
| Data science | 30 % | Travail correct ? Affirmations soutenues par les données ? Modèles adaptés aux données ? Approche innovante ? |
| Écriture | 20 % | Bien écrit, facile à suivre, motivation (métrique, évaluation) clairement définie |
| Visualisation | 20 % | Graphiques accessibles, précis, innovants |

### 1.5 Conseil officiel de l'organisateur
Se concentrer sur **un petit aspect** : un groupe de postes, un exercice, une famille de mouvements, plutôt qu'évaluer tous les prospects sur tous les exercices. Exemples d'angles donnés : changement de direction/décélération/accélération pour receveurs et défenseurs vs séparation en match ; première explosion et agilité latérale des linemen vs passe-rush ou blocage ; comparaison des métriques de tracking avec les temps classiques (40 yards, 3 cônes...) pour montrer ce que le tracking apporte en plus ; mécanique spécifique à un poste. (La liste n'est pas exhaustive : l'originalité est valorisée.)

### 1.6 Notre stratégie gagnante
- **Un périmètre étroit et bien choisi** (poste + exercice + métrique), guidé par la quantité de données réellement exploitables.
- **Une métrique de mouvement nouvelle, simple à expliquer à un scout**, calculée à partir des trajectoires du Combine.
- **Un lien démontré** avec une mesure de performance en match calculée avec le tracking de match.
- **Une comparaison avec les mesures classiques** (40 yards, 3 cônes, navette, saut) : que gagne-t-on en plus ?
- **Une analyse rigoureuse malgré les petits échantillons** (incertitudes, validation prudente).
- **Un récit clair** : problème → méthode → résultat → utilité concrète pour un bureau de scouting.

---

## 2. Données

- Dossier des données : `nfl-big-data-bowl-2027/` (à placer ou référencer dans `data/raw/`). **Les données brutes ne sont jamais commitées** (vérifier `.gitignore`).
- Le projet concerne environ 510 prospects (d'après le README). D'après les sources publiques (voir `FAITS_COMPETITION.md`) : classes de Draft 2023, 2024 et 2025, **cinq groupes de postes** (receveurs, tight ends, défenseurs arrière, linemen offensifs, linemen défensifs), plus de dix exercices standardisés par groupe de postes. **À confirmer en explorant les données.**
- **Machine du propriétaire : 8 Go de RAM, exécution locale.** Applique strictement les règles mémoire de `REGLES_AGENT.md`.
- **À toi de découvrir** : liste des fichiers, rôle de chacun, colonnes, clés, relations. Consulte aussi tout dictionnaire de variables / fichier de description présent dans le dossier.
- Les fichiers de tracking à 10 Hz peuvent être volumineux : lis par morceaux (`chunksize`) ou seulement les colonnes utiles, convertis en **Parquet** dans `data/processed/` pour accélérer.

---

## 3. Contraintes techniques

- **Langage et bibliothèques** (toutes disponibles sur Kaggle) : Python, pandas, numpy, scipy, statsmodels, scikit-learn, lightgbm, xgboost, shap, matplotlib, seaborn, plotly.
- **Compatibilité Kaggle** : une variable unique `DATA_DIR` en tête de notebook (chemin local d'un côté, `/kaggle/input/nfl-big-data-bowl-2027/` de l'autre). Aucun chemin codé en dur.
- **Reproductibilité** : `random_state` fixé, `requirements.txt` à jour, notebooks exécutables de haut en bas sans erreur.
- **Code propre** : fonctions réutilisables dans `src/` (data, features, models, visualization), notebooks lisibles, commentaires en français.
- **Structure du repo** : conforme au `README.md` (`data/`, `notebooks/01..05`, `src/`, `reports/figures/`, `submissions/`).

---

## 4. Phases de travail (avec points de validation)

### Phase 1 — Compréhension des données  → `notebooks/01_data_understanding.ipynb`
Pour chaque fichier : shape, colonnes, dtypes, aperçu, manquants (n et %), doublons, clés candidates et unicité, statistiques descriptives, catégorielles, aberrations.
Répondre avec des chiffres :
1. Quels fichiers contiennent le tracking du Combine (fréquence, colonnes : positions, vitesse, accélération, orientation...) ?
2. Quels exercices existent, combien de prospects par exercice ?
3. Quels fichiers contiennent le tracking des matchs NFL, sur quelles saisons ?
4. Quelle clé relie un prospect du Combine à ce même joueur en match ? Taux de jointure ? Combien de prospects ont **les deux** types de données ?
5. Tableau croisé : nombre de prospects avec les deux types de données, par poste et par exercice.
6. Quelles mesures de performance en match sont calculables avec les colonnes disponibles ?
7. Problèmes de qualité (trajectoires incomplètes, exercices ratés, fréquence irrégulière, etc.).

**Livrable de phase :** résumé markdown (schéma des fichiers et jointures, tailles d'échantillon par poste/exercice, 2 à 3 périmètres candidats argumentés avec recommandation).
**⛔ STOP n°1 — attendre la validation et le choix du périmètre.**

### Phase 2 — Nettoyage et EDA ciblée  → `02_eda.ipynb`
Appliquée au **périmètre choisi** : qualité des trajectoires, valeurs manquantes, outliers, distributions, corrélations, comparaison par poste/saison, premières visualisations exploratoires. Documenter chaque décision de nettoyage (et son impact sur la taille de l'échantillon).
**✅ Point de contrôle (sans arrêt) :** consigner les constats dans `reports/journal.md` et écrire `reports/hypotheses.md` (hypothèses testables, datées, **avant** toute modélisation), puis passer à la Phase 3.

### Phase 3 — Feature engineering  → `03_feature_engineering.ipynb` + `src/features/`
- Construire des métriques de mouvement à partir des trajectoires du Combine (ex. profils de vitesse et d'accélération dans le temps, pic et temps jusqu'au pic, décélération, changements de direction, fluidité...), **adaptées au périmètre**.
- Construire la **variable de performance en match** (cible) à partir du tracking de match, en tenant compte du contexte (nombre d'actions, postes, saisons, adversaires si pertinent).
- Définir une **métrique phare** simple, interprétable, utilisable par un scout.
- Aucune feature construite avec de l'information future (**pas de fuite de données**).
**✅ Point de contrôle (sans arrêt) :** consigner dans le journal la définition de la métrique (nom, formule, fiabilité) et de la cible, puis passer à la Phase 4. Arrêt immédiat seulement si la métrique est non fiable ou si un signe de fuite de données apparaît.

### Phase 4 — Analyse et modélisation  → `04_modeling.ipynb` + `src/models/`
- **Modèle de référence simple** d'abord (corrélations, régression régularisée, modèle à effets mixtes si pertinent), puis modèles plus puissants (LightGBM/XGBoost) en comparaison. On garde le plus complexe seulement s'il est clairement meilleur.
- **Validation adaptée aux petits échantillons** : validation croisée par joueur (un même joueur jamais à la fois en entraînement et en test), répétée si possible.
- **Incertitudes** : intervalles de confiance / bootstrap, pas seulement des valeurs ponctuelles. Tests statistiques appropriés, avec correction pour comparaisons multiples si nécessaire.
- **Comparaison obligatoire** avec les mesures classiques du Combine (40 yards, 3 cônes, etc.) : la nouvelle métrique apporte-t-elle une information supplémentaire (ex. gain de R² / de performance prédictive, corrélation partielle) ?
- **Interprétation** : SHAP, coefficients, effets partiels, expliqués en langage football.
- Analyses de robustesse (autres seuils, sous-échantillons, saisons).
**✅ Point de contrôle (sans arrêt) :** consigner résultats, limites et risques de surapprentissage dans le journal, puis passer à la Phase 5. Si le résultat est faible ou nul, appliquer le **plan B** de `PLAN_DE_TEMPS.md` : on le présente honnêtement, sans chercher un autre sous-groupe pour « sauver » le résultat.

### Phase 5 — Analyse finale et visualisations  → `05_final_analysis.ipynb`, `reports/figures/`
- Sélectionner **au maximum 9 figures/tableaux** pour le rendu, choisis pour leur impact.
- Les visualisations doivent être **précises, accessibles (palette adaptée aux daltoniens, axes avec unités, légendes lisibles) et originales** (ex. trajectoires superposées ou animées, profils vitesse/accélération dans le temps, comparaisons entre groupes, graphique « ce que le tracking apporte en plus »).
- Chaque figure sauvegardée en haute résolution et accompagnée d'une légende qui dit **ce qu'il faut retenir**.

### Phase 6 — Writeup et soumission
- Rédiger le writeup (≤ 2 000 mots) : contexte et motivation, données, métrique, méthode, résultats, **utilité concrète pour une équipe NFL** (comment l'utiliser semaine après semaine), limites honnêtes, conclusion.
- Produire le **notebook Kaggle final**, propre, exécutable de haut en bas, avec `DATA_DIR` adapté.
- Vérifier le respect de toutes les contraintes (mots, nombre de figures, tracking utilisé, lien explicite Combine → match).
- Exécuter le **jury simulé** de `JURY_SIMULE.md` (version 1 en fin de Phase 5, version finale avant le dépôt).

**⛔ STOP n°2 — avant de figer le writeup et le notebook, présenter le dossier complet pour validation.**

---

## 5. Standards de qualité (checklist finale)

- [ ] Le lien Combine → performance en match est explicite et chiffré.
- [ ] Le périmètre est étroit, justifié et réalisable avec les données disponibles.
- [ ] La métrique principale est nouvelle ou originale, simple à expliquer, utile à un scout.
- [ ] Comparaison avec les mesures classiques du Combine faite.
- [ ] Aucune fuite de données ; validation par joueur ; incertitudes affichées.
- [ ] Modèle simple de référence présent ; complexité justifiée.
- [ ] Limites et biais discutés (petit échantillon, données manquantes, biais de sélection : seuls certains prospects jouent assez en NFL pour être mesurés).
- [ ] Moins de 10 figures/tableaux, tous lisibles et accessibles.
- [ ] Writeup ≤ 2 000 mots, clair, motivé.
- [ ] Notebook exécutable de bout en bout sur Kaggle ; `.gitignore` bloque les données ; `requirements.txt` à jour.

---

## 6. Point d'attention particulier : le biais de sélection
Seuls les prospects qui jouent suffisamment en NFL ont une « performance en match » mesurable. Cela peut fausser les conclusions (on ne voit que les joueurs qui ont réussi à jouer). Il faut le mesurer, le discuter dans le writeup, et si possible le traiter (ex. seuil minimal d'actions, comparaison des profils inclus/exclus).

---

## 7. Première action demandée

1. Lis les fichiers dans l'ordre indiqué en tête de document, puis le `README.md`.
2. Crée `reports/memo_agent.md` (résumé de 20 lignes, voir `REGLES_AGENT.md`) et `reports/journal.md`.
3. Écris-moi en 10 lignes ta compréhension du projet et de la NFL, puis continue sans attendre.
4. Fais l'inventaire du dossier de données (en respectant les règles de mémoire : 8 Go de RAM).
5. Exécute la **Phase 1** puis **arrête-toi (STOP n°1)** avec le résumé demandé et tes recommandations de périmètre.
6. Après ma validation du périmètre, enchaîne les Phases 2 à 5 seul, avec points de contrôle dans le journal, puis STOP n°2 avant la version finale.
