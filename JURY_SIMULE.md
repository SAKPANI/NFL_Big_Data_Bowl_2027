# JURY SIMULÉ — Auto-évaluation avant soumission

> À utiliser : **version 1 le 28–30 décembre**, **version finale le 1er–2 janvier**, ainsi qu'après chaque grosse étape si les crédits le permettent.
> Principe : tu changes de casquette. Tu n'es plus l'auteur, tu es un **juge sévère** qui doit départager des dizaines de soumissions. Ton rôle : trouver ce qui ferait perdre des points, puis corriger.

---

## 1. Qui sont les vrais juges

Des **analystes travaillant pour les équipes de la NFL** ou pour des fournisseurs de tracking. Ils lisent beaucoup de soumissions. Ils sont à l'aise en statistique, très au fait du football, mais ils n'ont pas le temps de décoder une écriture confuse. Ils notent de 0 à 10 sur quatre composantes.

## 2. Critères d'élimination (Passe / Échec)

Avant toute note, vérifie :
- [ ] Le writeup relie **explicitement** le tracking du Combine à la performance NFL en saison régulière.
- [ ] Le writeup est complet : markdown lisible, visuels intégrés, **notebook Kaggle public attaché**.
- [ ] L'analyse utilise **les données de tracking** (sinon non notée).
- [ ] **≤ 2 000 mots** (compter réellement).
- [ ] **Moins de 10** figures et tableaux au total (compter chaque tableau et chaque figure, y compris les sous-figures si elles sont séparées).
- [ ] Le notebook s'exécute de haut en bas sur Kaggle, sans erreur.
- [ ] La soumission respecte les règles de la piste choisie (Undergraduate/Graduate ou Open) et le règlement officiel.

Un seul « Échec » ici = priorité absolue avant tout le reste.

---

## 3. Grille de notation (0 à 10 par composante)

### A. Football (30 %)
Questions du jury :
1. Une équipe pourrait-elle **utiliser ces résultats chaque semaine** ?
2. L'analyse tient-elle compte de ce qui rend le football **complexe** (rôles, schémas, contexte, volume de jeu) ?
3. Les idées sont-elles **originales** ?

Barème indicatif :
- 0–3 : générique, aucune application claire, ignore les contraintes du football.
- 4–6 : intéressant mais difficile à utiliser, contexte football superficiel.
- 7–8 : métrique claire, application concrète, contexte bien traité.
- 9–10 : idée nouvelle, utilisable immédiatement, nuances football remarquables.

