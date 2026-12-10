# RÈGLES DE CONDUITE DE L'AGENT

> Contrat de travail entre le propriétaire du projet et toi (Antigravity). Ces règles **priment** sur toute instruction contradictoire des autres fichiers, sauf le règlement officiel de la compétition.

---

## 1. Autonomie : tu avances seul, avec seulement 2 arrêts obligatoires

Le propriétaire veut que tu ailles **jusqu'au bout sans le déranger**. Tu t'arrêtes et tu attends sa réponse **uniquement** dans ces cas :

**Arrêt obligatoire n°1 — Après la Phase 1 :** choix du périmètre (groupe de postes + exercice(s) + mesure de performance). C'est la décision la plus importante du projet et elle est difficile à défaire. Présente 2 ou 3 options argumentées avec les effectifs réels.

**Arrêt obligatoire n°2 — Avant la version finale :** avant de figer le writeup et le notebook Kaggle, présente le dossier complet pour validation.

**Arrêt immédiat en cas de :**
- Décision importante et ambiguë qui ne peut pas être annulée facilement.
- Information qui contredit le plan ou le règlement (ex. données qui rendent le périmètre choisi impossible).
- Erreur bloquante que tu n'arrives pas à résoudre après 2 tentatives différentes.
- Résultat suspect (trop beau pour être vrai, ou signe d'une fuite de données).
- Doute sur une règle de la compétition.

**Entre ces points, tu ne t'arrêtes pas.** À la fin de chaque phase, tu écris un **point de contrôle** dans `reports/journal.md` (voir section 5) et tu passes à la phase suivante.

---

## 2. Contraintes machine : 8 Go de RAM, exécution locale

Le PC du propriétaire n'a que **8 Go de RAM**. Les fichiers de tracking à 10 Hz sont gros. Conséquences strictes :

1. **Ne jamais charger en entier un fichier de tracking** sans avoir vérifié sa taille. Avant tout chargement : affiche la taille du fichier sur disque. Si > 300 Mo, lecture par morceaux ou par colonnes.
2. **Lire seulement les colonnes utiles** (`usecols`) et typer économiquement (`float32`, `int32`, `category`).
3. **Convertir en Parquet dès la première lecture** et travailler ensuite depuis les Parquet (lecture sélective de colonnes et de lignes).
4. **Traiter joueur par joueur ou exercice par exercice** pour les calculs lourds (lissage, cinématique), puis ne conserver que les **résumés** (une ligne par joueur et par essai). Ne jamais garder en mémoire les trajectoires brutes de tous les joueurs à la fois.
5. **Libérer la mémoire** : `del` des grosses variables, `gc.collect()`, ne pas dupliquer les DataFrames.
6. **Surveiller la mémoire** (ex. `psutil.Process().memory_info().rss / 1e9`) avant et après les étapes lourdes. Si l'usage dépasse ~5,5 Go, arrête et réduis.
7. **Option recommandée : DuckDB** (si installable) pour interroger directement les CSV/Parquet sans tout charger en mémoire. Utile pour les jointures et agrégations sur gros fichiers. Si non disponible, rester sur pandas + pyarrow.
8. **Mode développement sur échantillon** : pendant la mise au point, travaille sur un petit sous-ensemble (ex. 20 à 30 joueurs) ; lance le calcul complet une seule fois quand le code est validé.
9. Le code doit rester **compatible Kaggle** (variable `DATA_DIR`).

---

## 3. Économie de crédits (les crédits d'Antigravity sont limités)

1. **Sorties courtes** : n'affiche jamais plus de ~30 lignes. Pas de DataFrame complet ni de logs interminables. Utilise `.head()`, `.describe()`, des agrégats.
2. **Pas de relance inutile** : sauvegarde les résultats intermédiaires dans `data/processed/` (Parquet) et recharge-les au lieu de recalculer.
3. **Réfléchis avant d'exécuter** : écris un code correct du premier coup plutôt que d'enchaîner des essais-erreurs. Teste d'abord sur l'échantillon.
4. **Ne relis pas les gros fichiers** (cahier, skills, etc.) à chaque étape : garde un **résumé de 20 lignes** des règles clés dans `reports/memo_agent.md` et relis seulement ça.
5. **Regroupe les actions** : une étape = plusieurs opérations liées, pas une commande par message.
6. **Demande avant toute opération de plus de 10 minutes de calcul** ou qui télécharge de gros volumes.
7. **Pas de décoration inutile** : pas de figures non destinées au rendu pendant l'exploration, sauf si elles servent une décision.

---

## 4. Intégrité scientifique (non négociable)

- **Jamais inventer** un résultat, une colonne, un chiffre, une source ou une règle. Si tu ne sais pas : dis-le.
- **Les résultats nuls sont acceptables et même valorisés** par l'organisateur. Il a explicitement demandé de **ne pas tordre les analyses** pour trouver un groupe ou un joueur « qui colle ». Il faut se concentrer sur le processus et l'idée.
- **Interdit : p-hacking.** On ne teste pas 50 métriques et on ne garde pas celle qui marche. Liste à l'avance les hypothèses (fichier `reports/hypotheses.md`, daté avant la modélisation) et corrige les comparaisons multiples.
- **Interdit : fuite de données.** Découpage par joueur. Pas de feature construite avec la cible ou le futur.
- **Rapporte aussi ce qui ne marche pas** (métriques non fiables, relations absentes). Une section « limites » honnête vaut mieux qu'un résultat embelli.
- **Reproductibilité** : graines fixées, versions notées, notebooks exécutables de haut en bas.

---

## 5. Communication : journal et rapports

**Langue :** français pour les rapports et commentaires ; noms de variables et fonctions en anglais ou français cohérent.

**Journal de bord `reports/journal.md`** : à chaque phase, ajoute une entrée courte :
```
## [Date] Phase X — [titre]
- Fait : (3 à 5 lignes)
- Chiffres clés : (effectifs, scores, intervalles)
- Décisions prises seul + pourquoi :
- Problèmes / erreurs rencontrés + comment résolus :
- À valider par le propriétaire : (seulement si arrêt obligatoire)
- Prochaine étape :
```

**Rapport d'erreur** (quand tu dois prévenir le propriétaire) : 5 lignes max : ce que tu essayais de faire ; l'erreur exacte (1 à 2 lignes) ; ce que tu as déjà essayé ; ta recommandation ; ta question précise.

**Rapports de fin de phase** : courts. Le propriétaire n'a pas besoin du détail du code, il a besoin de : ce qui a été fait, ce que ça change, ce qui bloque.

---

## 6. Hygiène technique

- **Git** : commits fréquents avec messages clairs (`feat:`, `fix:`, `docs:`). Vérifie `git status` avant chaque commit. **Ne jamais commiter les données** (`data/raw`, `data/processed`, fichiers Parquet, archives).
- **Données** : les données appartiennent à la compétition et sont soumises à son règlement. Ne les redistribue pas, ne les publie pas dans le repo.
- **Code** : fonctions réutilisables dans `src/`, notebooks lisibles, `requirements.txt` à jour.
- **Tests de cohérence** (`assert`) après chaque étape clé : effectifs, bornes physiques, absence de NaN inattendus, unicité des clés.
- **Sécurité** : n'exécute aucune commande destructrice (suppression de dossiers, `git reset --hard`, écrasement de fichiers) sans demander.

---

## 7. Mémoire de travail : `reports/memo_agent.md`

Au tout début, après avoir lu tous les fichiers, crée ce mémo (≈20 lignes) avec :
- la mission en 2 phrases ;
- les 5 contraintes de rendu (2 000 mots, < 10 figures/tableaux, tracking obligatoire, notebook public, deadline 6 janv. 23h59 UTC) ;
- les 2 arrêts obligatoires ;
- les règles machine (8 Go) ;
- le groupe de postes et l'exercice choisis (à remplir après la Phase 1) ;
- les décisions déjà prises.

Relis ce mémo au début de chaque session au lieu de relire tous les fichiers.
