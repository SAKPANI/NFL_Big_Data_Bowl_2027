# SKILLS TECHNIQUES — NFL Big Data Bowl 2027

> Boîte à outils de l'agent (Antigravity). À lire APRÈS `CAHIER_DES_CHARGES.md`.
> Le cahier dit **quoi faire et pourquoi** ; ce fichier dit **comment le faire techniquement**.
> Les extraits de code sont des **modèles à adapter** : les noms de colonnes (`x`, `y`, `nflId`, etc.) sont des exemples. Utilise toujours les vrais noms trouvés dans les données et le dictionnaire de variables. Vérifie les unités (yards, secondes, degrés) avant tout calcul.

---

## SKILL 0 — Travailler avec 8 Go de RAM (priorité absolue)

**Contexte :** le PC du propriétaire n'a que 8 Go de RAM, et les crédits de l'agent sont limités. Voir aussi `REGLES_AGENT.md` (sections 2 et 3).

```python
import gc, os
import psutil  # si absent, s'en passer et surveiller via le gestionnaire de tâches

def memoire_go():
    """Mémoire utilisée par ce processus, en Go."""
    return psutil.Process(os.getpid()).memory_info().rss / 1e9

def taille_fichier_mo(chemin):
    return os.path.getsize(chemin) / 1e6

# Avant tout chargement : print(f"{taille_fichier_mo(chemin):.0f} Mo")
# Si > 300 Mo : lecture par colonnes (usecols) ou par morceaux, puis Parquet.
```

**Traitement joueur par joueur (modèle de boucle économe) :**

```python
import pandas as pd

def resumer_par_joueur(chemin_parquet, ids_joueurs, fonction_resume):
    """Charge les trajectoires d'UN joueur à la fois et ne garde que le résumé (une ligne par essai)."""
    resumes = []
    for pid in ids_joueurs:
        traj = pd.read_parquet(chemin_parquet, filters=[("nflId", "==", pid)])  # nom de colonne à adapter
        resumes.append(fonction_resume(traj))
        del traj
    gc.collect()
    return pd.DataFrame(resumes)
```

**Règles :** typer en `float32`/`int32`/`category` ; ne jamais garder les trajectoires brutes de tous les joueurs en mémoire ; développer sur 20 à 30 joueurs puis lancer une seule fois le calcul complet ; si la mémoire dépasse ~5,5 Go, s'arrêter et réduire. **DuckDB** (si installable) permet d'agréger et de joindre directement des fichiers CSV/Parquet sans tout charger.

---

## SKILL 1 — Lecture efficace de gros fichiers

**Quand l'utiliser :** dès qu'un fichier dépasse ~300 Mo ou que la mémoire sature.

```python
import pandas as pd

def lire_csv_leger(chemin, colonnes=None, taille_morceau=500_000):
    """Lit un gros CSV par morceaux, avec seulement les colonnes utiles."""
    morceaux = pd.read_csv(chemin, usecols=colonnes, chunksize=taille_morceau)
    df = pd.concat(morceaux, ignore_index=True)
    return reduire_memoire(df)

def reduire_memoire(df):
    """Réduit la taille des types numériques sans perte d'information utile."""
    for c in df.select_dtypes("float64").columns:
        df[c] = pd.to_numeric(df[c], downcast="float")
    for c in df.select_dtypes("int64").columns:
        df[c] = pd.to_numeric(df[c], downcast="integer")
    for c in df.select_dtypes("object").columns:
        if df[c].nunique() / max(len(df), 1) < 0.5:
            df[c] = df[c].astype("category")
    return df

# Sauvegarde rapide pour les étapes suivantes
# df.to_parquet("data/processed/fichier.parquet", index=False)
```

**Règles :** convertis en Parquet dès la première lecture ; ne charge jamais tout si un sous-ensemble suffit ; affiche `df.memory_usage(deep=True).sum()/1e6` pour surveiller.

---

## SKILL 2 — Contrôles de qualité des jointures et des effectifs

**Quand l'utiliser :** à CHAQUE jointure, filtre ou nettoyage. Une jointure silencieusement fausse est l'erreur la plus fréquente.

