# FAITS SUR LA COMPÉTITION — NFL Big Data Bowl 2027

> Recherche effectuée le 26 novembre 2026. À lire en même temps que `CAHIER_DES_CHARGES.md`.
> Chaque fait ci-dessous vient d'une source publique citée en bas. Les pages Kaggle (Rules, Data) n'ont pas pu être lues directement : tout ce qui dépend d'elles est listé en section 6 comme **« à confirmer »**. En cas de contradiction, **le règlement officiel Kaggle prime sur ce fichier**.

---

## 1. Ce qui est établi

**Contenu des données**
- Joueurs des **classes de Draft 2023, 2024 et 2025**, sur **cinq groupes de postes** : receveurs (WR), tight ends (TE), défenseurs arrière (DB), linemen offensifs (OL), linemen défensifs (DL).
- Pour chaque joueur : **tracking (coordonnées x-y)** des exercices du Combine **et** des matchs NFL, avec des informations de contexte sur les exercices et les jeux.
- Le tracking du Combine est enregistré par des **puces RFID Zebra dans les épaulières**, à intervalles de **0,1 seconde** (10 Hz) : position, vitesse, accélération, décélération, distance.
- Chaque groupe de postes réalise **plus de dix exercices différents** conçus par les entraîneurs de poste. Les exercices sont **standardisés** : tous les receveurs d'une classe courent la même trajectoire, avec la même consigne. C'est ce qui permet de **superposer** les trajectoires de tous les joueurs et de les comparer.
- Les données de match concernent les **premières saisons NFL** (« rookie seasons ») de ces joueurs.
- L'article d'AWS mentionne aussi des **statistiques universitaires** parmi les données. À confirmer dans les fichiers réels.

**Format et jugement**
- Deux pistes : **Undergraduate/Graduate** (réservée aux étudiants actuels) et **Open**. Un étudiant relève de la première (à confirmer dans le règlement).
- Les participants peuvent travailler seuls ou en équipe (règle des éditions précédentes).
- Les soumissions sont jugées par des **analystes des équipes NFL**. Les finalistes sont annoncés début 2027 et **présentent au Combine 2027 à Indianapolis**.
- Cagnotte : **100 000 $ partagés**. Dans les éditions précédentes, les finalistes recevaient 12 500 $ et les demi-finalistes 5 000 $ (édition 2025). La répartition 2027 n'est pas confirmée.
- Un programme de **mentorat** existe pour les débutants.
- Les modèles gagnants peuvent être intégrés à **Draft IQ**, l'outil d'analyse de la Draft de la NFL, en production pour la Draft 2027.
- Comme pipeline de carrière : plus de 75 participants (page NFL) à plus de 100 (AWS) ont été recrutés par des équipes, la ligue ou des organisations sportives.

**Calendrier (texte Kaggle fourni)** : début 6 oct. 2026 ; **soumission finale 6 janv. 2027, 23h59 UTC** ; jugement 7–25 janv. ; résultats annoncés vers le 26 janv.

---

## 2. Ce que l'organisateur a dit (Mike Lopez, directeur du football data & analytics de la NFL)

1. **Aller en profondeur sur un seul groupe de postes.** Il ne s'attend pas à un algorithme unique pour tous : « le football ne marche pas comme ça ».
2. **Les résultats nuls sont acceptables.** Il anticipe que beaucoup trouveront que le Combine ne prédit rien. Il ne veut pas que les participants **« tordent » leurs analyses** pour trouver un groupe ou un joueur qui colle. Il demande de se concentrer sur **le processus et l'idée plus que sur la force de la relation**.
3. **Un résultat nul bien construit a de la valeur** : il évite aux équipes de courir après un faux signal.
4. **L'idée centrale** : superposer tous les receveurs sur le même exercice, déterminer qui l'exécute bien, puis regarder, quand ils jouent en NFL la même trajectoire, si quelque chose au Combine laissait deviner leur niveau.
5. **L'adéquation au schéma de jeu** (scheme fit) intéresse beaucoup les équipes : tel profil de mouvement convient-il à tel système ?
6. Le contexte : la Draft est difficile à prédire en NFL, des joueurs « passent entre les mailles » (exemple cité : le receveur Puka Nacua, choisi au 5e tour en 2023, qui a battu des records de recrue).

---

## 3. Leçons des gagnants récents

