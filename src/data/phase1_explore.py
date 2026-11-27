"""Script d'exploration Phase 1 (économe en RAM) + conversion Parquet."""

from __future__ import annotations

import gc
import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from src.data.io_utils import (
    csv_vers_parquet_par_morceaux,
    get_data_dir,
    get_processed_dir,
    memoire_go,
    taille_fichier_mo,
)


def main() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()

    files = sorted([p for p in data_dir.iterdir() if p.is_file()])
    print(f"=== 1. INVENTAIRE ({len(files)} fichiers) ===")
    for p in files:
        print(f"  {p.name:30s} | {taille_fichier_mo(p):8.2f} Mo")
    print(f"RAM initiale: {memoire_go():.2f} Go")

    # Conversion en Parquet des gros fichiers et fichiers de tracking/jeu
    to_parquet = [
        "combine_tracking.csv",
        "player_play.csv",
        "game_tracking_2023.csv",
        "game_tracking_2024.csv",
        "game_tracking_2025.csv",
    ]
    print("\n=== 2. CONVERSION PARQUET ===")
    for fname in to_parquet:
        csv_path = data_dir / fname
        pq_path = proc_dir / fname.replace(".csv", ".parquet")
        if pq_path.exists():
            meta = pq.read_metadata(pq_path)
            print(f"  [existe] {pq_path.name:30s} | {meta.num_rows:,} lignes | {taille_fichier_mo(pq_path):.2f} Mo")
        else:
            n = csv_vers_parquet_par_morceaux(csv_path, pq_path, chunksize=500_000)
            print(f"  [converti] {pq_path.name:28s} | {n:,} lignes | {taille_fichier_mo(pq_path):.2f} Mo | RAM={memoire_go():.2f} Go")

    # Petits fichiers : profil complet en pandas
    small_files = [
        "combine_results.csv",
        "players.csv",
        "player_career_successes.csv",
        "games.csv",
    ]
    print("\n=== 3. PETITS FICHIERS ===")
    small_dfs = {}
    for fname in small_files:
        df = pd.read_csv(data_dir / fname)
        small_dfs[fname] = df
        n_dup = int(df.duplicated().sum())
        na_cols = df.isna().sum()
        na_cols = na_cols[na_cols > 0]
        print(f"\n[{fname}] shape={df.shape}, doublons={n_dup}")
        print("  dtypes:", {c: str(t) for c, t in df.dtypes.items()})
        if not na_cols.empty:
            print("  manquants:", {k: f"{int(v)} ({100*v/len(df):.1f}%)" for k, v in na_cols.items()})
        else:
            print("  manquants: aucun")

    # Vérification des clés candidates sur petits fichiers
    print("\n=== 4. CLÉS CANDIDATES (petits fichiers) ===")
    for fname, key in [
        ("players.csv", "nfl_id"),
        ("combine_results.csv", "nfl_id"),
        ("player_career_successes.csv", "nfl_id"),
        ("games.csv", "game_id"),
    ]:
        df = small_dfs[fname]
        print(f"  {fname}: {key} unique = {df[key].is_unique} ({df[key].nunique()}/{len(df)})")

    # Stats de base petits fichiers
    print("\n=== 5. RÉSUMÉS PETITS FICHIERS ===")
    print("players draft_year:", small_dfs["players.csv"]["draft_year"].value_counts().sort_index().to_dict())
    print("players nfl_position:", small_dfs["players.csv"]["nfl_position"].value_counts().to_dict())
    print("combine_results combine_position:", small_dfs["combine_results.csv"]["combine_position"].value_counts().to_dict())
    print("games season x season_type:", small_dfs["games.csv"].groupby(["season", "season_type"]).size().to_dict())
    print("games weeks par saison:", small_dfs["games.csv"].groupby("season")["week"].agg(["min", "max", "nunique"]).to_dict("index"))

    # DuckDB sur les Parquet pour stats, manquants, exercices, jointures sans saturer la RAM
    con = duckdb.connect()
    print("\n=== 6. PROFILS PARQUET (DuckDB) ===")
    for pq_name in [f.replace(".csv", ".parquet") for f in to_parquet]:
        p = str((proc_dir / pq_name).as_posix())
        n_rows = con.execute(f"SELECT COUNT(*) FROM read_parquet('{p}')").fetchone()[0]
        cols = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{p}')").fetchall()
        print(f"  {pq_name:30s} | {n_rows:,} lignes | {len(cols)} colonnes")

    # Q1 & Q2 : Combine tracking
    ct_path = str((proc_dir / "combine_tracking.parquet").as_posix())
    print("\n=== 7. COMBINE TRACKING : ENTITY, FRÉQUENCE, EXERCICES ===")
    print("entity_type:", con.execute(f"SELECT entity_type, COUNT(*) FROM read_parquet('{ct_path}') GROUP BY 1").fetchall())
    print("draft_year:", con.execute(f"SELECT draft_year, COUNT(DISTINCT nfl_id), COUNT(*) FROM read_parquet('{ct_path}') GROUP BY 1 ORDER BY 1").fetchall())
    drills = con.execute(f"""
        SELECT drill_type, drill_name, COUNT(DISTINCT nfl_id) AS n_players, COUNT(DISTINCT event_id) AS n_events
        FROM read_parquet('{ct_path}')
        GROUP BY 1, 2
        ORDER BY n_players DESC, drill_type, drill_name
    """).fetchdf()
    print(f"Nombre total de (drill_type, drill_name) distincts: {len(drills)}")
    print(drills.head(30).to_string(index=False))

    # Fréquence Combine tracking (dt entre frames consécutives d'un même event_id/nfl_id/attempt)
    dt_combine = con.execute(f"""
        WITH t AS (
            SELECT event_id, nfl_id, attempt,
                   epoch(CAST(time AS TIMESTAMP)) - LAG(epoch(CAST(time AS TIMESTAMP)))
                   OVER (PARTITION BY event_id, nfl_id, attempt ORDER BY time) AS dt
            FROM read_parquet('{ct_path}')
            WHERE entity_type = 'PLAYER'
        )
        SELECT ROUND(dt, 2) AS dt_s, COUNT(*) AS n
        FROM t
        WHERE dt IS NOT NULL
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 10
    """).fetchdf()
    print("\nCombine dt (secondes, top 10):")
    print(dt_combine.to_string(index=False))

    # Bornes physiques Combine tracking
    bounds_ct = con.execute(f"""
        SELECT MIN(x) AS min_x, MAX(x) AS max_x, MIN(y) AS min_y, MAX(y) AS max_y,
               MIN(s) AS min_s, MAX(s) AS max_s, SUM(CASE WHEN s > 13 THEN 1 ELSE 0 END) AS s_gt_13,
               MIN(a) AS min_a, MAX(a) AS max_a,
               SUM(CASE WHEN x IS NULL THEN 1 ELSE 0 END) AS na_x,
               SUM(CASE WHEN s IS NULL THEN 1 ELSE 0 END) AS na_s
        FROM read_parquet('{ct_path}')
    """).fetchdf()
    print("\nBornes combine_tracking:")
    print(bounds_ct.to_string(index=False))

    # Q3 : Game tracking saisons et bornes
    print("\n=== 8. GAME TRACKING (2023-2025) ===")
    for yr in [2023, 2024, 2025]:
        gp = str((proc_dir / f"game_tracking_{yr}.parquet").as_posix())
        res = con.execute(f"""
            SELECT COUNT(*) AS n_rows,
                   COUNT(DISTINCT game_id) AS n_games,
                   COUNT(DISTINCT nfl_id) AS n_players,
                   MIN(x) AS min_x, MAX(x) AS max_x,
                   MIN(y) AS min_y, MAX(y) AS max_y,
                   MAX(s) AS max_s,
                   SUM(CASE WHEN s > 13 THEN 1 ELSE 0 END) AS s_gt_13,
                   SUM(CASE WHEN o IS NULL THEN 1 ELSE 0 END) AS na_o
            FROM read_parquet('{gp}')
        """).fetchdf()
        print(f"  Saison {yr}:", res.to_dict(orient="records")[0])

    # Q4 : Appariement Combine <-> NFL
    print("\n=== 9. APPARIEMENT COMBINE <-> NFL ===")
    pp_path = str((proc_dir / "player_play.parquet").as_posix())
    gt_union = " UNION ".join(
        [f"SELECT DISTINCT nfl_id FROM read_parquet('{(proc_dir / f'game_tracking_{yr}.parquet').as_posix()}')" for yr in [2023, 2024, 2025]]
    )
    players_p = str((data_dir / "players.csv").as_posix())
    cr_p = str((data_dir / "combine_results.csv").as_posix())
    pcs_p = str((data_dir / "player_career_successes.csv").as_posix())

    match_stats = con.execute(f"""
        WITH p AS (SELECT DISTINCT nfl_id FROM read_csv_auto('{players_p}')),
             cr AS (SELECT DISTINCT nfl_id FROM read_csv_auto('{cr_p}')),
             ct AS (SELECT DISTINCT nfl_id FROM read_parquet('{ct_path}') WHERE entity_type = 'PLAYER'),
             pp AS (SELECT DISTINCT nfl_id FROM read_parquet('{pp_path}')),
             gt AS ({gt_union}),
             pcs AS (SELECT DISTINCT nfl_id FROM read_csv_auto('{pcs_p}') WHERE career_offensive_snaps + career_defensive_snaps > 0)
        SELECT
            (SELECT COUNT(*) FROM p) AS n_players_csv,
            (SELECT COUNT(*) FROM cr) AS n_combine_results,
            (SELECT COUNT(*) FROM ct) AS n_combine_tracking,
            (SELECT COUNT(*) FROM pp) AS n_player_play,
            (SELECT COUNT(*) FROM gt) AS n_game_tracking,
            (SELECT COUNT(*) FROM pcs) AS n_career_snaps_gt0,
            (SELECT COUNT(*) FROM ct INNER JOIN gt USING (nfl_id)) AS n_ct_and_gt,
            (SELECT COUNT(*) FROM ct INNER JOIN pp USING (nfl_id)) AS n_ct_and_pp,
            (SELECT COUNT(*) FROM cr INNER JOIN gt USING (nfl_id)) AS n_cr_and_gt
    """).fetchdf()
    print(match_stats.to_string(index=False))

    # Q5 : Tableau croisé groupe de postes x exercice x classe de Draft (Combine ET NFL game tracking)
    print("\n=== 10. EFFECTIFS PAR GROUPE DE POSTES x EXERCICE x CLASSE (Combine + Game Tracking) ===")
    cross = con.execute(f"""
        WITH gt AS ({gt_union}),
             ct AS (SELECT DISTINCT nfl_id, draft_year, drill_type, drill_name FROM read_parquet('{ct_path}') WHERE entity_type = 'PLAYER'),
             cr AS (SELECT nfl_id, combine_position FROM read_csv_auto('{cr_p}'))
        SELECT cr.combine_position, ct.drill_type, ct.drill_name,
               COUNT(DISTINCT CASE WHEN ct.draft_year = 2023 THEN ct.nfl_id END) AS y2023,
               COUNT(DISTINCT CASE WHEN ct.draft_year = 2024 THEN ct.nfl_id END) AS y2024,
               COUNT(DISTINCT CASE WHEN ct.draft_year = 2025 THEN ct.nfl_id END) AS y2025,
               COUNT(DISTINCT ct.nfl_id) AS total_combine_and_nfl
        FROM ct
        INNER JOIN gt USING (nfl_id)
        LEFT JOIN cr USING (nfl_id)
        GROUP BY 1, 2, 3
        ORDER BY total_combine_and_nfl DESC, cr.combine_position, ct.drill_name
    """).fetchdf()
    cross.to_csv(proc_dir / "phase1_cross_counts.csv", index=False)
    print(f"Total combinaisons (poste x drill): {len(cross)}")
    print(cross.head(30).to_string(index=False))

    # Q6 : Aperçu des colonnes de performance dans player_play
    print("\n=== 11. PLAYER_PLAY : COUVERTURE DES MÉTRIQUES ===")
    pp_summary = con.execute(f"""
        SELECT COUNT(*) AS total_rows,
               COUNT(DISTINCT nfl_id) AS n_players,
               COUNT(DISTINCT game_id) AS n_games,
               SUM(CASE WHEN route_ran IS NOT NULL THEN 1 ELSE 0 END) AS n_routes,
               SUM(CASE WHEN separation_at_pass_forward IS NOT NULL THEN 1 ELSE 0 END) AS n_sep,
               SUM(CASE WHEN cushion IS NOT NULL THEN 1 ELSE 0 END) AS n_cushion,
               SUM(CASE WHEN target = TRUE THEN 1 ELSE 0 END) AS n_targets,
               SUM(CASE WHEN pressure_allowed IS NOT NULL THEN 1 ELSE 0 END) AS n_pressure_allowed,
               SUM(CASE WHEN player_get_off IS NOT NULL THEN 1 ELSE 0 END) AS n_get_off,
               SUM(CASE WHEN coverage_assignment IS NOT NULL THEN 1 ELSE 0 END) AS n_cov_assign
        FROM read_parquet('{pp_path}')
    """).fetchdf()
    print(pp_summary.to_string(index=False))

    print(f"\nRAM finale: {memoire_go():.2f} Go")


if __name__ == "__main__":
    main()
