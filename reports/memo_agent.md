# Mémo Agent (≈20 lignes)

## Mission
Relier le mouvement des prospects mesuré à 10 Hz au NFL Combine à leurs performances en match de saison régulière NFL.

## Livrable
Write‑up ≤ 2000 mots, < 10 figures/tableaux, notebook Kaggle public.

## Grille de notation
Football 30 % | Data Science 30 % | Écriture 20 % | Visualisation 20 %.

## Règles non négociables (7)
1️⃣ Mémoire ≤ 8 Go → lecture par colonnes, conversion Parquet, traitement joueur par joueur.
2️⃣ Crédit limité → sorties ≤ 30 lignes, éviter relances inutiles, tester sur échantillon.
3️⃣ Pas d’invention → pas de colonnes, chiffres ou règles non vérifiés.
4️⃣ Pas de p‑hacking / fuite → hypothèses pré‑définies, corrections multiples.
5️⃣ Résultat nul accepté → pas de forçage des conclusions.
6️⃣ Arrêts obligatoires → après Phase 1 (choix périmètre) et avant version finale.
7️⃣ Arrêt immédiat → décision ambiguous, résultat suspect, erreur bloquante après 2 essais, doute règle.

## Contexte NFL & Combine
- **NFL** : ligue pro de football américain (17 matchs/équipe, draft annuelle).
- **Combine** : évaluation physique des prospects (exercices standards, tracking 10 Hz).
- **Tracking** : positions × vitesse × accélération enregistrées par puces RFID.

## Décisions prises
- `.gitignore` mis à jour pour ignorer données brutes et fichiers volumineux.
- Environnement Python 3.12 (`.venv`) + Parquet prêts (`data/processed/`).
- **Périmètre validé (STOP n°1)** : **Option A — WR** (freinage/relance au *cut* sur tracés Combine standardisés `CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT` → séparation en match `REG`).

*Ce mémo sera relu à chaque session pour garder le cap.*
