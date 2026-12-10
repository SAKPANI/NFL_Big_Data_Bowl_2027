"""Phase 3 — Construction des métriques cinématiques de cut (Combine) et de la cible NFL (séparation ajustée)."""

from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from src.data.io_utils import get_data_dir, get_processed_dir

CUT_DRILLS = ["CURL_ROUTE_RIGHT", "COMEBACK_ROUTE_RIGHT", "DAGGER_ROUTE_LEFT"]
CUT_NFL_ROUTES = ["HITCH", "IN", "OUT", "SLANT", "CORNER"]


def compute_attempt_kinematics(grp: pd.DataFrame, fenetre: int = 7, ordre: int = 2, dt: float = 0.1) -> dict | None:
    """Calcule la cinématique autour du point de cut pour un essai Combine."""
    if len(grp) < max(fenetre, 15):
        return None
    x = grp["x"].to_numpy(float)
    y = grp["y"].to_numpy(float)

    vx = savgol_filter(x, fenetre, ordre, deriv=1, delta=dt)
    vy = savgol_filter(y, fenetre, ordre, deriv=1, delta=dt)
    ax = savgol_filter(x, fenetre, ordre, deriv=2, delta=dt)
    ay = savgol_filter(y, fenetre, ordre, deriv=2, delta=dt)

    v = np.hypot(vx, vy)
    acc_tang = np.where(v > 0.5, (vx * ax + vy * ay) / np.maximum(v, 1e-6), 0.0)
    cap = np.unwrap(np.arctan2(vy, vx))
    omega = np.where(v > 1.5, np.abs(np.gradient(cap, dt)), 0.0)
    jerk = np.gradient(acc_tang, dt)

    # Début réel du mouvement : première frame avec v > 1.5 yd/s
    moving = np.where(v > 1.5)[0]
    if len(moving) < 10:
        return None
    i_start = int(moving[0])
    i_end = int(moving[-1])
    if i_end - i_start < 10:
        return None

    # Fenêtre interne pour localiser le cut principal (exclut les 5 premières et 3 dernières frames actives)
    lo = min(i_start + 5, i_end - 2)
    hi = max(lo + 1, i_end - 3)
    i_cut = lo + int(np.argmax(omega[lo:hi]))

    # Fenêtres avant/pendant/après le cut
    pre_lo = max(i_start, i_cut - 10)
    pre_hi = max(pre_lo + 1, i_cut)
    cut_lo = max(i_start, i_cut - 3)
    cut_hi = min(len(v), i_cut + 4)

    v_entry = float(np.max(v[pre_lo:pre_hi]))
    i_min = cut_lo + int(np.argmin(v[cut_lo:cut_hi]))
    v_min_cut = float(v[i_min])

    decel_lo = max(i_start, i_cut - 8)
    decel_hi = min(len(v), i_cut + 2)
    peak_decel = float(-np.min(acc_tang[decel_lo:decel_hi]))  # positif = freinage fort

    # Ré-accélération post-cut : calculée depuis la frame réelle du minimum de vitesse (i_min) jusqu'à +0,5 s
    i_post = min(len(v) - 1, i_min + 5)
    dt_post = (i_post - i_min) * dt
    v_plus_05 = float(v[i_post])
    reaccel_05 = (v_plus_05 - v_min_cut) / dt_post if dt_post > 0 else 0.0
    v_exit_05 = float(np.max(v[i_min + 1 : min(len(v), i_min + 6)])) if i_min + 1 < len(v) else v_min_cut

    speed_retention = v_exit_05 / max(v_entry, 1e-3)
    cut_sharpness = float(omega[i_cut])
    jerk_rms_cut = float(np.sqrt(np.mean(jerk[cut_lo:cut_hi] ** 2)))

    return {
        "n_frames": len(grp),
        "v_entry": v_entry,
        "v_min_cut": v_min_cut,
        "v_exit_05": v_exit_05,
        "peak_decel": peak_decel,
        "reaccel_05": reaccel_05,
        "speed_retention": speed_retention,
        "cut_sharpness": cut_sharpness,
        "jerk_rms_cut": jerk_rms_cut,
    }


def shrinkage_moyenne(valeurs: np.ndarray, effectifs: np.ndarray, moyenne_globale: float, k: float = 20.0) -> np.ndarray:
    """Empirical Bayes shrinkage vers la moyenne globale."""
    valeurs = np.asarray(valeurs, float)
    effectifs = np.asarray(effectifs, float)
    return (effectifs * valeurs + k * moyenne_globale) / (effectifs + k)


