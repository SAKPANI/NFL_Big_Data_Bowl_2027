"""Phase 2 — EDA ciblée sur le périmètre validé : WR (Combine tracking + NFL REG)."""

from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from src.data.io_utils import get_data_dir, get_processed_dir


def main() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()
    con = duckdb.connect()

    ct_p = (proc_dir / "combine_tracking.parquet").as_posix()
    pp_p = (proc_dir / "player_play.parquet").as_posix()
    cr_p = (data_dir / "combine_results.csv").as_posix()
    pl_p = (data_dir / "players.csv").as_posix()
    g_p = (data_dir / "games.csv").as_posix()

    # 1. Exercices WR dans combine_tracking
    print("=== 1. EXERCICES WR DANS COMBINE TRACKING ===")
    wr_drills = con.execute(f"""
        SELECT ct.drill_type, ct.drill_name,
               COUNT(DISTINCT ct.nfl_id) AS n_wr,
               COUNT(DISTINCT ct.event_id) AS n_events,
               COUNT(DISTINCT (ct.nfl_id, ct.attempt)) AS n_player_attempts,
               ROUND(AVG(cnt_frames), 1) AS avg_frames,
               MIN(cnt_frames) AS min_frames,
               MAX(cnt_frames) AS max_frames
        FROM (
            SELECT ct.*, COUNT(*) OVER (PARTITION BY ct.event_id, ct.nfl_id, ct.attempt) AS cnt_frames
            FROM read_parquet('{ct_p}') ct
            INNER JOIN read_csv_auto('{cr_p}') cr USING (nfl_id)
            WHERE cr.combine_position = 'WR' AND ct.entity_type = 'PLAYER'
        ) ct
        GROUP BY 1, 2
        ORDER BY n_wr DESC, n_events DESC
    """).fetchdf()
    print(wr_drills.to_string(index=False))

    # 2. Joueurs avec >= 2 essais sur un même exercice WR
    print("\n=== 2. ESSAIS MULTIPLES PAR WR ET EXERCICE ===")
    multi = con.execute(f"""
        WITH per_p AS (
            SELECT ct.drill_name, ct.nfl_id, COUNT(DISTINCT ct.event_id) AS n_ev
            FROM read_parquet('{ct_p}') ct
            INNER JOIN read_csv_auto('{cr_p}') cr USING (nfl_id)
            WHERE cr.combine_position = 'WR' AND ct.entity_type = 'PLAYER'
            GROUP BY 1, 2
        )
        SELECT drill_name,
               COUNT(*) AS total_wr,
               SUM(CASE WHEN n_ev >= 2 THEN 1 ELSE 0 END) AS wr_ge_2_essais
        FROM per_p
        GROUP BY 1
        ORDER BY wr_ge_2_essais DESC, total_wr DESC
    """).fetchdf()
    print(multi.to_string(index=False))

    # 3. Comparaison vitesse/accélération fournies vs Savitzky-Golay sur échantillon WR
    sample_ct = con.execute(f"""
        SELECT ct.event_id, ct.nfl_id, ct.drill_name, ct.time, ct.x, ct.y, ct.s, ct.a
        FROM read_parquet('{ct_p}') ct
        INNER JOIN read_csv_auto('{cr_p}') cr USING (nfl_id)
        WHERE cr.combine_position = 'WR'
          AND ct.entity_type = 'PLAYER'
          AND ct.drill_name IN ('CURL_ROUTE_RIGHT', 'COMEBACK_ROUTE_RIGHT', 'DAGGER_ROUTE_LEFT')
        ORDER BY ct.event_id, ct.time
    """).fetchdf()

    print("\n=== 3. COMPARAISON S/A FOURNIS VS SAVGOL (5, 7, 9) ===")
    for win in [5, 7, 9]:
        s_diffs, a_diffs, s_corrs, a_corrs = [], [], [], []
        for _, grp in sample_ct.groupby("event_id"):
            if len(grp) < win:
                continue
            vx = savgol_filter(grp["x"].to_numpy(float), win, 2, deriv=1, delta=0.1)
            vy = savgol_filter(grp["y"].to_numpy(float), win, 2, deriv=1, delta=0.1)
            ax = savgol_filter(grp["x"].to_numpy(float), win, 2, deriv=2, delta=0.1)
            ay = savgol_filter(grp["y"].to_numpy(float), win, 2, deriv=2, delta=0.1)
            s_calc = np.hypot(vx, vy)
            a_calc = np.hypot(ax, ay)
            if np.std(grp["s"]) > 0 and np.std(s_calc) > 0:
                s_corrs.append(np.corrcoef(grp["s"], s_calc)[0, 1])
                s_diffs.append(np.mean(np.abs(grp["s"] - s_calc)))
            if np.std(grp["a"]) > 0 and np.std(a_calc) > 0:
                a_corrs.append(np.corrcoef(grp["a"], a_calc)[0, 1])
                a_diffs.append(np.mean(np.abs(grp["a"] - a_calc)))
        print(f"  win={win}: corr(s)={np.mean(s_corrs):.4f} (MAE={np.mean(s_diffs):.3f}) | corr(a)={np.mean(a_corrs):.4f} (MAE={np.mean(a_diffs):.3f})")

    # 4. Couverture des routes et séparation en NFL REG pour les WR
    print("\n=== 4. ROUTES ET SÉPARATION EN NFL REG (WR) ===")
    routes_reg = con.execute(f"""
        SELECT pp.route_ran,
               COUNT(*) AS n_plays,
               COUNT(DISTINCT pp.nfl_id) AS n_wr,
               SUM(CASE WHEN pp.separation_at_pass_forward IS NOT NULL THEN 1 ELSE 0 END) AS n_sep,
               ROUND(AVG(pp.separation_at_pass_forward), 2) AS mean_sep,
               SUM(CASE WHEN pp.target = TRUE THEN 1 ELSE 0 END) AS n_targets
        FROM read_parquet('{pp_p}') pp
        INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
        INNER JOIN read_csv_auto('{cr_p}') cr USING (nfl_id)
        WHERE g.season_type = 'REG' AND cr.combine_position = 'WR' AND pp.route_ran IS NOT NULL
        GROUP BY 1
        ORDER BY n_plays DESC
    """).fetchdf()
    print(routes_reg.to_string(index=False))

    # 5. Biais de sélection WR : inclus (sep >= 30 en REG) vs exclus
    print("\n=== 5. BIAIS DE SÉLECTION WR (sep_reg >= 30 vs < 30) ===")
    sel = con.execute(f"""
        WITH wr_reg AS (
            SELECT pp.nfl_id,
                   SUM(CASE WHEN pp.separation_at_pass_forward IS NOT NULL THEN 1 ELSE 0 END) AS n_sep
            FROM read_parquet('{pp_p}') pp
            INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
            WHERE g.season_type = 'REG'
            GROUP BY 1
        )
        SELECT CASE WHEN COALESCE(w.n_sep, 0) >= 30 THEN 'Inclus (sep>=30)' ELSE 'Exclus (sep<30)' END AS groupe,
               COUNT(*) AS n_wr,
               ROUND(AVG(cr.combine_height), 2) AS height,
               ROUND(AVG(cr.combine_weight), 1) AS weight,
               ROUND(AVG(cr.forty), 3) AS forty,
               ROUND(AVG(cr.ngs_athleticism_score), 1) AS ngs_ath,
               ROUND(AVG(p.draft_overall_pick), 1) AS avg_pick,
               SUM(CASE WHEN p.draft_overall_pick IS NULL THEN 1 ELSE 0 END) AS n_udfa
        FROM read_csv_auto('{cr_p}', nullstr='NA') cr
        INNER JOIN read_csv_auto('{pl_p}', nullstr='NA') p USING (nfl_id)
        LEFT JOIN wr_reg w USING (nfl_id)
        WHERE cr.combine_position = 'WR'
        GROUP BY 1
    """).fetchdf()
    print(sel.to_string(index=False))


if __name__ == "__main__":
    main()
