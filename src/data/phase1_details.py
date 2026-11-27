"""Vérifications complémentaires Phase 1 sur les fichiers Parquet (DuckDB)."""

from __future__ import annotations

import duckdb
from src.data.io_utils import get_data_dir, get_processed_dir


def main() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()
    con = duckdb.connect()

    ct_p = (proc_dir / "combine_tracking.parquet").as_posix()
    pp_p = (proc_dir / "player_play.parquet").as_posix()
    g_p = (data_dir / "games.csv").as_posix()
    cr_p = (data_dir / "combine_results.csv").as_posix()
    gt_paths = [(proc_dir / f"game_tracking_{yr}.parquet").as_posix() for yr in [2023, 2024, 2025]]

    print("=== 1. COMBINE TRACKING : PLAYER vs BALL ===")
    print(con.execute(f"""
        SELECT entity_type,
               COUNT(*) AS n_rows,
               COUNT(DISTINCT nfl_id) AS n_nfl_id,
               MIN(s) AS min_s, MAX(s) AS max_s,
               SUM(CASE WHEN s > 13 THEN 1 ELSE 0 END) AS s_gt_13,
               MAX(a) AS max_a
        FROM read_parquet('{ct_p}')
        GROUP BY 1
    """).fetchdf().to_string(index=False))

    print("\n=== 2. COMBINE TRACKING : DT != 0.1 ===")
    print(con.execute(f"""
        WITH t AS (
            SELECT event_id, nfl_id, attempt,
                   ROUND(epoch(CAST(time AS TIMESTAMP)) - LAG(epoch(CAST(time AS TIMESTAMP)))
                   OVER (PARTITION BY event_id, nfl_id, attempt ORDER BY time), 2) AS dt
            FROM read_parquet('{ct_p}')
            WHERE entity_type = 'PLAYER'
        )
        SELECT dt, COUNT(*) AS n
        FROM t
        WHERE dt IS NOT NULL AND dt != 0.1
        GROUP BY 1
        ORDER BY 2 DESC
        LIMIT 10
    """).fetchdf().to_string(index=False))

    print("\n=== 3. CLÉS CANDIDATES PARQUET ===")
    print("combine_tracking unique (event_id, entity_type, time)?",
          con.execute(f"SELECT COUNT(*), COUNT(DISTINCT (event_id, entity_type, time)) FROM read_parquet('{ct_p}')").fetchone())
    print("player_play unique (game_id, play_id, nfl_id)?",
          con.execute(f"SELECT COUNT(*), COUNT(DISTINCT (game_id, play_id, nfl_id)) FROM read_parquet('{pp_p}')").fetchone())

    print("\n=== 4. SAISON RÉGULIÈRE (REG) vs PRE/POST ===")
    gt_reg_union = " UNION ".join([
        f"""SELECT DISTINCT gt.nfl_id
            FROM read_parquet('{gp}') gt
            INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
            WHERE g.season_type = 'REG'"""
        for gp in gt_paths
    ])
    print("Joueurs avec game_tracking en REG:", con.execute(f"SELECT COUNT(*) FROM ({gt_reg_union})").fetchone()[0])
    print("Joueurs avec player_play en REG:", con.execute(f"""
        SELECT COUNT(DISTINCT pp.nfl_id)
        FROM read_parquet('{pp_p}') pp
        INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
        WHERE g.season_type = 'REG'
    """).fetchone()[0])

    print("\n=== 5. EFFECTIFS PAR POSTE (REG player_play) ET SEUILS DE VOLUME ===")
    pos_reg = con.execute(f"""
        WITH reg_pp AS (
            SELECT pp.nfl_id,
                   COUNT(*) AS n_plays,
                   SUM(CASE WHEN pp.route_ran IS NOT NULL THEN 1 ELSE 0 END) AS n_routes,
                   SUM(CASE WHEN pp.separation_at_pass_forward IS NOT NULL THEN 1 ELSE 0 END) AS n_sep,
                   SUM(CASE WHEN pp.target = TRUE THEN 1 ELSE 0 END) AS n_targets,
                   SUM(CASE WHEN pp.pressure_allowed IS NOT NULL THEN 1 ELSE 0 END) AS n_pass_block,
                   SUM(CASE WHEN pp.player_get_off IS NOT NULL THEN 1 ELSE 0 END) AS n_get_off,
                   SUM(CASE WHEN pp.coverage_assignment IS NOT NULL THEN 1 ELSE 0 END) AS n_cov
            FROM read_parquet('{pp_p}') pp
            INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
            WHERE g.season_type = 'REG'
            GROUP BY 1
        )
        SELECT cr.combine_position,
               COUNT(DISTINCT cr.nfl_id) AS n_combine,
               COUNT(DISTINCT r.nfl_id) AS n_reg_pp,
               SUM(CASE WHEN r.n_plays >= 100 THEN 1 ELSE 0 END) AS plays_ge_100,
               SUM(CASE WHEN r.n_routes >= 50 THEN 1 ELSE 0 END) AS routes_ge_50,
               SUM(CASE WHEN r.n_sep >= 30 THEN 1 ELSE 0 END) AS sep_ge_30,
               SUM(CASE WHEN r.n_pass_block >= 100 THEN 1 ELSE 0 END) AS pass_block_ge_100,
               SUM(CASE WHEN r.n_get_off >= 50 THEN 1 ELSE 0 END) AS get_off_ge_50,
               SUM(CASE WHEN r.n_cov >= 50 THEN 1 ELSE 0 END) AS cov_ge_50
        FROM read_csv_auto('{cr_p}') cr
        LEFT JOIN reg_pp r USING (nfl_id)
        GROUP BY 1
        ORDER BY n_combine DESC
    """).fetchdf()
    print(pos_reg.to_string(index=False))


if __name__ == "__main__":
    main()
