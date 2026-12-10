"""Phase 5 — Génération des 6 figures finales (palette Okabe-Ito, 300 DPI) dans reports/figures/."""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from scipy.signal import savgol_filter

from src.data.io_utils import SEED, get_data_dir, get_processed_dir

COULEURS = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#56B4E9", "#CC79A7", "#F0E442", "#000000"]

plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.prop_cycle": plt.cycler(color=COULEURS),
    "font.size": 10.5,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
})


def main() -> None:
    data_dir = get_data_dir()
    proc_dir = get_processed_dir()
    fig_dir = Path("reports") / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_parquet(proc_dir / "wr_master.parquet")
    df_main = df[df["n_sep_all"] >= 30].copy().reset_index(drop=True)
    hyp_df = pd.read_csv(proc_dir / "phase4_hypothesis_tests.csv")
    cv_df = pd.read_csv(proc_dir / "phase4_cv_results.csv")
    summary = json.loads((proc_dir / "phase4_summary.json").read_text(encoding="utf-8"))

    # --- FIGURE 1 : Biais de sélection (Inclus vs Exclus) ---
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.8))
    inc = df[df["n_sep_all"].fillna(0) >= 30]
    exc = df[df["n_sep_all"].fillna(0) < 30]
    metrics = [
        ("forty", "40-Yard Dash (s)", True),
        ("ngs_athleticism_score", "Score Athlétisme NGS", False),
        ("draft_overall_pick", "Rang de Draft (pick)", True),
    ]
    for ax, (col, label, lower_better) in zip(axes, metrics):
        v_inc = inc[col].dropna()
        v_exc = exc[col].dropna()
        bp = ax.boxplot([v_inc, v_exc], tick_labels=[f"Inclus\n(n={len(v_inc)})", f"Exclus\n(n={len(v_exc)})"],
                        patch_artist=True, widths=0.5)
        bp["boxes"][0].set_facecolor(COULEURS[0])
        bp["boxes"][1].set_facecolor(COULEURS[1])
        for b in bp["boxes"]:
            b.set_alpha(0.75)
        ax.set_title(label, fontsize=11)
        ax.grid(axis="y", alpha=0.25)
    fig.suptitle("Biais du survivant : les 73 WR mesurables en NFL sont plus athlétiques et mieux draftés", y=1.03)
    fig.savefig(fig_dir / "fig1_biais_selection.png")
    plt.close(fig)

    # --- FIGURE 2 : Trajectoires 10 Hz et profil cinématique aligné (COMEBACK_ROUTE_RIGHT) ---
    con = duckdb.connect()
    ct_p = (proc_dir / "combine_tracking.parquet").as_posix()
    cr_p = (data_dir / "combine_results.csv").as_posix()
    cb_df = con.execute(f"""
        SELECT ct.event_id, ct.nfl_id, ct.time, ct.x, ct.y, ct.s
        FROM read_parquet('{ct_p}') ct
        INNER JOIN read_csv_auto('{cr_p}', nullstr='NA') cr USING (nfl_id)
        WHERE cr.combine_position = 'WR' AND ct.entity_type = 'PLAYER'
          AND ct.drill_name = 'COMEBACK_ROUTE_RIGHT'
        ORDER BY ct.event_id, ct.time
    """).fetchdf()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    # Sous-échantillon de 20 trajectoires pour lisibilité sur ax1, profil aligné sur ax2
    aligned = []
    for idx_e, (_, grp) in enumerate(cb_df.groupby("event_id")):
        if len(grp) < 20:
            continue
        x, y = grp["x"].to_numpy(float), grp["y"].to_numpy(float)
        vx = savgol_filter(x, 7, 2, deriv=1, delta=0.1)
        vy = savgol_filter(y, 7, 2, deriv=1, delta=0.1)
        ax_f = savgol_filter(x, 7, 2, deriv=2, delta=0.1)
        ay_f = savgol_filter(y, 7, 2, deriv=2, delta=0.1)
        v = np.hypot(vx, vy)
        acc_t = np.where(v > 0.5, (vx * ax_f + vy * ay_f) / np.maximum(v, 1e-6), 0.0)
        cap = np.unwrap(np.arctan2(vy, vx))
        omega = np.where(v > 1.5, np.abs(np.gradient(cap, 0.1)), 0.0)
        moving = np.where(v > 1.5)[0]
        if len(moving) < 12:
            continue
        i0, i1 = int(moving[0]), int(moving[-1])
        lo, hi = min(i0 + 5, i1 - 2), max(i0 + 6, i1 - 3)
        i_cut = lo + int(np.argmax(omega[lo:hi]))

        if idx_e < 20:
            sc = ax1.scatter(x[i0:i1+1] - x[i0], y[i0:i1+1] - y[i0], c=v[i0:i1+1], cmap="viridis", s=10, alpha=0.75, vmin=0, vmax=9)
            ax1.scatter(x[i_cut] - x[i0], y[i_cut] - y[i0], color=COULEURS[3], s=30, zorder=5)

        t_rel = np.round((np.arange(len(v)) - i_cut) * 0.1, 1)
        for tr, vr, ar in zip(t_rel, v, acc_t):
            if -1.5 <= tr <= 1.0:
                aligned.append((tr, vr, ar))

    plt.colorbar(sc, ax=ax1, label="Vitesse (yd/s)")
    ax1.set_xlabel("Déplacement X relatif (yards)")
    ax1.set_ylabel("Déplacement Y relatif (yards)")
    ax1.set_title("Trajectoires COMEBACK_ROUTE_RIGHT (points orange = cut)")
    ax1.grid(alpha=0.2)

    al_df = pd.DataFrame(aligned, columns=["t", "v", "acc"])
    prof = al_df.groupby("t").agg(
        v_med=("v", "median"), v_q25=("v", lambda s: np.quantile(s, 0.25)), v_q75=("v", lambda s: np.quantile(s, 0.75)),
        a_med=("acc", "median")
    ).reset_index()
    ax2.plot(prof["t"], prof["v_med"], color=COULEURS[0], lw=2.2, label="Vitesse médiane (yd/s)")
    ax2.fill_between(prof["t"], prof["v_q25"], prof["v_q75"], color=COULEURS[0], alpha=0.2, label="IQR (25e–75e)")
    ax2.axvline(0.0, color=COULEURS[3], ls="--", lw=1.5, label="Instant du cut (t=0 s)")
    ax2_r = ax2.twinx()
    ax2_r.plot(prof["t"], prof["a_med"], color=COULEURS[1], lw=1.8, ls=":", label="Accélération tang. (yd/s²)")
    ax2_r.set_ylabel("Accélération tangentielle (yd/s²)", color=COULEURS[1])
    ax2.set_xlabel("Temps relatif au cut (s)")
    ax2.set_ylabel("Vitesse (yd/s)", color=COULEURS[0])
    ax2.set_title("Profil aligné sur le cut (médiane + IQR, n=110 essais)")
    ax2.legend(loc="lower left", fontsize=8.5)
    fig.suptitle("Le tracking 10 Hz isole nettement le freinage et la relance au point de cut", y=1.03)
    fig.savefig(fig_dir / "fig2_trajectoires_cut.png")
    plt.close(fig)

    # --- FIGURE 3 : Fiabilité intra-exercice vs inter-exercices ---
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    labels = [
        "40-Yard Dash (v_max, n=82)\n[Intra-exercice]",
        "Comeback Route (peak_decel, n=12)\n[Intra-exercice]",
        "Comeback Route (v_max, n=12)\n[Intra-exercice]",
        "Gauntlet Drill (peak_decel, n=93)\n[Intra-exercice]",
        "Inter-tracés WR (v_max, n=107)\n[Curl vs Comeback vs Dagger]",
        "Inter-tracés WR (peak_decel, n=107)\n[Curl vs Comeback vs Dagger]",
    ]
    vals = [0.898, 0.820, 0.814, 0.628, 0.198, 0.000]
    cols = [COULEURS[2], COULEURS[2], COULEURS[2], COULEURS[0], COULEURS[3], COULEURS[3]]
    y_pos = np.arange(len(labels))
    bars = ax.barh(y_pos, vals, color=cols, alpha=0.85)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlim(-0.05, 1.05)
    ax.set_xlabel("Corrélation de Pearson (r)")
    ax.axvline(0, color="black", lw=0.8)
    for b, v in zip(bars, vals):
        ax.text(v + 0.02, b.get_y() + b.get_height() / 2, f"r = {v:.2f}", va="center", fontsize=9.5, fontweight="bold")
    ax.set_title("Fiable sur un même exercice (r ≥ 0,81), le freinage s'effondre entre tracés différents (r = 0,00)")
    ax.grid(axis="x", alpha=0.25)
    fig.savefig(fig_dir / "fig3_fiabilite.png")
    plt.close(fig)

    # --- FIGURE 4 : Nuage de points BEI vs Séparation ajustée (n=73) ---
    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    x_v = df_main["BEI"].to_numpy()
    y_v = df_main["sep_adj_all"].to_numpy()
    ax.scatter(x_v, y_v, color=COULEURS[0], alpha=0.75, s=48, edgecolors="white", linewidth=0.6)

    # Droite de régression + bande IC 95 % bootstrap
    rng = np.random.default_rng(SEED)
    xs = np.linspace(x_v.min() - 0.1, x_v.max() + 0.1, 100)
    slope, intercept = np.polyfit(x_v, y_v, 1)
    boot_lines = []
    for _ in range(1000):
        idx = rng.integers(0, len(x_v), size=len(x_v))
        s_b, i_b = np.polyfit(x_v[idx], y_v[idx], 1)
        boot_lines.append(s_b * xs + i_b)
    lo_b, hi_b = np.quantile(boot_lines, [0.025, 0.975], axis=0)
    ax.plot(xs, slope * xs + intercept, color=COULEURS[3], lw=2.2, label="Tendance linéaire")
    ax.fill_between(xs, lo_b, hi_b, color=COULEURS[3], alpha=0.18, label="IC 95 % (bootstrap)")
    ax.axhline(0, color="gray", ls="--", lw=1, alpha=0.6)

    # Annoter 3 joueurs notables (top/bottom séparation + Puka Nacua s'il est présent)
    top_p = df_main.sort_values("sep_adj_all", ascending=False).iloc[0]
    bot_p = df_main.sort_values("sep_adj_all", ascending=True).iloc[0]
    for p_row, dx, dy in [(top_p, 0.05, 0.01), (bot_p, 0.05, -0.02)]:
        ax.annotate(p_row["display_name"], (p_row["BEI"], p_row["sep_adj_all"]),
                    xytext=(p_row["BEI"] + dx, p_row["sep_adj_all"] + dy), fontsize=8.5, fontweight="bold")
    puka = df_main[df_main["display_name"].str.contains("Nacua", na=False)]
    if not puka.empty:
        pr = puka.iloc[0]
        ax.scatter([pr["BEI"]], [pr["sep_adj_all"]], color=COULEURS[1], s=80, zorder=6, label="Puka Nacua")
        ax.annotate("Puka Nacua", (pr["BEI"], pr["sep_adj_all"]), xytext=(pr["BEI"] + 0.05, pr["sep_adj_all"] + 0.015), fontsize=8.5)

    r_obs = hyp_df.loc[hyp_df["hyp"].str.startswith("H3a"), "r"].iloc[0]
    lo_obs = hyp_df.loc[hyp_df["hyp"].str.startswith("H3a"), "ic95_lo"].iloc[0]
    hi_obs = hyp_df.loc[hyp_df["hyp"].str.startswith("H3a"), "ic95_hi"].iloc[0]
    p_fdr = hyp_df.loc[hyp_df["hyp"].str.startswith("H3a"), "p_fdr"].iloc[0]
    ax.text(0.03, 0.94, f"n = {len(df_main)} WR | r = {r_obs:+.3f} (IC 95 % [{lo_obs:+.2f} ; {hi_obs:+.2f}])\np_FDR = {p_fdr:.3f}",
            transform=ax.transAxes, va="top", bbox=dict(boxstyle="round,pad=0.35", facecolor="white", alpha=0.85))
    ax.set_xlabel("Break Efficiency Index — BEI (z-score freinage + relance Combine)")
    ax.set_ylabel("Séparation NFL ajustée au contexte (yards, REG)")
    ax.set_title("Le BEI au Combine ne prédit pas la séparation en match NFL (résultat nul)")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.2)
    fig.savefig(fig_dir / "fig4_bei_vs_separation.png")
    plt.close(fig)

    # --- FIGURE 5 : Comparaison des modèles en CV groupée (5x10) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.0), sharey=True)
    y_m = np.arange(len(cv_df))
    ax1.errorbar(cv_df["r2_mean"], y_m, xerr=cv_df["r2_std"], fmt="o", color=COULEURS[0], capsize=4, markersize=7)
    ax1.axvline(0, color="gray", ls="--", lw=1)
    ax1.set_yticks(y_m)
    ax1.set_yticklabels(cv_df["modele"])
    ax1.invert_yaxis()
    ax1.set_xlabel("R² moyen (± écart-type, CV 5×10)")
    ax1.set_title("Pouvoir explicatif hors-échantillon (R²)")
    ax1.grid(axis="x", alpha=0.25)

    ax2.errorbar(cv_df["mae_mean"], y_m, xerr=cv_df["mae_std"], fmt="s", color=COULEURS[3], capsize=4, markersize=7)
    ax2.set_xlabel("MAE moyenne (yards, ± écart-type)")
    ax2.set_title("Erreur absolue moyenne (MAE)")
    ax2.grid(axis="x", alpha=0.25)

    fig.suptitle("Le Combine classique (gabarit + 40 yd) atteint R² = +0,147 ; ajouter le BEI n'apporte aucun gain", y=1.03)
    fig.savefig(fig_dir / "fig5_comparaison_modeles.png")
    plt.close(fig)

    # --- FIGURE 6 : Forest plot de robustesse et puissance statistique ---
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    rob_rows = []
    for _, row in hyp_df.iterrows():
        rob_rows.append((f"{row['hyp']} (n={int(row['n'])})", float(row["r"]), float(row["ic95_lo"]), float(row["ic95_hi"])))
    rob_rows.extend([
        ("Seuil >= 15 sep (n=78)", -0.023, np.nan, np.nan),
        ("Seuil >= 50 sep (n=69)", 0.008, np.nan, np.nan),
        (f"IPW enrichi (n={len(df_main)})", summary["r_ipw"], np.nan, np.nan),
    ])
    yr = np.arange(len(rob_rows))
    for i, (lbl, r_v, lo_v, hi_v) in enumerate(rob_rows):
        ax.scatter([r_v], [i], color=COULEURS[0], s=55, zorder=4)
        if np.isfinite(lo_v):
            ax.plot([lo_v, hi_v], [i, i], color=COULEURS[0], lw=2)
    r_pwr = abs(summary["r_min_80pct_power"])
    ax.axvspan(-r_pwr, r_pwr, color=COULEURS[1], alpha=0.14, label=f"Zone sous-puissante (<80 % pour |r|<{r_pwr:.2f})")
    ax.axvline(0, color="black", lw=1, ls="--")
    ax.set_yticks(yr)
    ax.set_yticklabels([r[0] for r in rob_rows])
    ax.invert_yaxis()
    ax.set_xlim(-0.5, 0.5)
    ax.set_xlabel("Corrélation de Pearson (r) et IC 95 %")
    ax.set_title("Résultat nul robuste à tous les seuils, contextes et à la correction du biais de sélection (IPW)")
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(axis="x", alpha=0.25)
    fig.savefig(fig_dir / "fig6_robustesse_puissance.png")
    plt.close(fig)

    print("6 figures générées avec succès dans reports/figures/ !")


if __name__ == "__main__":
    main()
