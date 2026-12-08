# Le freinage au Combine (10 Hz) prédit-il la séparation des receveurs en NFL ?
**Une évaluation rigoureuse du *Break Efficiency Index* (BEI) et de sa fiabilité inter-tracés**

---

## Résumé
Le chronomètre du 40-yard dash ne dit pas *comment* un receveur (*wide receiver*, WR) décélère ni comment il se relance lors d'un changement de direction (*cut*). À partir du tracking 10 Hz du NFL Combine (classes 2023–2025) et des matchs de saison régulière NFL, nous proposons le **Break Efficiency Index (`BEI`)**, une métrique cinématique mesurant le freinage maximal et la ré-accélération post-*cut* sur trois tracés standardisés (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`). Nous relions ensuite cet indice à la séparation en match ajustée au contexte (`separation_at_pass_forward`, n = 73 WR). **Résultat principal :** si `BEI` est reproductible sur un même exercice (r = 0,82 sur `COMEBACK_ROUTE_RIGHT`), il s'effondre entre tracés différents (r = 0,00) et **ne prédit pas la séparation en NFL** (r = +0,037, IC 95 % [-0,21 ; +0,29], p_FDR = 0,906), alors que le Combine classique atteint R² = +0,147 en validation croisée. Pour un bureau de recrutement, ce résultat nul rigoureux évite de sur-interpréter un bruit d'exécution propre à une répétition isolée au Combine.

---

## 1. Motivation football
En NFL, la séparation d'un receveur naît rarement d'une simple ligne droite : elle se crée au point de cassure (*cut*), lorsque le joueur freine brutalement pour figer le défenseur arrière (*cornerback*) puis ré-accélère hors du virage. Les mesures traditionnelles du Combine (`40-yard dash`, `ten_yd_split`, taille, poids) capturent le gabarit et l'explosion linéaire, mais restent aveugles à la mécanique de freinage ; de plus, les tests d'agilité classiques (`three_cone`, `short_shuttle`) manquent pour plus de 60 % des prospects.

Les exercices spécifiques de poste (*skill drills*) au Combine sont standardisés : chaque WR court la même trajectoire, enregistrée à 10 Hz par des puces RFID. L'intuition de recrutement est séduisante : deux WR affichant le même 4,45 s au 40 yards peuvent freiner et se relancer très différemment. Encore faut-il vérifier si cette signature cinématique est **stable** d'un tracé à l'autre et si elle se **traduit** en séparation face à une couverture NFL réelle.

---

## 2. Données et biais de sélection
Le jeu de données couvre 510 prospects (classes 2023, 2024 et 2025), dont **107 WR** évalués au Combine. En croisant via la clé unique `nfl_id` avec les matchs de saison régulière (`REG`) de 2023 à 2025, **83 WR** disposent de mesures de séparation et **73 WR** atteignent le seuil minimal d'analyse (≥ 30 jeux avec `separation_at_pass_forward` valide, hors pénalités).

Ce filtrage révèle un **biais de sélection (survivant)** marqué (Figure 1) : les 73 WR inclus sont plus athlétiques (`ngs_athleticism_score` moyen 75,8 vs 69,2), plus rapides au 40 yards (4,46 s vs 4,50 s), mieux draftés (rang moyen 118 vs 197) et comptent beaucoup moins de joueurs non draftés (8 UDFA sur 73, soit 11 %, contre 22 sur 34, soit 65 %, chez les exclus). Nous traitons explicitement ce biais par pondération inverse de probabilité d'inclusion (*IPW*) et analyse de sensibilité aux seuils.

![Biais de sélection WR](figures/fig1_biais_selection.png)

---