def build_phase3_datasets() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()
    con = duckdb.connect()

    ct_p = (proc_dir / "combine_tracking.parquet").as_posix()
    pp_p = (proc_dir / "player_play.parquet").as_posix()
    cr_p = (data_dir / "combine_results.csv").as_posix()
    pl_p = (data_dir / "players.csv").as_posix()
    g_p = (data_dir / "games.csv").as_posix()

    # 1. Extraction des trajectoires WR pour les 3 drills de cut
    drills_sql = ", ".join(f"'{d}'" for d in CUT_DRILLS)
    ct_df = con.execute(f"""
        SELECT ct.event_id, ct.nfl_id, ct.draft_year, ct.drill_name, ct.attempt, ct.time, ct.x, ct.y
        FROM read_parquet('{ct_p}') ct
        INNER JOIN read_csv_auto('{cr_p}', nullstr='NA') cr USING (nfl_id)
        WHERE cr.combine_position = 'WR'
          AND ct.entity_type = 'PLAYER'
          AND ct.drill_name IN ({drills_sql})
        ORDER BY ct.event_id, ct.time
    """).fetchdf()

    records = []
    for (event_id, nfl_id, draft_year, drill_name, attempt), grp in ct_df.groupby(
        ["event_id", "nfl_id", "draft_year", "drill_name", "attempt"], sort=False
    ):
        res = compute_attempt_kinematics(grp)
        if res is not None:
            res.update({
                "event_id": event_id,
                "nfl_id": int(nfl_id),
                "draft_year": int(draft_year),
                "drill_name": drill_name,
                "attempt": int(attempt),
            })
            records.append(res)

    attempts_df = pd.DataFrame(records)
    attempts_df.to_parquet(proc_dir / "wr_combine_cut_attempts.parquet", index=False)
    print(f"Essais cinématiques extraits : {len(attempts_df)} | WR uniques : {attempts_df['nfl_id'].nunique()}")

    # 2. Fiabilité inter-exercices (corrélations entre les 3 drills par WR)
    by_drill = attempts_df.groupby(["nfl_id", "drill_name"])[
        ["peak_decel", "reaccel_05", "speed_retention", "cut_sharpness", "v_entry"]
    ].mean().reset_index()
    print("\n=== FIABILITÉ INTER-EXERCICES (corrélation entre drills d'un même WR) ===")
    for col in ["peak_decel", "reaccel_05", "speed_retention", "cut_sharpness", "v_entry"]:
        piv = by_drill.pivot(index="nfl_id", columns="drill_name", values=col)
        cmat = piv.corr()
        vals = cmat.values[np.triu_indices_from(cmat.values, k=1)]
        print(f"  {col:16s} : corr moyenne inter-drills = {np.nanmean(vals):.3f} (min={np.nanmin(vals):.3f}, max={np.nanmax(vals):.3f})")

    # Agrégation par joueur (moyenne z-scorée par drill pour neutraliser les différences d'échelle entre exercices)
    feat_cols = ["v_entry", "v_min_cut", "v_exit_05", "peak_decel", "reaccel_05", "speed_retention", "cut_sharpness", "jerk_rms_cut"]
    by_drill_all = attempts_df.groupby(["nfl_id", "drill_name"])[feat_cols].mean().reset_index()
    by_drill_all.to_parquet(proc_dir / "wr_combine_drill_metrics.parquet", index=False)
    for c in feat_cols:
        by_drill_all[f"{c}_z"] = by_drill_all.groupby("drill_name")[c].transform(
            lambda s: (s - s.mean()) / max(s.std(), 1e-6)
        )
    z_cols = [f"{c}_z" for c in feat_cols]
    wr_combine_kin = by_drill_all.groupby("nfl_id")[feat_cols + z_cols].mean().reset_index()
    wr_combine_kin["n_cut_drills"] = by_drill_all.groupby("nfl_id")["drill_name"].nunique().values

    # Métrique phare simple et interprétable : Break Efficiency Index (BEI)
    # Moyenne standardisée de l'intensité de freinage (peak_decel_z) et de la relance post-cut (reaccel_05_z)
    wr_combine_kin["BEI"] = 0.5 * (wr_combine_kin["peak_decel_z"] + wr_combine_kin["reaccel_05_z"])
    wr_combine_kin.to_parquet(proc_dir / "wr_combine_features.parquet", index=False)

    # 3. Cible NFL : séparation ajustée au contexte en saison régulière (REG)
    pp_wr = con.execute(f"""
        SELECT pp.game_id, pp.play_id, pp.nfl_id, g.season,
               pp.route_ran, pp.team_coverage_man_zone, pp.cushion,
               pp.separation_at_pass_forward AS sep,
               pp.target
        FROM read_parquet('{pp_p}') pp
        INNER JOIN read_csv_auto('{g_p}') g USING (game_id)
        INNER JOIN read_csv_auto('{cr_p}', nullstr='NA') cr USING (nfl_id)
        WHERE g.season_type = 'REG'
          AND cr.combine_position = 'WR'
          AND pp.play_nullified_by_penalty = 'N'
          AND pp.route_ran IS NOT NULL
          AND pp.separation_at_pass_forward IS NOT NULL
    """).fetchdf()

    # Ajustement linéaire simple sur le contexte du jeu (route, couverture, cushion)
    pp_wr["cushion_imp"] = pp_wr["cushion"].fillna(pp_wr["cushion"].median())
    pp_wr["cov_clean"] = pp_wr["team_coverage_man_zone"].fillna("UNKNOWN")
    X_ctx = pd.get_dummies(pp_wr[["route_ran", "cov_clean"]], drop_first=True, dtype=float)
    X_ctx["cushion_imp"] = pp_wr["cushion_imp"].to_numpy(float)
    X_ctx["const"] = 1.0
    beta, *_ = np.linalg.lstsq(X_ctx.to_numpy(), pp_wr["sep"].to_numpy(float), rcond=None)
    pp_wr["sep_pred_ctx"] = X_ctx.to_numpy() @ beta
    pp_wr["sep_adj"] = pp_wr["sep"] - pp_wr["sep_pred_ctx"]

    # Agrégation par WR (tous tracés, tracés de cut, GO, MAN_COVERAGE, ZONE_COVERAGE)
    def agg_target(df_sub: pd.DataFrame, suffix: str) -> pd.DataFrame:
        g = df_sub.groupby("nfl_id").agg(
            **{
                f"n_sep_{suffix}": ("sep", "count"),
                f"sep_raw_{suffix}": ("sep", "mean"),
                f"sep_adj_raw_{suffix}": ("sep_adj", "mean"),
            }
        ).reset_index()
        mu = float(df_sub["sep_adj"].mean())
        g[f"sep_adj_{suffix}"] = shrinkage_moyenne(g[f"sep_adj_raw_{suffix}"], g[f"n_sep_{suffix}"], mu, k=20.0)
        return g

    t_all = agg_target(pp_wr, "all")
    t_cut = agg_target(pp_wr[pp_wr["route_ran"].isin(CUT_NFL_ROUTES)], "cut")
    t_go = agg_target(pp_wr[pp_wr["route_ran"] == "GO"], "go")
    t_man = agg_target(pp_wr[pp_wr["cov_clean"] == "MAN_COVERAGE"], "man")
    t_zone = agg_target(pp_wr[pp_wr["cov_clean"] == "ZONE_COVERAGE"], "zone")

    # Fusion finale WR (Combine classique + Draft + Cinématique + Cibles NFL)
    cr_df = pd.read_csv(data_dir / "combine_results.csv")
    pl_df = pd.read_csv(data_dir / "players.csv")
    wr_base = cr_df[cr_df["combine_position"] == "WR"].merge(
        pl_df[["nfl_id", "display_name", "nfl_position", "draft_round", "draft_overall_pick"]],
        on="nfl_id",
        how="left",
        validate="1:1",
    )
    wr_master = (
        wr_base.merge(wr_combine_kin, on="nfl_id", how="left", validate="1:1")
        .merge(t_all, on="nfl_id", how="left", validate="1:1")
        .merge(t_cut, on="nfl_id", how="left", validate="1:1")
        .merge(t_go, on="nfl_id", how="left", validate="1:1")
        .merge(t_man, on="nfl_id", how="left", validate="1:1")
        .merge(t_zone, on="nfl_id", how="left", validate="1:1")
    )
    wr_master.to_parquet(proc_dir / "wr_master.parquet", index=False)
    print(f"\nDataset maître WR sauvegardé : {wr_master.shape} | avec sep_adj_all non nul : {wr_master['sep_adj_all'].notna().sum()}")
    print(f"WR avec sep >= 30 (tous tracés) : {(wr_master['n_sep_all'] >= 30).sum()} | avec sep_cut >= 20 : {(wr_master['n_sep_cut'] >= 20).sum()}")


if __name__ == "__main__":
    build_phase3_datasets()
