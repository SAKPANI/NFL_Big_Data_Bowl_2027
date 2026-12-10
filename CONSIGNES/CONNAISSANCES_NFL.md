# CONNAISSANCES NFL — Ce que tu dois maîtriser avant de toucher aux données

> À lire APRÈS `CAHIER_DES_CHARGES.md`, AVANT `SKILLS_TECHNIQUES.md`.
> Objectif : que tu raisonnes comme un analyste football, pas seulement comme un data scientist. Le jury est composé d'analystes des équipes NFL : si ta métrique n'a pas de sens football, elle sera rejetée même si le calcul est juste.
> Les éléments marqués **(à vérifier)** sont des repères issus des éditions précédentes ou de connaissances générales : confirme-les dans les données et le dictionnaire de variables fournis.

---

## 1. Le football américain en 2 minutes

- Deux équipes de **11 joueurs** s'affrontent sur un terrain de 100 yards (+ 2 zones d'en-but de 10 yards). 1 yard ≈ 0,914 m.
- L'équipe en possession du ballon est l'**attaque** (offense) ; l'autre est la **défense**. Chaque action s'appelle un **jeu (play)**, qui commence au **snap** (le centre passe le ballon au quarterback).
- L'attaque a **4 essais (downs)** pour avancer de **10 yards** ; si elle réussit, elle obtient 4 nouveaux essais.
- Un jeu est soit une **passe** (le quarterback lance à un receveur), soit une **course** (un porteur reçoit le ballon et court).
- La **ligne de mêlée** (line of scrimmage) sépare les deux équipes avant le snap. Les linemen s'affrontent juste là, en un contre un, pendant que receveurs et défenseurs arrière courent sur le terrain.
- Une saison régulière NFL compte 17 matchs par équipe sur 18 semaines **(à vérifier)**, suivie des playoffs.
- **Repère temps :** un jeu dure environ 4 à 6 secondes. Un sprint de receveur ou un duel de linemen se joue en quelques dixièmes de seconde, donc à 10 Hz on n'a que quelques dizaines de points par action.

---

## 2. Les postes et ce qu'ils demandent physiquement

### Attaque
| Poste | Rôle | Qualités de mouvement clés |
|---|---|---|
| **QB** (quarterback) | Lance le ballon, dirige l'attaque | Mobilité dans la poche, esquive, rapidité de réaction |
| **RB** (running back) | Court avec le ballon, reçoit parfois | Accélération, changement de direction, vitesse de pointe |
| **WR** (wide receiver) | Court des trajectoires pour attraper les passes | Départ explosif, changement de direction, freinage et relance, vitesse de pointe, séparation du défenseur |
| **TE** (tight end) | Hybride : bloque et reçoit | Mélange de force et de vitesse |
| **OL** (offensive line : C, G, T) | Protègent le QB et ouvrent des couloirs de course | Première étape explosive, équilibre, agilité latérale, base solide |

### Défense
| Poste | Rôle | Qualités de mouvement clés |
|---|---|---|
| **DL** (defensive line : DT, DE) | Mettent la pression sur le QB, arrêtent la course | Explosion au snap, force, rapidité des mains et des pieds |
| **EDGE** (rushers extérieurs, DE/OLB) | Passe-rush depuis l'extérieur | Explosion, courbe de contournement, changement de direction |
| **LB** (linebackers) | Polyvalents : course, couverture, pression | Vitesse de réaction, poursuite, changement de direction |
| **CB** (cornerbacks) | Couvrent les receveurs | Fluidité des hanches, freinage et relance, vitesse, réaction à la trajectoire du receveur |
| **S** (safeties) | Dernier rempart, couverture en profondeur | Vitesse, lecture du jeu, angles de poursuite |

### Équipes spéciales
K (botteur), P (puntier), longs snappers, retourneurs. Rarement concernés par ce type d'analyse.