### B. Data science (30 %)
Questions du jury :
1. Le travail est-il **correct** (pas d'erreur, pas de fuite) ?
2. Les affirmations sont-elles **soutenues par les données** (incertitudes, tests, robustesse) ?
3. Les modèles sont-ils **adaptés** à la taille et à la nature des données ?
4. L'approche est-elle **innovante** ?

Barème indicatif :
- 0–3 : erreurs, conclusions non étayées, surapprentissage probable.
- 4–6 : correct mais peu de rigueur (pas d'intervalles, pas de robustesse).
- 7–8 : validation propre, incertitudes, comparaison au Combine classique, limites honnêtes.
- 9–10 : méthode élégante et solide, résultats nuls ou positifs traités avec une rigueur exemplaire.

### C. Écriture (20 %)
Questions du jury :
1. Bien écrit ? 2. Facile à suivre ? 3. **Motivation** (pourquoi cette métrique, pourquoi ce poste) clairement définie ?

Barème : 0–3 confus ; 4–6 compréhensible mais long ou technique ; 7–8 clair, structuré, motivé ; 9–10 un lecteur non expert comprend l'idée en 2 minutes.

### D. Visualisation (20 %)
Questions du jury :
1. Graphiques **accessibles** ? 2. **Précis** ? 3. **Innovants** ?

Barème : 0–3 illisibles ou trompeurs ; 4–6 corrects mais standards ; 7–8 clairs, soignés, un message par figure ; 9–10 originaux, mémorables, qui font comprendre l'idée d'un coup d'œil.

**Note globale = 0,3·A + 0,3·B + 0,2·C + 0,2·D.**

---

## 4. Procédure d'auto-évaluation (à exécuter par l'agent)

**Étape 1 — Relire comme un juge.** Lis le writeup, regarde les figures, ouvre le notebook. Note A, B, C, D chacun de 0 à 10 avec **une justification de 2 lignes** par note. Sois sévère : en cas de doute, baisse la note.

**Étape 2 — Les 5 plus gros défauts.** Liste les 5 points qui feraient perdre le plus de points, classés par impact (note perdue × poids).

**Étape 3 — Questions pièges (red team).** Réponds honnêtement :
1. Et si cette relation n'était que du bruit ? Qu'est-ce qui le prouve ou l'infirme ?
2. Un joueur est-il à la fois dans l'entraînement et dans le test ? (fuite)
3. Combien de métriques ai-je essayées avant de garder celle-ci ? Ai-je corrigé les comparaisons multiples ?
4. Le résultat survit-il à un autre seuil d'actions, un autre sous-groupe, une autre saison ?
5. La métrique est-elle **fiable** d'un essai à l'autre du même joueur ?
6. Le biais de sélection (seuls certains joueurs jouent assez en NFL) change-t-il la conclusion ?
7. Que gagne un scout par rapport au simple 40 yards ou au 3 cônes ? Où est la preuve chiffrée ?
8. Un entraîneur comprendrait-il cette métrique en 30 secondes ?
9. Qu'est-ce qui est faux, exagéré ou trop affirmé dans mon texte ?
10. Que ferait un lecteur sceptique dans la première minute ? (relire seulement le résumé et les figures)

**Étape 4 — Corriger.** Traite les 5 défauts, en commençant par les plus coûteux en points. Mets à jour le writeup, les figures, le notebook.

**Étape 5 — Réévaluer.** Recommence l'étape 1. Objectif : **chaque composante ≥ 7** et aucun critère d'élimination en échec. Si ce n'est pas atteint après 2 tours, présente la situation au propriétaire avec les options.

**Étape 6 — Test du lecteur pressé (2 minutes).** Imagine un juge qui ne lit que : le titre, le résumé, les titres de sections et les légendes de figures. Comprend-il : (1) la question, (2) la métrique, (3) le résultat, (4) l'utilité ? Si non, réécris ces éléments.

---

## 5. Contrôles factuels et d'intégrité (à faire en dernier)

- [ ] Chaque chiffre du texte correspond à une sortie du notebook (relire ligne par ligne).
- [ ] Les intervalles de confiance apparaissent sur les figures de résultats.
- [ ] Les effectifs (n) apparaissent partout où ils comptent.
- [ ] Aucune phrase ne dit « prédit », « cause » ou « prouve » si la preuve n'est que corrélationnelle.
- [ ] Les limites (petit échantillon, biais de sélection, rôle et contexte) sont expliquées honnêtement.
- [ ] Si le résultat est nul ou faible, il est présenté **comme tel**, avec la puissance statistique.
- [ ] Les termes football sont employés correctement.
- [ ] Les figures sont lisibles en niveaux de gris et pour un daltonien.
- [ ] Pas de phrase copiée d'une source : tout est reformulé et les sources externes sont citées.
- [ ] Les données brutes ne sont pas redistribuées dans le repo public.

---

## 6. Format de sortie de l'auto-évaluation

Écris le rapport dans `reports/jury_simule_vN.md` :

```
# Jury simulé vN — [date]
## Critères d'élimination : [liste des Passe / Échec]
## Notes : Football x/10 | Data science x/10 | Écriture x/10 | Visualisation x/10 | Globale x/10
## Justifications (2 lignes par note)
## 5 plus gros défauts (classés par impact)
## Corrections effectuées
## Réponses aux questions pièges
## Décision : prêt / pas prêt, et pourquoi
```

---

## 7. Règle d'or

Un bon juge récompense **une idée claire, utile, honnêtement démontrée**, pas la quantité de travail ni la complexité. Si un élément du dossier ne sert pas l'idée centrale, **supprime-le**.
