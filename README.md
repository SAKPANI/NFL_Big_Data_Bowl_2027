# 🏈 NFL Big Data Bowl 2027

> **Data Science · Machine Learning · Sports Analytics · Player Tracking**

Projet personnel réalisé dans le cadre du **NFL Big Data Bowl 2027**, une compétition de data science visant à découvrir des relations non évidentes entre les données de suivi des joueurs et la performance en match de saison régulière NFL.

---

## 🎯 Objectif du projet

L'objectif de ce projet est d'explorer et d'analyser les données de la compétition afin d'identifier des **patterns, relations et facteurs mesurables** permettant de mieux comprendre la performance des joueurs et les situations de jeu.

Le projet suivra une démarche complète de Data Science :

**Données → Exploration → Nettoyage → Analyse → Feature Engineering → Modélisation / Analyse statistique → Évaluation → Visualisation → Conclusions**

> ⚠️ Les hypothèses et conclusions seront ajoutées progressivement au fur et à mesure de l'analyse des données.

---

## 📊 Dataset

Le dataset fourni par la compétition contient notamment des informations issues de :

* 📍 **Player Tracking**
* 🏃 **Mouvements et déplacements des joueurs**
* ⚡ **Métriques physiques**
* 🏈 **Performances en match**
* 📅 **Données provenant de plusieurs saisons**
* 📈 **Résultats et métriques de performance**

Le dataset comprend les données de **510 prospects** ainsi que différentes mesures permettant d'étudier leurs caractéristiques physiques et leurs performances.

Les données originales ne sont pas versionnées dans ce repository.

---

## 🔬 Méthodologie

### 1. Compréhension des données

* Identification des différents fichiers
* Analyse du dictionnaire des variables
* Compréhension des relations entre les tables
* Identification des clés et identifiants
* Analyse des types de données
* Vérification de la qualité des données

### 2. Exploratory Data Analysis — EDA

Analyse approfondie des données :

* Statistiques descriptives
* Valeurs manquantes
* Doublons
* Distributions
* Outliers
* Corrélations
* Analyse par joueur
* Analyse par position
* Analyse par saison
* Analyse des performances

### 3. Feature Engineering

Création de variables pertinentes à partir des données brutes.

Exemples possibles :

* métriques de vitesse
* accélération / décélération
* distance parcourue
* changements de direction
* métriques relatives à la morphologie
* indicateurs de performance
* agrégations temporelles
* statistiques par joueur

Les features finales seront définies après compréhension complète du dataset.

### 4. Analyse / Modélisation

Selon les résultats de l'EDA et l'objectif retenu, plusieurs approches pourront être étudiées :

* Analyse statistique
* Régression
* Classification
* Clustering
* Analyse temporelle
* Machine Learning
* Comparaison de plusieurs modèles

Le choix du modèle sera justifié par rapport à la problématique et aux caractéristiques des données.

### 5. Évaluation

Les performances seront évaluées avec des métriques adaptées au problème étudié.

Selon le cas :

* MAE
* RMSE
* R²
* Accuracy
* Precision
* Recall
* F1-score
* ROC-AUC
* Cross-validation

L'objectif n'est pas uniquement d'obtenir un score élevé, mais de produire une analyse **robuste, interprétable et pertinente pour le contexte sportif**.

---

## 📁 Structure du repository

```text
NFL-Big-Data-Bowl-2027/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_eda.ipynb
│   ├── 03_feature_engineering.ipynb
│   ├── 04_modeling.ipynb
│   └── 05_final_analysis.ipynb
│
├── src/
│   ├── data/
│   ├── features/
│   ├── models/
│   └── visualization/
│
├── reports/
│   └── figures/
│
├── submissions/
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## 🧪 Organisation des notebooks

| Notebook                       | Objectif                                 |
| ------------------------------ | ---------------------------------------- |
| `01_data_understanding.ipynb`  | Comprendre les fichiers et les variables |
| `02_eda.ipynb`                 | Explorer et visualiser les données       |
| `03_feature_engineering.ipynb` | Construire les variables utiles          |
| `04_modeling.ipynb`            | Tester et évaluer les modèles            |
| `05_final_analysis.ipynb`      | Analyse finale et résultats              |

Les notebooks seront conçus de manière progressive afin de conserver une **traçabilité complète du raisonnement**.

---

## 🛠️ Technologies utilisées

* **Python**
* **Pandas**
* **NumPy**
* **Matplotlib**
* **Seaborn**
* **Scikit-learn**
* **Jupyter Notebook**
* **Git / GitHub**

D'autres bibliothèques pourront être ajoutées selon les besoins du projet.

---

## 📈 Visualisations

Les visualisations auront pour objectif de faciliter l'interprétation des données et de mettre en évidence les relations importantes.

Exemples :

* distributions
* boxplots
* scatter plots
* heatmaps
* évolution temporelle
* comparaison entre groupes
* visualisation des trajectoires
* importance des variables

Les figures finales seront regroupées dans :

```text
reports/figures/
```

---

## 🧠 Principes du projet

Ce projet suit plusieurs principes :

### Reproductibilité

Les étapes de traitement et d'analyse doivent pouvoir être reproduites à partir du code fourni.

### Rigueur statistique

Les conclusions seront basées sur des analyses quantitatives et non sur de simples observations graphiques.

### Validation

Les modèles seront évalués avec des méthodes adaptées afin de limiter les risques de surapprentissage.

### Interprétabilité

Lorsque cela est pertinent, l'analyse cherchera à expliquer **pourquoi** certaines variables ou certains comportements sont associés aux performances observées.

### Pas de data leakage

Une attention particulière sera portée aux risques de fuite d'information entre les données d'entraînement et de validation.

---

## 🚧 État du projet

**Statut : 🟡 En cours**

* [x] Création du repository
* [x] Téléchargement des données
* [ ] Compréhension complète du dataset
* [ ] Data cleaning
* [ ] EDA
* [ ] Feature engineering
* [ ] Analyse des relations
* [ ] Modélisation
* [ ] Validation
* [ ] Analyse finale
* [ ] Visualisations finales
* [ ] Submission
* [ ] Write-up final

---

## 📌 Résultats

Cette section sera complétée après l'analyse.

Les résultats finaux présenteront notamment :

* les principales découvertes ;
* les variables les plus importantes ;
* les relations identifiées ;
* les performances des modèles éventuels ;
* les limites de l'approche ;
* les conclusions principales.

---

## 🏆 Competition

**NFL Big Data Bowl 2027**

La compétition se déroule sur Kaggle et la soumission finale est prévue avant le **6 janvier 2027 à 23h59 GMT**.

---

## 👤 Auteur

**SAKPANI Paguiyedou**

Étudiant en **Intelligence Artificielle & Big Data**

**Data Scientist & AI Engineer en devenir**

GitHub : `SAKPANI`

---

## ⚠️ Données

Les données de la compétition sont soumises aux conditions et règles de la compétition.

Elles ne sont pas directement versionnées dans ce repository.

Le fichier `.gitignore` est configuré afin d'éviter leur ajout accidentel dans Git.

---

## 📄 Licence

Ce repository est destiné au travail et à l'analyse dans le cadre de la compétition **NFL Big Data Bowl 2027**.

Les droits relatifs aux données appartiennent à leurs détenteurs respectifs et sont soumis aux conditions de la compétition.
