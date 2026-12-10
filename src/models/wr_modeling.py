"""Phase 4 — Tests d'hypothèses (FDR), modélisation sans fuite (CV par joueur), permutation, IPW et puissance (Fisher)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.multitest import multipletests

from src.data.io_utils import SEED, get_processed_dir


def bootstrap_corr_ic(x: np.ndarray, y: np.ndarray, n_boot: int = 2000, seed: int = SEED) -> tuple[float, float, float]:
    """Corrélation de Pearson et IC 95 % par bootstrap."""
    rng = np.random.default_rng(seed)
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    r_obs = float(np.corrcoef(x, y)[0, 1])
    boots = []
    n = len(x)
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if np.std(x[idx]) > 0 and np.std(y[idx]) > 0:
            boots.append(np.corrcoef(x[idx], y[idx])[0, 1])
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return r_obs, float(lo), float(hi)


def partial_corr_with_ic(
    x: np.ndarray, y: np.ndarray, covars: np.ndarray, n_boot: int = 2000, seed: int = SEED
) -> tuple[float, float, float, float]:
    """Corrélation partielle de x et y en contrôlant covars, avec p-value et IC 95 % bootstrap."""
    mask = np.isfinite(x) & np.isfinite(y)
    x, y, covars = x[mask], y[mask], covars[mask]

    def _calc(xv: np.ndarray, yv: np.ndarray, cv: np.ndarray) -> float:
        cov_imp = SimpleImputer(strategy="median").fit_transform(cv)
        C = np.column_stack([np.ones(len(xv)), cov_imp])
        rx = xv - C @ np.linalg.lstsq(C, xv, rcond=None)[0]
        ry = yv - C @ np.linalg.lstsq(C, yv, rcond=None)[0]
        return float(np.corrcoef(rx, ry)[0, 1])

    cov_imp0 = SimpleImputer(strategy="median").fit_transform(covars)
    C0 = np.column_stack([np.ones(len(x)), cov_imp0])
    rx0 = x - C0 @ np.linalg.lstsq(C0, x, rcond=None)[0]
    ry0 = y - C0 @ np.linalg.lstsq(C0, y, rcond=None)[0]
    r_obs, p_val = stats.pearsonr(rx0, ry0)

    rng = np.random.default_rng(seed)
    boots = []
    n = len(x)
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            boots.append(_calc(x[idx], y[idx], covars[idx]))
        except Exception:
            continue
    lo, hi = np.quantile(boots, [0.025, 0.975])
    return float(r_obs), float(lo), float(hi), float(p_val)


def compute_in_fold_bei(
    drill_df: pd.DataFrame, train_ids: np.ndarray, all_ids: np.ndarray
) -> np.ndarray:
    """Calcule BEI par joueur en apprenant moyennes/écarts-types z-score uniquement sur train_ids (zéro fuite)."""
    tr_sub = drill_df[drill_df["nfl_id"].isin(train_ids)]
    stats_drill = tr_sub.groupby("drill_name")[["peak_decel", "reaccel_05"]].agg(["mean", "std"])

    sub = drill_df[drill_df["nfl_id"].isin(all_ids)].copy()
    for col in ["peak_decel", "reaccel_05"]:
        means = sub["drill_name"].map(stats_drill[(col, "mean")])
        stds = sub["drill_name"].map(stats_drill[(col, "std")]).clip(lower=1e-6)
        sub[f"{col}_z"] = (sub[col] - means) / stds
    sub["bei_drill"] = 0.5 * (sub["peak_decel_z"] + sub["reaccel_05_z"])
    bei_map = sub.groupby("nfl_id")["bei_drill"].mean().to_dict()
    return np.array([bei_map.get(int(nid), np.nan) for nid in all_ids], dtype=float)


def cv_groupee_repetee(
    modele_fn,
    X: np.ndarray,
    y: np.ndarray,
    groupes: np.ndarray,
    drill_df: pd.DataFrame | None = None,
    bei_col_idx: int | None = None,
    n_plis: int = 5,
    n_rep: int = 10,
    seed: int = SEED,
) -> dict:
    """Validation croisée groupée par joueur, avec z-score BEI appris strictement dans chaque pli d'entraînement."""
    rng = np.random.default_rng(seed)
    uniques = np.unique(groupes)
    r2s, maes = [], []
    for _ in range(n_rep):
        perm = dict(zip(uniques, rng.permutation(len(uniques))))
        g = np.array([perm[v] for v in groupes])
        for tr, te in GroupKFold(n_splits=n_plis).split(X, y, g):
            X_fold = X.copy()
            if drill_df is not None and bei_col_idx is not None:
                bei_fold = compute_in_fold_bei(drill_df, groupes[tr], groupes)
                X_fold[:, bei_col_idx] = bei_fold
            m = modele_fn()
            m.fit(X_fold[tr], y[tr])
            p = m.predict(X_fold[te])
            r2s.append(r2_score(y[te], p))
            maes.append(mean_absolute_error(y[te], p))
    return {
        "r2_mean": float(np.mean(r2s)),
        "r2_std": float(np.std(r2s)),
        "mae_mean": float(np.mean(maes)),
        "mae_std": float(np.std(maes)),
    }