```python
def joindre_avec_controle(gauche, droite, cle, how="left", validate="m:1"):
    """Jointure avec rapport : lignes avant/après, non appariées, doublons."""
    n_avant = len(gauche)
    res = gauche.merge(droite, on=cle, how=how, validate=validate, indicator=True)
    n_non_apparie = (res["_merge"] == "left_only").sum()
    print(f"Lignes avant : {n_avant} | après : {len(res)} | non appariées : {n_non_apparie} "
          f"({100*n_non_apparie/n_avant:.1f} %)")
    assert len(res) == n_avant or how != "left", "Lignes dupliquées ou perdues : vérifier la clé"
    return res.drop(columns="_merge")

def journal_effectif(etape, df, col_joueur):
    """Trace le nombre de lignes et de joueurs après chaque étape (à copier dans reports/journal.md)."""
    print(f"[{etape}] lignes={len(df)}, joueurs uniques={df[col_joueur].nunique()}")
```

**Règles :** note toujours combien de joueurs on perd à chaque étape et pourquoi ; un tableau « entonnoir » (510 → … → échantillon final) est utile pour le writeup.

---

## SKILL 3 — Lissage des trajectoires et calcul de la cinématique (10 Hz)

**Quand l'utiliser :** pour obtenir vitesse, accélération, décélération et changements de direction fiables à partir des positions.

**Principe :** dériver directement des positions bruitées amplifie le bruit. On utilise un filtre de **Savitzky-Golay** qui lisse et dérive en une seule opération.

```python
import numpy as np
from scipy.signal import savgol_filter

def cinematique(x, y, dt=0.1, fenetre=7, ordre=2):
    """
    x, y : positions (unités du jeu de données, souvent yards ; vérifier).
    dt   : pas de temps en secondes (0,1 s à 10 Hz).
    fenetre : nombre impair de points (7 = 0,7 s) ; tester 5, 7, 9 et justifier.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < fenetre:                      # trajectoire trop courte
        return None
    vx = savgol_filter(x, fenetre, ordre, deriv=1, delta=dt)
    vy = savgol_filter(y, fenetre, ordre, deriv=1, delta=dt)
    ax = savgol_filter(x, fenetre, ordre, deriv=2, delta=dt)
    ay = savgol_filter(y, fenetre, ordre, deriv=2, delta=dt)

    vitesse = np.hypot(vx, vy)
    # accélération tangentielle : positive = accélère, négative = freine
    acc_tang = np.where(vitesse > 0.5, (vx * ax + vy * ay) / np.maximum(vitesse, 1e-6), np.nan)
    # taux de changement de direction (rad/s), seulement quand le joueur bouge
    cap = np.unwrap(np.arctan2(vy, vx))
    vit_angulaire = np.where(vitesse > 1.0, np.gradient(cap, dt), np.nan)
    # à-coup (jerk) pour la fluidité
    jerk = np.gradient(acc_tang, dt)
    return dict(vitesse=vitesse, acc_tang=acc_tang, vit_angulaire=vit_angulaire,
                jerk=jerk, vx=vx, vy=vy)
```

**Contrôles obligatoires :**
- Si le jeu de données fournit déjà `s` (vitesse) et `a` (accélération), **compare** tes valeurs recalculées aux siennes (corrélation, écart moyen) et explique les différences.
- Valeurs physiquement impossibles : vitesse > ~13 yards/s ou accélérations extrêmes → signaler comme aberrations, ne pas supprimer sans justification.
- Teste la sensibilité de tes métriques au choix de la fenêtre (5/7/9) ; si elles changent beaucoup, c'est un signal d'alerte.
- Détecte le **début réel du mouvement** (ex. première frame où la vitesse dépasse un seuil) pour aligner les courses ; ne pas supposer que le chrono commence au bon moment.

---

## SKILL 4 — Construction de métriques de mouvement (feature engineering)

