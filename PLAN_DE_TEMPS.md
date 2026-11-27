# PLAN DE TEMPS — du 26 novembre 2026 au 6 janvier 2027

> Deadline officielle : **6 janvier 2027, 23h59 UTC**. Il reste environ **6 semaines** (41 jours).
> **Date de soumission visée : lundi 4 janvier 2027**, pour garder 2 jours de marge (problème Kaggle, panne de courant ou de connexion, erreur de dernière minute). Ne jamais viser la dernière heure.

---

## Vue d'ensemble

| Semaine | Dates | Phase | Livrable de fin de semaine | Arrêt ? |
|---|---|---|---|---|
| **S1** | 26 nov – 2 déc | Mise en place + **Phase 1** compréhension des données | Résumé des données, 2–3 périmètres candidats | ⛔ **Arrêt n°1** : choix du périmètre (avant le 3 déc) |
| **S2** | 3 – 9 déc | **Phase 2** nettoyage, EDA ciblée, cinématique, fiabilité | Données propres du périmètre, trajectoires alignées, hypothèses listées | Non |
| **S3** | 10 – 16 déc | **Phase 3** métrique de mouvement + variable de performance | Métrique nommée et définie, cible construite | Non |
| **S4** | 17 – 23 déc | **Phase 4** modélisation, robustesse, biais de sélection | Résultats chiffrés avec incertitudes, comparaison au Combine classique | Non |
| **S5** | 24 – 30 déc | **Phase 5** figures finales + **jury simulé v1** | 8–9 figures/tableaux, premier brouillon du writeup | Non |
| **S6** | 31 déc – 4 jan | **Phase 6** writeup, notebook Kaggle, jury simulé final, **soumission** | Dossier complet déposé | ⛔ **Arrêt n°2** : validation avant dépôt (le 2 jan) |
| Marge | 5 – 6 jan | Réserve | Correction d'urgence uniquement | — |

---

## Jalons à ne pas rater (« gels »)

- **3 décembre : gel du périmètre.** Après cette date, on ne change plus de groupe de postes ni d'exercice, sauf catastrophe (données inutilisables).
- **16 décembre : gel de la métrique et de la cible.** Ensuite on mesure, on ne redéfinit plus.
- **23 décembre : gel des modèles et des résultats.** On ne relance plus d'analyses, on consolide.
- **30 décembre : gel des figures.**
- **2 janvier : writeup final validé.**
- **4 janvier : dépôt sur Kaggle.**

---

## Détail par semaine

### S1 (26 nov – 2 déc) : fondations
- Mettre en place le repo, les fichiers de consignes, le `.gitignore`, l'environnement Python.
- Exécuter la Phase 1 (inventaire des fichiers, qualité, jointures, effectifs par groupe de postes et par exercice).
- **Livrable clé :** tableau « combien de joueurs par groupe de postes × exercice × classe de Draft, avec données Combine ET données NFL ».
- Avant l'arrêt n°1 : l'agent recommande 2–3 périmètres. Critères de choix : (1) assez de joueurs (idéalement 60+ avec les deux types de données), (2) exercice standardisé donc comparable, (3) mesure de performance NFL calculable, (4) lien football plausible, (5) originalité.