def fisher_min_r_power(n: int, alpha: float = 0.05, power: float = 0.80) -> float:
    """Effet minimal |r| détectable par transformation de Fisher (test bilatéral)."""
    z_crit = stats.norm.ppf(1.0 - alpha / 2.0) + stats.norm.ppf(power)
    return float(np.tanh(z_crit / np.sqrt(max(n - 3, 1))))


def main() -> None:
    proc_dir = get_processed_dir()
    df = pd.read_parquet(proc_dir / "wr_master.parquet")
    drill_df = pd.read_parquet(proc_dir / "wr_combine_drill_metrics.parquet")

    df_main = df[df["n_sep_all"] >= 30].copy().reset_index(drop=True)
    df_cut = df[df["n_sep_cut"] >= 20].copy().reset_index(drop=True)
    df_go = df[df["n_sep_go"] >= 15].copy().reset_index(drop=True)
    df_man = df[df["n_sep_man"] >= 15].copy().reset_index(drop=True)
    df_zone = df[df["n_sep_zone"] >= 15].copy().reset_index(drop=True)

    print(f"Effectifs : main={len(df_main)}, cut={len(df_cut)}, go={len(df_go)}, man={len(df_man)}, zone={len(df_zone)}")

    # 1. Tests des hypothèses pré-enregistrées H1-H4 + FDR
    print("\n=== 1. TESTS D'HYPOTHÈSES PRÉ-ENREGISTRÉES (H1-H4) + CORRECTION FDR ===")
    cov_cols = ["combine_height", "combine_weight", "forty", "ten_yd_split"]
    tests = []

    def add_corr_test(label: str, sub_df: pd.DataFrame, x_col: str, y_col: str) -> None:
        r, lo, hi = bootstrap_corr_ic(sub_df[x_col].to_numpy(), sub_df[y_col].to_numpy())
        _, p = stats.pearsonr(sub_df[x_col], sub_df[y_col])
        tests.append({"hyp": label, "n": len(sub_df), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    add_corr_test("H1 (peak_decel_z -> sep_adj_cut)", df_cut, "peak_decel_z", "sep_adj_cut")
    add_corr_test("H2a (reaccel_05_z -> sep_adj_cut)", df_cut, "reaccel_05_z", "sep_adj_cut")
    add_corr_test("H2b (speed_retention_z -> sep_adj_cut)", df_cut, "speed_retention_z", "sep_adj_cut")
    add_corr_test("H3a (BEI -> sep_adj_all)", df_main, "BEI", "sep_adj_all")

    rp, rlo, rhi, pp = partial_corr_with_ic(
        df_main["BEI"].to_numpy(), df_main["sep_adj_all"].to_numpy(), df_main[cov_cols].to_numpy()
    )
    tests.append({"hyp": "H3b (BEI -> sep_adj_all | classique)", "n": len(df_main), "r": rp, "ic95_lo": rlo, "ic95_hi": rhi, "p_raw": pp})

    # H4 complet : tracés de cut vs GO, et MAN vs ZONE
    add_corr_test("H4a (BEI -> sep_adj_cut, n>=20)", df_cut, "BEI", "sep_adj_cut")
    add_corr_test("H4b (BEI -> sep_adj_go, n>=15)", df_go, "BEI", "sep_adj_go")
    add_corr_test("H4c (BEI -> sep_adj_man, n>=15)", df_man, "BEI", "sep_adj_man")
    add_corr_test("H4d (BEI -> sep_adj_zone, n>=15)", df_zone, "BEI", "sep_adj_zone")

    tests_df = pd.DataFrame(tests)
    _, p_fdr, _, _ = multipletests(tests_df["p_raw"], alpha=0.05, method="fdr_bh")
    tests_df["p_fdr"] = p_fdr
    tests_df.to_csv(proc_dir / "phase4_hypothesis_tests.csv", index=False)
    print(tests_df.round(4).to_string(index=False))

    # 2. Modélisation progressive en CV groupée par joueur (z-score BEI appris dans chaque pli !)
    print("\n=== 2. MODÉLISATION PROGRESSIVE (CV GROUPÉE 5x10, BEI IN-FOLD) ===")
    y = df_main["sep_adj_all"].to_numpy()
    groups = df_main["nfl_id"].to_numpy()
    X_classic = df_main[cov_cols].to_numpy()
    X_bei = df_main[cov_cols + ["BEI"]].to_numpy()
    X_full_kin = df_main[cov_cols + ["BEI", "speed_retention_z", "cut_sharpness_z"]].to_numpy()
    bei_idx = len(cov_cols)

    models = {
        "1_Naif (moyenne)": (lambda: DummyRegressor(strategy="mean"), X_classic, None),
        "2_Classique (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_classic, None),
        "3_Classique+BEI (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_bei, bei_idx),
        "4_Classique+Kin (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_full_kin, bei_idx),
        "5_Classique+BEI (HGB)": (lambda: HistGradientBoostingRegressor(max_iter=100, learning_rate=0.03, max_leaf_nodes=6, min_samples_leaf=15, l2_regularization=5.0, random_state=SEED), X_bei, bei_idx),
    }

    cv_rows = []
    for name, (mfn, Xmat, bidx) in models.items():
        res = cv_groupee_repetee(mfn, Xmat, y, groups, drill_df=drill_df if bidx is not None else None, bei_col_idx=bidx, n_plis=5, n_rep=10, seed=SEED)
        res["modele"] = name
        cv_rows.append(res)
    cv_df = pd.DataFrame(cv_rows)[["modele", "r2_mean", "r2_std", "mae_mean", "mae_std"]]
    cv_df.to_csv(proc_dir / "phase4_cv_results.csv", index=False)
    print(cv_df.round(4).to_string(index=False))

    # 3. Test de permutation sur le gain de MAE (Modèle 2 vs Modèle 3)
    mae_m2 = float(cv_df.loc[cv_df["modele"] == "2_Classique (Ridge)", "mae_mean"].iloc[0])
    mae_m3 = float(cv_df.loc[cv_df["modele"] == "3_Classique+BEI (Ridge)", "mae_mean"].iloc[0])
    gain_obs = mae_m2 - mae_m3
    rng = np.random.default_rng(SEED)
    null_gains = []
    for i in range(200):
        y_p = rng.permutation(y)
        r2_p = cv_groupee_repetee(models["2_Classique (Ridge)"][0], X_classic, y_p, groups, n_plis=5, n_rep=3, seed=SEED + i)["mae_mean"]
        r3_p = cv_groupee_repetee(models["3_Classique+BEI (Ridge)"][0], X_bei, y_p, groups, drill_df=drill_df, bei_col_idx=bei_idx, n_plis=5, n_rep=3, seed=SEED + i)["mae_mean"]
        null_gains.append(r2_p - r3_p)
    p_perm = float((1 + np.sum(np.array(null_gains) >= gain_obs)) / (len(null_gains) + 1))
    print(f"\nTest de permutation (gain MAE Modèle 2 -> 3) : gain_obs = {gain_obs:.5f} yd | p_perm = {p_perm:.3f}")

    # 4. Robustesse : seuils et IPW enrichi (draft_year, is_udfa, draft_round_imp)
    print("\n=== 3. ROBUSTESSE (SEUILS) ET IPW ENRICHI ===")
    for thr in [15, 30, 50]:
        sub = df[df["n_sep_all"] >= thr]
        r, p = stats.pearsonr(sub["BEI"], sub["sep_adj_all"])
        print(f"  Seuil n_sep >= {thr:2d} (n={len(sub):2d}) : r(BEI, sep_adj_all) = {r:+.3f} (p={p:.3f})")

    df["inclus"] = (df["n_sep_all"].fillna(0) >= 30).astype(int)
    df["is_udfa"] = df["draft_overall_pick"].isna().astype(float)
    df["draft_round_imp"] = df["draft_round"].fillna(8.0)  # 8 = hors draft (7 tours)
    ipw_cols = ["combine_height", "combine_weight", "forty", "ngs_athleticism_score", "draft_year", "is_udfa", "draft_round_imp"]
    X_sel = SimpleImputer(strategy="median").fit_transform(df[ipw_cols])
    X_sel = StandardScaler().fit_transform(X_sel)
    logit = LogisticRegression(random_state=SEED).fit(X_sel, df["inclus"])
    p_inc = np.clip(logit.predict_proba(X_sel)[:, 1], 0.10, 0.99)
    w_ipw = 1.0 / p_inc[df["inclus"] == 1]

    bx = df_main["BEI"].to_numpy()
    by = df_main["sep_adj_all"].to_numpy()
    mx, my = np.average(bx, weights=w_ipw), np.average(by, weights=w_ipw)
    r_ipw = float(np.sum(w_ipw * (bx - mx) * (by - my)) / np.sqrt(np.sum(w_ipw * (bx - mx) ** 2) * np.sum(w_ipw * (by - my) ** 2)))
    print(f"  IPW enrichi (draft_year, UDFA, round) : r_ipw = {r_ipw:+.3f} | poids min/max = [{w_ipw.min():.2f}, {w_ipw.max():.2f}]")

    # 5. Puissance statistique exacte (transformation de Fisher)
    r_min_80 = fisher_min_r_power(len(df_main), alpha=0.05, power=0.80)
    print(f"\n=== 4. PUISSANCE STATISTIQUE EXACTE (Fisher, n={len(df_main)}, alpha=0.05, 80%) ===")
    print(f"  Effet minimal détectable : |r| >= {r_min_80:.3f}")

    summary = {
        "n_main": int(len(df_main)),
        "n_cut": int(len(df_cut)),
        "n_go": int(len(df_go)),
        "n_man": int(len(df_man)),
        "n_zone": int(len(df_zone)),
        "gain_mae_bei": gain_obs,
        "p_perm": p_perm,
        "r_ipw": r_ipw,
        "r_min_80pct_power": r_min_80,
    }
    (proc_dir / "phase4_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