**Familles de métriques à envisager** (choisir selon le poste et l'exercice, pas toutes) :

| Famille | Exemples | Utile pour |
|---|---|---|
| Explosion | accélération moyenne sur 0–1 s, temps pour atteindre 80 % de la vitesse max, vitesse à t = 1 s | Linemen, running backs, départs |
| Vitesse de pointe | vitesse max, temps jusqu'au pic, durée passée à > 90 % du pic | Receveurs, défenseurs |
| Freinage / décélération | décélération max, distance de freinage, temps pour passer de la vitesse max à presque zéro | Changements de direction, couverture |
| Changement de direction | vitesse perdue dans le virage, vitesse de sortie, vitesse angulaire max, temps de « cut » | Receveurs, CB, linebackers |
| Fluidité | jerk moyen, variabilité de la vitesse, symétrie gauche/droite | Tous postes |
| Efficacité du chemin | longueur parcourue / distance directe | Exercices avec trajet imposé |
| Forme de la courbe | composantes d'ACP fonctionnelle sur les courbes de vitesse | Résumer une course en peu de variables |

**Règles :**
- Une métrique doit avoir une **définition en une phrase** compréhensible par un scout et une **justification football**.
- Normalise ou contrôle par la morphologie (taille, poids) si disponible : sinon la métrique peut juste mesurer le gabarit.
- Calcule la **fiabilité** : si un joueur a plusieurs essais du même exercice, mesure la cohérence entre essais (corrélation intra-classe). Une métrique non fiable ne peut pas prédire quoi que ce soit.
- Évite les features construites avec de l'information du futur ou de la variable cible (**fuite de données**).

---

## SKILL 5 — Variable de performance en match (la cible)

**Quand l'utiliser :** pour définir ce que « bien performer en NFL » veut dire, à partir du tracking de match.

**Règles :**
- Choisis une mesure **adaptée au poste** ; ne mélange pas des postes dont les rôles diffèrent.
- Exige un **volume minimal d'actions** (ex. au moins N snaps ou N cibles) et documente le seuil ; teste d'autres seuils en robustesse.
- Mesure la performance **par action** (taux), pas seulement en cumul, pour ne pas confondre talent et temps de jeu.
- Tiens compte du contexte : adversaire, type de jeu, rôle, saison, nombre de snaps (effets aléatoires ou ajustements).
- Utilise un **retrait partiel (shrinkage / empirical Bayes)** pour les joueurs avec peu d'actions : leurs moyennes sont très bruitées.

```python
import numpy as np

def shrinkage_moyenne(valeurs, effectifs, moyenne_globale, k=20):
    """Rapproche la moyenne des joueurs avec peu d'actions de la moyenne globale.
    k = nombre d'actions « équivalent » donnant autant de poids au prior ; à calibrer."""
    valeurs, effectifs = np.asarray(valeurs, float), np.asarray(effectifs, float)
    return (effectifs * valeurs + k * moyenne_globale) / (effectifs + k)
```

---

## SKILL 6 — Validation sans fuite de données (petits échantillons)

**Règle d'or :** un même joueur ne doit **jamais** être à la fois dans l'entraînement et le test. Toujours découper **par joueur**.

```python
import numpy as np
from sklearn.model_selection import GroupKFold
from sklearn.metrics import r2_score, mean_absolute_error

def cv_groupee_repetee(modele_fn, X, y, groupes, n_plis=5, n_repetitions=10, graine=42):
    """Validation croisée par groupes, répétée avec des permutations différentes des joueurs."""
    rng = np.random.default_rng(graine)
    X, y, groupes = np.asarray(X), np.asarray(y), np.asarray(groupes)
    uniques = np.unique(groupes)
    scores = []
    for _ in range(n_repetitions):
        # on mélange l'identité des groupes pour varier les découpages
        perm = dict(zip(uniques, rng.permutation(len(uniques))))
        g = np.array([perm[v] for v in groupes])
        for tr, te in GroupKFold(n_splits=n_plis).split(X, y, g):
            m = modele_fn()
            m.fit(X[tr], y[tr])
            p = m.predict(X[te])
            scores.append((r2_score(y[te], p), mean_absolute_error(y[te], p)))
    s = np.array(scores)
    return dict(r2_moy=s[:, 0].mean(), r2_std=s[:, 0].std(),
                mae_moy=s[:, 1].mean(), mae_std=s[:, 1].std())
```

**Règles :**
- Tout prétraitement qui apprend quelque chose (normalisation, sélection de variables, imputation) se fait **dans un `Pipeline`**, donc seulement sur l'entraînement de chaque pli.
- Si on réutilise des saisons ou des équipes, vérifie aussi s'il faut grouper par équipe/saison.
- Rapporte moyenne **et** dispersion des scores ; un R² négatif en validation est une information, pas un échec à cacher.

---

## SKILL 7 — Incertitude : bootstrap par joueur et tests

```python
import numpy as np

def bootstrap_ic(df, col_joueur, fonction_stat, n=2000, graine=42, niveau=0.95):
    """Intervalle de confiance par bootstrap en rééchantillonnant les JOUEURS (pas les lignes)."""
    rng = np.random.default_rng(graine)
    joueurs = df[col_joueur].unique()
    blocs = {j: d for j, d in df.groupby(col_joueur)}
    stats = []
    for _ in range(n):
        tirage = rng.choice(joueurs, size=len(joueurs), replace=True)
        stats.append(fonction_stat(__import__("pandas").concat([blocs[j] for j in tirage])))
    a = (1 - niveau) / 2
    return np.quantile(stats, [a, 1 - a])
```

**Règles :**
- Affiche systématiquement les intervalles de confiance sur les figures de résultats (barres d'erreur ou bandes).
- Pour comparer deux modèles ou deux métriques sur les **mêmes** plis, utilise un test apparié ou un bootstrap apparié.
- Quand tu testes plusieurs métriques, corrige les p-values :

```python
from statsmodels.stats.multitest import multipletests
rejet, p_corrigees, _, _ = multipletests(p_values, alpha=0.05, method="fdr_bh")
```

---

## SKILL 8 — Modèles : du plus simple au plus puissant

**Ordre obligatoire :**
1. **Référence naïve** : prédire la moyenne (ou la moyenne du poste).
2. **Référence classique** : modèle utilisant seulement les mesures classiques du Combine (40 yards, 3 cônes, navette, saut, taille, poids).
3. **Modèle avec la nouvelle métrique** : mêmes variables + métrique(s) issue(s) du tracking.
4. **Modèle plus flexible** (LightGBM/XGBoost) uniquement si les points 2–3 laissent penser qu'il y a de la non-linéarité.

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import RidgeCV

def modele_ridge():
    return make_pipeline(StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000]))