- **2026** : Lucca Ferraz (Rice University), en solo, a gagné avec une **nouvelle métrique nommée** qui mesure l'impact d'un défenseur en couverture, même sans statistique traditionnelle.
- **2025** : une équipe étudiante de NYU a gagné en piste Undergraduate, avec un projet sur les indices de couverture avant le snap.
- **2024** : « Uncovering Missed Tackle Opportunities » (nouvelle métrique sur les plaquages ratés).
- **Constante** : les gagnants proposent une **métrique nouvelle, nommée, claire et utile à un entraîneur ou à un bureau de recrutement**, appuyée par des données solides et très bien présentée.

**Conséquence pour nous :** viser une métrique de mouvement originale, avec un nom parlant, expliquée en une phrase, démontrée sur un périmètre étroit, et comparée honnêtement aux mesures classiques.

---

## 4. Conséquences directes sur la stratégie du projet

1. **Choisir UN groupe de postes** parmi les cinq (WR, TE, DB, OL, DL), puis **un ou deux exercices** précis.
2. **Exploiter la standardisation des exercices** : alignement, superposition et comparaison des trajectoires entre joueurs sur un même exercice.
3. **Relier à la performance NFL « en début de carrière »** (premières saisons), en tenant compte du volume de jeu et du contexte.
4. **Prévoir un plan B honnête** : si la relation est faible ou nulle, on la présente comme telle, avec une analyse rigoureuse (puissance statistique, intervalles de confiance). Ne **jamais** chercher le sous-groupe ou la métrique « qui marche » après coup (p-hacking).
5. **Donner un nom à la métrique** et la rendre réutilisable chaque année sur les nouveaux prospects.
6. **Si possible, une lecture « schéma de jeu »** : à quel type de rôle ou de système le profil correspond-il ? (seulement si les données de contexte le permettent).

---

## 5. Données : ce que l'agent doit vérifier lui-même en Phase 1

- Les statistiques universitaires sont-elles réellement dans les fichiers ? Pour quels joueurs ?
- Quels exercices existent par groupe de postes, et combien de joueurs par exercice et par classe (2023, 2024, 2025) ?
- Quelles informations de contexte existent sur les exercices (type, trajectoire, consigne) et sur les jeux de match (type de jeu, rôle, adversaire) ?
- La performance NFL est-elle déjà fournie sous forme de mesure, ou faut-il la construire à partir du tracking de match ?
- Comment relier un joueur du Combine à ses matchs NFL (clé), et quel est le taux d'appariement ?

---

## 6. À confirmer sur Kaggle (copier-coller du texte des onglets)

1. **Rules** : éligibilité d'un étudiant du Togo, règles d'équipe, règles sur le partage de code et de données, exigences de publication du notebook, soumissions multiples, utilisation de données externes.
2. **Data** : liste des fichiers, dictionnaire des variables, taille totale.
3. **Prizes / Tracks** : répartition de la cagnotte, critères de chaque piste.
4. **Submission** : lieu et format de dépôt du writeup (sur Kaggle), titre, résumé, pièces jointes.

---

## Sources
- AWS for M&E Blog, « NFL and AWS Big Data Bowl will bridge the gap from college to the pros » (11 nov. 2026) : https://aws.amazon.com/blogs/media/nfl-and-aws-big-data-bowl-will-bridge-the-gap-from-college-to-the-pros/
- NFL.com, « Big Data Bowl returns, powered by AWS » : https://www.nfl.com/news/big-data-bowl-returns-powered-by-aws
- NFL Football Operations, page Big Data Bowl : https://operations.nfl.com/gameday/analytics/big-data-bowl
- Let's Data Science, « NFL Opens Big Data Bowl 2027 Competition » : https://letsdatascience.com/news/nfl-opens-big-data-bowl-2027-competition-36beec5a
- Sports Video Group, annonce du 8 oct. 2026 : https://www.sportsvideo.org/2026/10/08/nfl-announces-ninth-annual-big-data-bowl-powered-by-aws/
- Rice News, « From classroom to combine champion » (3 mars 2026) : https://news.rice.edu/news/2026/classroom-combine-champion-rice-student-wins-nfl-analytics-title
- NFL Football Operations, finalistes 2025 : https://edge-operations.nfl.com/gameday/analytics/big-data-bowl/2025-big-data-bowl-finalists