**Important :** à l'intérieur d'un même poste, les rôles varient (ex. receveur « slot » dans l'axe vs receveur extérieur ; DT vs EDGE). Ne fusionne pas des rôles différents sans le justifier.

---

## 3. Le NFL Scouting Combine et ses exercices

**Qu'est-ce que c'est ?** Un événement annuel à **Indianapolis** (fin février / début mars) où les meilleurs joueurs universitaires, les **prospects**, sont évalués par les équipes avant la **Draft** (sélection des nouveaux joueurs, en avril, 7 tours). Les prospects passent des tests physiques, des exercices spécifiques à leur poste, des examens médicaux et des entretiens.

### Les exercices classiques et ce qu'ils mesurent
| Exercice | Description | Ce que ça mesure |
|---|---|---|
| **40-yard dash** | Sprint en ligne droite de 40 yards (~36,6 m) ; on note le temps total et souvent le temps à 10 yards (« 10-yard split ») | Explosion de départ (10 premiers yards) et vitesse de pointe (le reste) |
| **3-cone drill** (L-drill) | Parcours en L autour de 3 cônes espacés de 5 yards, avec changements de direction serrés | Agilité, changement de direction, fluidité des virages |
| **Short shuttle (20-yard shuttle / 5-10-5)** | Départ au milieu, 5 yards d'un côté, 10 yards de l'autre, retour au point de départ | Agilité latérale, freinage et relance |
| **Vertical jump** | Saut vertical | Puissance explosive des jambes |
| **Broad jump** | Saut en longueur sans élan | Puissance horizontale |
| **Bench press** | Répétitions à 225 lb | Force et endurance du haut du corps |
| **Exercices de poste** (position drills) | Ex. trajectoires de receveurs, pédalage arrière des cornerbacks, première étape des linemen | Gestes propres au poste |

**Limites des mesures classiques (c'est tout l'intérêt de la compétition) :** le chronomètre ne donne qu'un chiffre (le temps total) alors que deux joueurs peuvent obtenir le même temps avec des profils de mouvement très différents (accélération forte puis plafonnement, ou départ lent puis grande vitesse). Le tracking à 10 Hz montre **comment** le joueur se déplace pendant l'exercice.

**Biais propres au Combine à garder en tête :**
- Certains joueurs, souvent les mieux classés, **ne font pas tous les exercices** (ils les passent ou les réservent à leur « pro day »). Les données manquantes ne sont donc pas aléatoires.
- L'exercice est **individuel et sans adversaire** : aucune réaction à un autre joueur, contrairement au match.
- Les conditions (surface, fatigue, motivation, un seul essai retenu ou plusieurs) varient.

---

## 4. Le tracking : ce qu'on mesure

- La NFL utilise le système **Next Gen Stats** : des puces RFID Zebra placées dans les épaulières enregistrent la position des joueurs (et du ballon en match) toutes les **0,1 seconde** (10 Hz), au Combine comme en match.
- **Au Combine 2027 (sources publiques, voir `FAITS_COMPETITION.md`) :** chaque groupe de postes fait plus de dix exercices **standardisés** (tous les receveurs d'une classe courent la même trajectoire avec la même consigne). Cette standardisation permet de **superposer et comparer** les courses de tous les joueurs. Les données couvrent les classes 2023, 2024 et 2025 et cinq groupes de postes : WR, TE, DB, OL, DL.
- Dans les éditions précédentes du Big Data Bowl, les colonnes typiques étaient : position sur le terrain (`x`, `y`), vitesse (`s`), accélération (`a`), distance parcourue (`dis`), orientation du corps (`o`), direction de déplacement (`dir`), numéro de frame, identifiant du joueur, identifiant du jeu, poste, équipe **(à vérifier pour l'édition 2027 dans le dictionnaire de variables)**.
- Dans les éditions précédentes, le terrain était repéré avec **x de 0 à 120** (incluant les zones d'en-but) et **y de 0 à ~53,3 yards**, et les données étaient parfois **standardisées pour que l'attaque aille toujours dans le même sens** **(à vérifier)**. Pour les données du Combine, le repère peut être différent (exercice sur terrain d'entraînement) : lis la documentation avant de calculer quoi que ce soit.
- **Unités :** yards pour les distances, yards/seconde pour la vitesse, yards/s² pour l'accélération, degrés pour les angles **(à vérifier)**. Une confusion d'unités ou de repère est une source d'erreur fréquente.
- Certaines valeurs de vitesse ou d'accélération fournies sont déjà lissées ou calculées par le système ; compare-les à tes propres calculs.

---

## 5. Comment le « jeu » se traduit en mesure de performance

Voici des exemples de mesures utilisées en analyse football. Pour 2027, **n'utilise que celles que les données de match fournies permettent de calculer**.

| Poste / situation | Exemples de mesures de performance |
|---|---|
| Receveurs | Séparation du défenseur le plus proche au moment de la passe ou de la réception ; vitesse à la sortie d'un virage ; temps pour créer de l'espace ; gain après réception |
| Cornerbacks / safeties (couverture) | Distance au receveur dans le temps ; capacité à rester collé après un changement de direction ; réaction à la passe |
| Linemen offensifs | Temps pendant lequel la poche reste intacte ; résistance à la pression ; efficacité du blocage sur les courses |
| Linemen défensifs / EDGE | Temps pour atteindre le passeur ; vitesse de la première étape après le snap ; pression générée |
| Running backs | Vitesse après la prise du ballon ; yards gagnés au-delà de l'attendu ; capacité à éviter les défenseurs |
| Linebackers | Vitesse de réaction, angle et rapidité de poursuite jusqu'au porteur |

**Idée clé :** une bonne métrique de performance se mesure **par action** et **ajustée au contexte**, pas seulement en cumul. Un joueur qui joue plus de snaps a plus d'occasions, pas forcément plus de talent.

---

## 6. Pourquoi la performance en NFL est difficile à mesurer (pièges à connaître)

1. **Rôle et schéma** : un joueur peut être excellent mais utilisé différemment (ex. receveur de leurres, défenseur contre le meilleur receveur adverse). La performance dépend des consignes de l'entraîneur.
2. **Coéquipiers et adversaires** : une protection solide aide le QB ; une défense dominante réduit les chances d'un receveur. Isoler l'effet d'un joueur est délicat.
3. **Volume de jeu inégal** : beaucoup de prospects jouent peu, voire pas du tout. On manque de données pour eux.
4. **Biais de sélection (survivant)** : ceux qui jouent assez pour être mesurés sont ceux qui ont déjà réussi à convaincre leur équipe. Les ignorer fausse les conclusions.
5. **Blessures et trajectoires de carrière** : une blessure, un changement de poste ou d'équipe modifient la performance sans lien avec le Combine.
6. **Petit échantillon par poste** : peu de joueurs par poste et par exercice. Prudence statistique obligatoire.
7. **Délai** : le Combine a lieu avant la carrière NFL ; le joueur évolue ensuite (physiquement et techniquement). Le lien est probabiliste, pas déterministe.
8. **Bruit de mesure** : un temps de 40 yards ou un parcours de tracking contient du bruit ; un même joueur peut varier d'un essai à l'autre.

---

## 7. Ce que veulent vraiment les équipes (angle « utilité » noté à 30 %)

- Un outil **simple et lisible** pour comparer deux prospects du même poste.
- Une information **complémentaire** aux chiffres déjà connus : « ce joueur a le même 40 yards qu'un autre, mais sa décélération/son changement de direction est bien meilleur, et c'est lié à sa performance en match ».
- Une aide à **repérer les talents sous-estimés** et à **éviter les mauvaises surprises** (joueur rapide en ligne droite mais lent dans les virages, par exemple).
- Une métrique **robuste** (fiable d'un essai à l'autre) et **interprétable** (on sait dire pourquoi un joueur est bien ou mal noté).
- Une méthode **réutilisable chaque année** sur les nouveaux prospects, avec des limites clairement indiquées.

---

## 8. Glossaire express

- **Snap** : début du jeu. **Down** : essai (il y en a 4 pour avancer de 10 yards).
- **Line of scrimmage** : ligne de mêlée. **Pocket (poche)** : zone protégée autour du QB par les linemen.
- **Route** : trajectoire d'un receveur. **Cut** : virage brusque d'un receveur pour perdre son défenseur.
- **Séparation** : distance entre un receveur et le défenseur le plus proche.
- **Coverage** : couverture défensive des receveurs. **Man** : un défenseur suit un receveur. **Zone** : un défenseur couvre un espace.
- **Pass rush** : défenseurs qui foncent sur le QB. **Pressure** : QB gêné par la défense.
- **Sack** : QB plaqué avant d'avoir lancé.
- **Blitz** : défenseurs supplémentaires envoyés sur le QB.
- **Rookie** : joueur en première saison NFL (recrue de la Draft).
- **Draft** : sélection des nouveaux joueurs par les équipes, en avril. **Prospect** : joueur universitaire éligible à la Draft.
- **Pro day** : séance de tests organisée par l'université du joueur, en plus du Combine.
- **Snap count** : nombre d'actions jouées par un joueur (mesure de son temps de jeu).
- **Next Gen Stats (NGS)** : système de tracking de la NFL.
- **Big Data Bowl (BDB)** : compétition annuelle d'analyse de la NFL, hébergée sur Kaggle.

---

## 9. Ce que tu dois faire de ces connaissances

1. **Avant la Phase 1** : lis ce document, puis confronte-le à ce que contiennent réellement les fichiers. Note dans `reports/journal.md` les points « à vérifier » que tu as confirmés ou infirmés.
2. **Au moment du choix du périmètre** : explique ton choix en termes football (« les receveurs, parce que le freinage et la relance sont déterminants pour créer de la séparation »), pas seulement en termes d'effectif.
3. **En construisant les métriques** : demande-toi toujours « un scout comprendrait-il ce que ça mesure, et à quoi ça lui sert ? ».
4. **En interprétant les résultats** : vérifie que l'effet trouvé a un sens physique et tactique. Un résultat statistiquement fort mais absurde pour un entraîneur est probablement un artefact.
5. **En rédigeant** : utilise le vocabulaire football avec justesse, et explique chaque terme technique en une phrase pour le lecteur.
6. **Si tu n'es pas sûr d'une règle ou d'un terme football**, dis-le et demande, plutôt que d'inventer.