# Effets mixtes (joueurs observés plusieurs fois, ou structure par équipe/saison)
# import statsmodels.formula.api as smf
# m = smf.mixedlm("performance ~ metrique + taille + poids", data=df, groups=df["equipe"]).fit()
# print(m.summary())

# Boosting prudent (peu de données : arbres peu profonds, forte régularisation)
# import lightgbm as lgb
# lgb.LGBMRegressor(n_estimators=300, learning_rate=0.03, num_leaves=8,
#                   min_child_samples=15, subsample=0.8, colsample_bytree=0.8,
#                   reg_lambda=5, random_state=42, verbose=-1)
```

**La question centrale du projet : valeur ajoutée de la nouvelle métrique.** Mesure-la ainsi :
- **Gain de performance prédictive** entre le modèle 2 et le modèle 3, avec la même validation groupée, et un intervalle de confiance sur ce gain.
- **Corrélation partielle** entre la métrique et la performance en match, en contrôlant les mesures classiques.
- Un **test de permutation** : mélange la cible, refais le calcul, vérifie que le gain réel dépasse largement ce que le hasard produit.

```python
import numpy as np

def test_permutation_gain(fonction_gain, y, n=1000, graine=42):
    """fonction_gain(y_perm) -> gain de performance avec la nouvelle métrique vs baseline."""
    rng = np.random.default_rng(graine)
    gain_reel = fonction_gain(y)
    gains_null = [fonction_gain(rng.permutation(y)) for _ in range(n)]
    p = (1 + np.sum(np.array(gains_null) >= gain_reel)) / (n + 1)
    return gain_reel, p
```

---

## SKILL 9 — Interprétation

```python
# import shap
# explainer = shap.TreeExplainer(modele_lightgbm)
# valeurs_shap = explainer.shap_values(X_test)
# shap.summary_plot(valeurs_shap, X_test, show=False)
```

**Règles :**
- Pour chaque résultat, écris une phrase du type : « Un receveur qui décélère X % plus vite perd en moyenne Y de séparation, intervalle [a, b] », pas seulement « la variable est importante ».
- Vérifie que les effets ont un **sens football** ; un effet statistiquement fort mais absurde est probablement un artefact.
- Vérifie la stabilité de l'interprétation entre plusieurs graines et plis.

---

## SKILL 10 — Biais de sélection et robustesse

**Problème :** seuls les prospects qui jouent assez en NFL ont une performance mesurable (biais du survivant).

**Actions :**
1. Compare les caractéristiques Combine des joueurs **inclus** vs **exclus** (tableau + tests). Montre s'ils diffèrent.
2. Refais l'analyse avec plusieurs **seuils minimaux** d'actions.
3. Si possible, pondère par l'inverse de la probabilité d'être inclus (modèle logistique d'inclusion) et compare.
4. Refais l'analyse par **sous-groupe** (saison, poste) et **sans les points extrêmes**.
5. Résume dans le writeup : ce qui reste stable, ce qui change, et ce que cela implique pour les conclusions.

---

## SKILL 11 — Visualisation de haut niveau

**Conventions obligatoires**

```python
import matplotlib.pyplot as plt

# Palette Okabe-Ito : lisible par les personnes daltoniennes
COULEURS = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#CC79A7", "#F0E442", "#000000"]

