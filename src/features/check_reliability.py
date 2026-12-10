"""Vérification de la fiabilité intra-exercice et inter-exercices WR avec IC 95 % (Fisher z)."""

from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from src.data.io_utils import get_data_dir, get_processed_dir


def fisher_ci(r: float, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Intervalle de confiance de Fisher pour une corrélation de Pearson."""
    if n <= 3 or not np.isfinite(r):
        return (np.nan, np.nan)
    r_c = np.clip(r, -0.9999, 0.9999)
    z = np.arctanh(r_c)
    se = 1.0 / np.sqrt(n - 3)
    z_crit = 1.959963984540054
    return (float(np.tanh(z - z_crit * se)), float(np.tanh(z + z_crit * se)))


def main() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()
    con = duckdb.connect()

    ct_p = (proc_dir / "combine_tracking.parquet").as_posix()
    cr_p = (data_dir / "combine_results.csv").as_posix()

    df = con.execute(f"""
        SELECT ct.event_id, ct.nfl_id, ct.drill_name, ct.attempt, ct.time, ct.x, ct.y
        FROM read_parquet('{ct_p}') ct
        INNER JOIN read_csv_auto('{cr_p}', nullstr='NA') cr USING (nfl_id)
        WHERE cr.combine_position = 'WR' AND ct.entity_type = 'PLAYER'
        ORDER BY ct.event_id, ct.time
    """).fetchdf()

    rows = []
    for (eid, nid, dname, att), g in df.groupby(["event_id", "nfl_id", "drill_name", "attempt"], sort=False):
        if len(g) < 15:
            continue
        x, y = g["x"].to_numpy(float), g["y"].to_numpy(float)
        vx = savgol_filter(x, 7, 2, deriv=1, delta=0.1)
        vy = savgol_filter(y, 7, 2, deriv=1, delta=0.1)
        ax = savgol_filter(x, 7, 2, deriv=2, delta=0.1)
        ay = savgol_filter(y, 7, 2, deriv=2, delta=0.1)
        v = np.hypot(vx, vy)
        acc_t = np.where(v > 0.5, (vx * ax + vy * ay) / np.maximum(v, 1e-6), 0.0)
        cap = np.unwrap(np.arctan2(vy, vx))
        omega = np.where(v > 1.5, np.abs(np.gradient(cap, 0.1)), 0.0)

        moving = np.where(v > 1.5)[0]
        if len(moving) < 10:
            continue
        i0, i1 = int(moving[0]), int(moving[-1])
        v_act, acc_act, om_act = v[i0:i1 + 1], acc_t[i0:i1 + 1], omega[i0:i1 + 1]

        rows.append({
            "event_id": eid, "nfl_id": nid, "drill_name": dname, "attempt": att,
            "v_max": float(np.max(v_act)),
            "peak_accel": float(np.max(acc_act)),
            "peak_decel": float(-np.min(acc_act)),
            "max_omega": float(np.max(om_act)),
        })

    res = pd.DataFrame(rows)

    print("=== 1. FIABILITÉ TEST-RETEST (MÊME EXERCICE, ESSAI 1 vs ESSAI 2) + IC 95 % ===")
    for dname in ["FORTY_YARD_DASH", "GAUNTLET_DRILL", "COMEBACK_ROUTE_RIGHT", "POST_CORNER_ROUTE_RIGHT"]:
        sub = res[res["drill_name"] == dname].sort_values(["nfl_id", "attempt"]).copy()
        sub["idx"] = sub.groupby("nfl_id").cumcount()
        p2 = sub[sub["idx"] < 2]
        n_pairs = int(p2.groupby("nfl_id").size().eq(2).sum())
        if n_pairs < 5:
            continue
        out = {}
        for col in ["v_max", "peak_decel", "max_omega"]:
            piv = p2.pivot(index="nfl_id", columns="idx", values=col).dropna()
            r = float(piv[0].corr(piv[1]))
            lo, hi = fisher_ci(r, len(piv))
            out[col] = f"{r:.3f} [{lo:.2f}, {hi:.2f}]"
        print(f"  {dname:24s} (n={n_pairs:2d}) : {out}")

    print("\n=== 2. FIABILITÉ INTER-EXERCICES (CURL vs COMEBACK vs DAGGER) ===")
    cut3 = res[res["drill_name"].isin(["CURL_ROUTE_RIGHT", "COMEBACK_ROUTE_RIGHT", "DAGGER_ROUTE_LEFT"])]
    by_d = cut3.groupby(["nfl_id", "drill_name"])[["v_max", "peak_decel", "max_omega"]].mean().reset_index()
    for col in ["v_max", "peak_decel", "max_omega"]:
        piv = by_d.pivot(index="nfl_id", columns="drill_name", values=col)
        cmat = piv.corr()
        vals = cmat.values[np.triu_indices_from(cmat.values, k=1)]
        print(f"  {col:12s} : corr moyenne = {np.nanmean(vals):.3f} (min={np.nanmin(vals):.3f}, max={np.nanmax(vals):.3f})")


if __name__ == "__main__":
    main()