### S2 (3 – 9 déc) : trajectoires et qualité
- Aligner les trajectoires (début de mouvement détecté), lisser, calculer la cinématique.
- Mesurer la **fiabilité** (cohérence entre essais d'un même joueur).
- Quantifier le biais de sélection (qui a des données NFL, qui n'en a pas).
- Écrire `reports/hypotheses.md` **avant** toute modélisation.

### S3 (10 – 16 déc) : la métrique
- Construire 3 à 5 candidates, en garder 1 ou 2 après critères de fiabilité et de sens football.
- Donner **un nom** à la métrique phare et la définir en une phrase.
- Construire la variable de performance NFL (par action, ajustée au contexte, avec retrait vers la moyenne pour les joueurs avec peu d'actions).

### S4 (17 – 23 déc) : preuves
- Modèle de référence, modèle classique du Combine, modèle avec la nouvelle métrique, comparaison avec incertitudes.
- Robustesse (seuils d'actions, sous-groupes, saisons), biais de sélection, test de permutation.
- **Si le résultat est faible ou nul :** appliquer le plan B (voir plus bas). Ne pas chercher un autre sous-groupe pour « sauver » le résultat.

### S5 (24 – 30 déc) : mise en forme
- Figures finales (8–9 au maximum), brouillon du writeup.
- **Jury simulé v1** (voir `JURY_SIMULE.md`) : score, faiblesses, corrections.

### S6 (31 déc – 4 jan) : rendu
- Writeup final (≤ 2 000 mots), notebook Kaggle propre exécuté de haut en bas.
- **Jury simulé final** le 1er ou 2 janvier.
- Test à blanc : ouvrir un notebook vierge sur Kaggle, tout exécuter, vérifier chemins, temps et mémoire.
- Dépôt le 4 janvier. Vérifier la publication (notebook public, liens, nombre de mots, nombre de figures).

---

## Plan B : si le résultat est nul ou faible

Le directeur de l'analytique de la NFL a dit que les résultats nuls sont acceptables et que des analyses bien construites qui ne trouvent rien ont de la valeur. Alors :
1. On **ne change pas** de périmètre pour chercher un meilleur résultat. On ne tord pas l'analyse.
2. On présente : la métrique, sa **fiabilité**, ce qu'elle capture (description des profils de mouvement par niveau), et la relation **mesurée honnêtement** avec intervalle de confiance.
3. On calcule la **puissance statistique** : « avec N joueurs, on ne pouvait détecter qu'un effet d'au moins X ».
4. On conclut sur ce que ça veut dire pour les équipes (ex. « cet exercice ne permet pas de distinguer… »).
5. Le jury note surtout : utilité football, rigueur, clarté, visualisation. Un résultat nul rigoureux peut très bien se classer.

## Plan de repli si on prend du retard

| Retard constaté | Décision |
|---|---|
| À fin S2, la métrique n'est pas définie | Se limiter à **un seul exercice** et **une seule métrique** |
| À fin S4, les modèles complexes ne battent pas les simples | Garder le modèle simple et interprétable |
| À fin S5, les 9 figures ne sont pas prêtes | Réduire à 6 figures soignées |
| À J-5 (1er janvier), rien n'est rédigé | Rédiger d'abord, le reste est secondaire : un writeup propre sans tout le travail vaut mieux qu'un travail brillant non rendu |

---

## Séance d'aujourd'hui (jeudi 26 novembre, ~1 heure)

1. **(10 min) Mise en place** : placer à la racine du repo les fichiers `CAHIER_DES_CHARGES.md`, `CONNAISSANCES_NFL.md`, `SKILLS_TECHNIQUES.md`, `FAITS_COMPETITION.md`, `REGLES_AGENT.md`, `PLAN_DE_TEMPS.md`, `JURY_SIMULE.md`. Dézipper les données dans `data/raw/`. Vérifier `.gitignore`.
2. **(5 min) Lancer Antigravity** avec le message de démarrage (fourni dans le chat).
3. **(30 min) Phase 1 démarre** : compréhension des fichiers. L'agent crée aussi `reports/memo_agent.md`, le journal et l'environnement.
4. **(10 min) Premier retour** : lire son résumé de début de Phase 1. Si quelque chose est faux, le corriger avec ma consigne.
5. **(5 min) Noter** : taille réelle des données, nombre de fichiers, tout problème de mémoire.

**Objectif minimal de la séance :** repo prêt, données en place, inventaire des fichiers commencé. Ne pas chercher à aller plus loin aujourd'hui.

---

## Budget de crédits (à gérer par le propriétaire)

**Situation au 27 novembre 2026 :** Gemini à 100 % (limite hebdomadaire) ; Claude et GPT à **10 %**, remise à zéro vers le **2–3 décembre**.

- **Jusqu'à la remise à zéro (≈ 2 décembre) :** utiliser **Gemini** pour tout le travail courant : Phase 1, lecture des fichiers, conversion en Parquet, notebooks d'inventaire, nettoyage. Garder les 10 % de Claude/GPT pour **une seule chose** : relire le résumé de la Phase 1 et choisir le périmètre si le résultat de Gemini paraît douteux.
- **Après la remise à zéro :** réserver Claude/GPT aux décisions qui comptent : choix final du périmètre, conception de la métrique, modélisation, jury simulé, relecture du writeup. Gemini reste pour le code courant, les figures de routine et la mise en forme.
- Toujours développer sur un petit échantillon avant de lancer le calcul complet.
- Si les crédits s'épuisent : écrire les consignes avec Claude (ici), puis exécuter par petits blocs.
- La limite « 5 h » est un plafond de rythme : si elle est atteinte, faire une pause plutôt que de gaspiller des relances.

---

## Rythme recommandé (à adapter au temps disponible)

- Minimum : **1 h par jour** pendant les 6 semaines, avec 2 séances plus longues par semaine.
- Les vacances de fin d'année offrent du temps, mais prévoir des jours de repos : la qualité de la rédaction en dépend.
- À chaque séance, commencer par relire le dernier point de contrôle du journal, finir par noter la prochaine action.