plt.rcParams.update({
    "figure.dpi": 120, "savefig.dpi": 300, "savefig.bbox": "tight",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.prop_cycle": plt.cycler(color=COULEURS),
    "font.size": 11, "axes.titlesize": 13, "axes.titleweight": "bold",
})
```

**Règles :**
- **Un message principal par figure**, énoncé dans le titre (« Les receveurs qui freinent plus tôt créent plus de séparation », pas « Décélération vs séparation »).
- Axes avec unités, légendes lisibles, annotations des joueurs ou points clés.
- Montre l'**incertitude** (intervalles, bandes) et les **effectifs** (n) sur chaque figure de résultat.
- Ne dépasse pas **9 figures/tableaux** dans le rendu final. Choisis-les par impact.

**Idées de figures fortes (à adapter) :**
1. Courbes de vitesse superposées (médiane + bande) pour deux groupes de joueurs (ex. hauts vs bas performeurs en match).
2. Trajectoires d'un exercice dessinées sur un schéma de l'exercice, colorées par la vitesse.
3. Nuage de points métrique de mouvement vs performance en match, avec tendance et intervalle.
4. Graphique « valeur ajoutée » : gain de performance prédictive grâce à la nouvelle métrique, avec intervalle de confiance.
5. Comparaison de la métrique avec les mesures classiques (matrice de corrélation compacte).
6. Exemple concret : 2 ou 3 joueurs « similaires » au 40 yards mais très différents selon la nouvelle métrique, et leur trajectoire en match.
7. Tableau final : ce qu'un scout doit retenir et comment utiliser la métrique.

---

## SKILL 12 — Compatibilité Kaggle et reproductibilité

- Variable unique en tête de chaque notebook :

```python
from pathlib import Path
import os

DATA_DIR = Path("/kaggle/input/nfl-big-data-bowl-2027") if os.path.exists("/kaggle/input") \
           else Path("data/raw/nfl-big-data-bowl-2027")   # adapter au chemin local réel
SEED = 42
```

- N'utilise que des bibliothèques disponibles sur Kaggle. Si tu en ajoutes une autre, signale-le.
- Fixe les graines (`numpy`, `random`, `random_state`) ; note les versions de bibliothèques dans `requirements.txt`.
- Le notebook final doit tourner **de haut en bas sans intervention** dans un temps raisonnable ; prévois un mode « échantillon » si l'exécution complète est longue.
- Ne jamais écrire de chemin absolu propre à ta machine.

---

## SKILL 13 — Rédaction du writeup (≤ 2 000 mots)

**Plan recommandé et budget de mots :**

| Section | Mots | Contenu |
|---|---|---|
| Résumé | ~150 | Question, idée, résultat principal, utilité |
| Motivation football | ~250 | Pourquoi ce poste/exercice ; problème des mesures classiques |
| Données | ~200 | Ce qu'on utilise, effectifs, nettoyage essentiel |
| Métrique / méthode | ~450 | Définition simple, calcul, fiabilité, cible de performance |
| Résultats | ~450 | Lien Combine → match, valeur ajoutée, robustesse, 4–6 figures |
| Utilité pour une équipe NFL | ~250 | Comment l'utiliser concrètement chaque semaine ou lors du scouting |
| Limites et suite | ~150 | Petit échantillon, biais de sélection, prochaines étapes |
| Conclusion | ~100 | Message à retenir |

**Règles :** phrases courtes ; chaque terme technique est expliqué ; chaque figure est commentée par une phrase qui donne la conclusion ; les détails techniques vont dans l'appendice ou le notebook ; compter les mots avant de finir.

---

## SKILL 14 — Hygiène de travail

- **Journal** : `reports/journal.md` mis à jour à chaque étape (date, action, décision, justification, problème).
- **Git** : commits fréquents et clairs ; ne jamais commiter les données brutes ; vérifier `git status` avant chaque commit.
- **Tests de cohérence** : après chaque étape de traitement, des `assert` (pas de NaN inattendus, bornes physiques, effectifs attendus).
- **Quand tu es bloqué ou qu'un choix est ambigu et important** : arrête-toi, explique le problème, propose 2 ou 3 options avec avantages et risques, et demande.
- **Ne jamais inventer** un résultat, une colonne ou une source. Si une information n'existe pas dans les données, dis-le.

---

## Checklist de fin de phase (à reprendre à chaque point de contrôle ; seuls les arrêts n°1 et n°2 attendent une réponse du propriétaire)

- [ ] Ce que j'ai fait, en 5 lignes maximum.
- [ ] Les chiffres clés (effectifs, scores, intervalles).
- [ ] Ce qui m'a surpris ou posé problème.
- [ ] Les décisions que j'ai prises seul et pourquoi.
- [ ] Les décisions qui demandent ma validation.
- [ ] Ce que je propose pour la phase suivante.