## 3. Métrique de mouvement (`BEI`) et cible NFL
### Cinématique 10 Hz et définition du `BEI`
Après filtrage sur `entity_type == 'PLAYER'` (excluant les 32 095 lignes du ballon), chaque trajectoire des trois tracés à cassure pré-enregistrés (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT` ; 335 essais au total) est lissée par un filtre de **Savitzky-Golay** (fenêtre = 7 points / 0,7 s, ordre 2). Ce choix maximise la fidélité par rapport aux capteurs fournis (`corr(s) = 0,9992`, `corr(a) = 0,9733`).

Pour chaque essai, nous détectons le début réel du mouvement (`v > 1,5 yd/s`) et localisons le **point de *cut* (`t_cut`)** au pic de vitesse angulaire `|ω|` au cœur du tracé (Figure 2). Nous définissons le **Break Efficiency Index (`BEI`)** en une phrase :
> *Le `BEI` est la moyenne standardisée (z-score par exercice) de l'intensité de freinage maximale avant le cut (`peak_decel`) et de la ré-accélération dans les 0,5 s suivant le cut (`reaccel_05`).*

![Trajectoires et profil aligné au cut](figures/fig2_trajectoires_cut.png)

### Fiabilité intra-exercice vs inter-exercices
Le contrôle de fiabilité révèle un fait majeur (Figure 3) : sur un **même exercice** répété deux fois, la cinématique est fiable (`FORTY_YARD_DASH` `v_max` : r = 0,898, n = 82 ; `COMEBACK_ROUTE_RIGHT` `peak_decel` : r = 0,820 et `v_max` : r = 0,814, n = 12 ; `GAUNTLET_DRILL` `peak_decel` : r = 0,628, n = 93). En revanche, **entre tracés différents** (`CURL`, `COMEBACK`, `DAGGER`), la cohérence intra-joueur s'effondre (`v_max` : r = 0,198 ; `peak_decel` : r = 0,000 ; `reaccel_05` : r = 0,025).

![Fiabilité intra vs inter-exercices](figures/fig3_fiabilite.png)

### Cible NFL : séparation ajustée au contexte
En match `REG`, la séparation brute dépend fortement du tracé (`HITCH` 3,07 yd vs `GO` 2,60 yd), de la couverture (`MAN_COVERAGE` vs `ZONE_COVERAGE`) et du coussin initial (`cushion`). Nous calculons donc le résidu de `separation_at_pass_forward` ajusté linéairement sur `(route_ran, team_coverage_man_zone, cushion)`, agrégé par joueur avec un retrait empirique de Bayes (*shrinkage*, k = 20) pour stabiliser les joueurs à faible volume.

---

## 4. Résultats : tests pré-enregistrés, modèles et robustesse
### Tests des hypothèses (`H1–H4`)
Conformément à notre protocole pré-enregistré (`reports/hypotheses.md`, correction Benjamini-Hochberg), aucune des quatre hypothèses n'est confirmée (Tableau 1, Figure 4) :

| Hypothèse | n | r | IC 95 % (bootstrap) | p brut | p_FDR |
|---|---:|---:|---|---:|---:|
| H1 : `peak_decel` → séparation tracés *cut* | 71 | -0,001 | [-0,244 ; +0,228] | 0,990 | 0,990 |
| H2a : `reaccel_05` → séparation tracés *cut* | 71 | -0,055 | [-0,272 ; +0,183] | 0,651 | 0,906 |
| H2b : `speed_retention` → séparation tracés *cut* | 71 | -0,089 | [-0,275 ; +0,178] | 0,463 | 0,906 |
| H3a : `BEI` → séparation tous tracés | 73 | +0,037 | [-0,214 ; +0,286] | 0,755 | 0,906 |
| H3b : `BEI` → séparation (partielle \| classique) | 73 | +0,063 | — | 0,598 | 0,906 |
| H4 : `BEI` → séparation vs `MAN_COVERAGE` | 68 | -0,120 | [-0,372 ; +0,111] | 0,330 | 0,906 |

![BEI vs Séparation ajustée](figures/fig4_bei_vs_separation.png)

### Valeur ajoutée en validation croisée par joueur
En validation croisée groupée par joueur (5 plis × 10 répétitions, prétraitement inclus dans le `Pipeline`, Tableau 2, Figure 5), le modèle **Combine classique** (`combine_height`, `combine_weight`, `forty`, `ten_yd_split` avec RidgeCV) explique une part réelle de la variance (`R² = +0,147 ± 0,253`, `MAE = 0,138 ± 0,024 yd`) par rapport à la référence naïve (`R² = -0,102`). L'ajout de `BEI` dégrade légèrement la généralisation (`R² = +0,102 ± 0,241`, `MAE = 0,141 yd`, test de permutation `p = 1,000`), tout comme l'ajout d'autres variables cinématiques ou d'un modèle non linéaire (`HistGradientBoosting`).

| Modèle (CV 5×10 par joueur, n = 73) | R² moyen (± std) | MAE moyenne (yd) |
|---|---:|---:|
| 1. Naïf (moyenne) | -0,102 (± 0,169) | 0,163 (± 0,030) |
| 2. Combine classique (Ridge) | **+0,147 (± 0,253)** | **0,138 (± 0,024)** |
| 3. Classique + `BEI` (Ridge) | +0,102 (± 0,241) | 0,141 (± 0,024) |
| 4. Classique + Cinématique complète (Ridge) | +0,077 (± 0,242) | 0,143 (± 0,026) |
| 5. Classique + `BEI` (HistGradientBoosting) | +0,067 (± 0,225) | 0,143 (± 0,026) |

![Comparaison des modèles](figures/fig5_comparaison_modeles.png)

### Robustesse et puissance statistique
Ce résultat nul reste identique à tous les seuils de volume (`n_sep >= 15` : r = +0,009 ; `>= 50` : r = +0,034) et après correction du biais de sélection par IPW (`r_ipw = +0,038`, Figure 6). Avec n = 73 WR, l'étude dispose d'une puissance de 80 % (α = 0,05) pour détecter un effet d'au moins `|r| ≥ 0,315` : un effet fort est donc exclu, même si un signal très faible (`|r| < 0,25`) reste hors de portée statistique.

![Robustesse et puissance](figures/fig6_robustesse_puissance.png)

---

## 5. Utilité concrète pour une équipe NFL
Un résultat nul solidement démontré est un **garde-fou opérationnel** pour un département d'analytique et de scouting :
1. **Ne pas noter le freinage sur un seul tracé Combine isolé** : l'absence de corrélation inter-tracés (r = 0,00) prouve qu'une seule répétition de `CURL` ou `COMEBACK` reflète surtout le timing ponctuel avec le lanceur et les consignes de l'atelier, pas un trait athlétique transférable.
2. **Protocole de collecte recommandé** : pour exploiter la forte fiabilité intra-exercice observée (r = 0,82 sur `COMEBACK`), les équipes ou la ligue doivent exiger au moins **2 à 3 répétitions** d'un même tracé de *cut* standardisé (sans ballon ou avec timing contrôlé) afin d'extraire une vraie signature motrice.
3. **Prioriser le signal éprouvé** : dans l'état actuel des données, le gabarit et le 40-yard dash restent de meilleurs prédicteurs de la séparation ajustée (`R² = +0,147`) que la cinématique brute des ateliers de routes.

---

## 6. Limites et suite
- **Taille d'échantillon** : 73 WR en saison régulière limitent la détection d'effets modestes (`|r| < 0,32`).
- **Contexte sans opposition** : les ateliers du Combine se courent sans défenseur ni *press coverage*, deux facteurs majeurs de la séparation en NFL.
- **Piste future** : comparer directement la cinématique de *cut* en match (tracking 10 Hz NFL sur `HITCH`/`IN`) à celle du Combine pour isoler l'adaptation face au défenseur.

---

## Conclusion
Le tracking 10 Hz du Combine mesure avec précision le freinage et la relance sur un essai donné, mais la performance sur un tracé isolé ne se généralise ni aux autres tracés du Combine ni à la séparation en saison régulière NFL. En montrant *pourquoi* (effondrement de la fiabilité inter-tracés), ce travail évite aux équipes NFL de poursuivre un faux signal et indique comment protocoliser de futures mesures multi-essais.
