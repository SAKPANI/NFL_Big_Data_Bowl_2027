"""Phase 4 — Tests d'hypothèses (FDR), modélisation progressive (CV par joueur), permutation, IPW et puissance."""

from __future__ import annotations

import json
from pathlib import Path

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
from statsmodels.stats.power import TTestPower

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


def partial_corr(x: np.ndarray, y: np.ndarray, covars: np.ndarray) -> tuple[float, float]:
    """Corrélation partielle de x et y en contrôlant covars (résidus OLS)."""
    mask = np.isfinite(x) & np.isfinite(y)
    x, y, covars = x[mask], y[mask], covars[mask]
    # Imputation médiane des covariables pour garder le même échantillon
    cov_imp = SimpleImputer(strategy="median").fit_transform(covars)
    C = np.column_stack([np.ones(len(x)), cov_imp])
    rx = x - C @ np.linalg.lstsq(C, x, rcond=None)[0]
    ry = y - C @ np.linalg.lstsq(C, y, rcond=None)[0]
    r, p = stats.pearsonr(rx, ry)
    return float(r), float(p)


def cv_groupee_repetee(modele_fn, X: np.ndarray, y: np.ndarray, groupes: np.ndarray, n_plis: int = 5, n_rep: int = 10, seed: int = SEED) -> dict:
    """Validation croisée groupée par joueur, répétée."""
    rng = np.random.default_rng(seed)
    uniques = np.unique(groupes)
    r2s, maes = [], []
    for _ in range(n_rep):
        perm = dict(zip(uniques, rng.permutation(len(uniques))))
        g = np.array([perm[v] for v in groupes])
        for tr, te in GroupKFold(n_splits=n_plis).split(X, y, g):
            m = modele_fn()
            m.fit(X[tr], y[tr])
            p = m.predict(X[te])
            r2s.append(r2_score(y[te], p))
            maes.append(mean_absolute_error(y[te], p))
    return {
        "r2_mean": float(np.mean(r2s)),
        "r2_std": float(np.std(r2s)),
        "mae_mean": float(np.mean(maes)),
        "mae_std": float(np.std(maes)),
    }


def main() -> None:
    proc_dir = get_processed_dir()
    df = pd.read_parquet(proc_dir / "wr_master.parquet")

    # Échantillon principal (n_sep_all >= 30)
    df_main = df[df["n_sep_all"] >= 30].copy().reset_index(drop=True)
    df_cut = df[df["n_sep_cut"] >= 20].copy().reset_index(drop=True)
    print(f"Échantillon principal (sep_all >= 30) : n = {len(df_main)} WR")
    print(f"Échantillon cut (sep_cut >= 20)       : n = {len(df_cut)} WR")

    # 1. Tests des hypothèses pré-enregistrées H1-H4 + FDR
    print("\n=== 1. TESTS D'HYPOTHÈSES PRÉ-ENREGISTRÉES (H1-H4) + CORRECTION FDR ===")
    cov_cols = ["combine_height", "combine_weight", "forty", "ten_yd_split"]
    tests = []

    # H1 : peak_decel_z -> sep_adj_cut
    r, lo, hi = bootstrap_corr_ic(df_cut["peak_decel_z"].to_numpy(), df_cut["sep_adj_cut"].to_numpy())
    _, p = stats.pearsonr(df_cut["peak_decel_z"], df_cut["sep_adj_cut"])
    tests.append({"hyp": "H1 (peak_decel_z -> sep_adj_cut)", "n": len(df_cut), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    # H2a : reaccel_05_z -> sep_adj_cut
    r, lo, hi = bootstrap_corr_ic(df_cut["reaccel_05_z"].to_numpy(), df_cut["sep_adj_cut"].to_numpy())
    _, p = stats.pearsonr(df_cut["reaccel_05_z"], df_cut["sep_adj_cut"])
    tests.append({"hyp": "H2a (reaccel_05_z -> sep_adj_cut)", "n": len(df_cut), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    # H2b : speed_retention_z -> sep_adj_cut
    r, lo, hi = bootstrap_corr_ic(df_cut["speed_retention_z"].to_numpy(), df_cut["sep_adj_cut"].to_numpy())
    _, p = stats.pearsonr(df_cut["speed_retention_z"], df_cut["sep_adj_cut"])
    tests.append({"hyp": "H2b (speed_retention_z -> sep_adj_cut)", "n": len(df_cut), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    # H3a : BEI -> sep_adj_all (corrélation brute et partielle)
    r, lo, hi = bootstrap_corr_ic(df_main["BEI"].to_numpy(), df_main["sep_adj_all"].to_numpy())
    _, p = stats.pearsonr(df_main["BEI"], df_main["sep_adj_all"])
    tests.append({"hyp": "H3a (BEI -> sep_adj_all)", "n": len(df_main), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    rp, pp = partial_corr(df_main["BEI"].to_numpy(), df_main["sep_adj_all"].to_numpy(), df_main[cov_cols].to_numpy())
    tests.append({"hyp": "H3b (BEI -> sep_adj_all | classique)", "n": len(df_main), "r": rp, "ic95_lo": np.nan, "ic95_hi": np.nan, "p_raw": pp})

    # H4 : BEI -> sep_adj_man
    df_man = df[df["n_sep_man"] >= 15].copy()
    if len(df_man) >= 15:
        r, lo, hi = bootstrap_corr_ic(df_man["BEI"].to_numpy(), df_man["sep_adj_man"].to_numpy())
        _, p = stats.pearsonr(df_man["BEI"], df_man["sep_adj_man"])
        tests.append({"hyp": "H4 (BEI -> sep_adj_man, n>=15)", "n": len(df_man), "r": r, "ic95_lo": lo, "ic95_hi": hi, "p_raw": float(p)})

    tests_df = pd.DataFrame(tests)
    _, p_fdr, _, _ = multipletests(tests_df["p_raw"], alpha=0.05, method="fdr_bh")
    tests_df["p_fdr"] = p_fdr
    tests_df.to_csv(proc_dir / "phase4_hypothesis_tests.csv", index=False)
    print(tests_df.round(4).to_string(index=False))

    # 2. Modélisation progressive en CV groupée par joueur (sur sep_adj_all, n=73)
    print("\n=== 2. MODÉLISATION PROGRESSIVE (CV GROUPÉE 5x10, CIBLE = sep_adj_all) ===")
    y = df_main["sep_adj_all"].to_numpy()
    groups = df_main["nfl_id"].to_numpy()
    X_classic = df_main[cov_cols].to_numpy()
    X_bei = df_main[cov_cols + ["BEI"]].to_numpy()
    X_full_kin = df_main[cov_cols + ["BEI", "speed_retention_z", "cut_sharpness_z"]].to_numpy()

    models = {
        "1_Naif (moyenne)": (lambda: DummyRegressor(strategy="mean"), X_classic),
        "2_Classique (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_classic),
        "3_Classique+BEI (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_bei),
        "4_Classique+Kin (Ridge)": (lambda: make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), RidgeCV(alphas=[0.1, 1, 10, 100, 1000])), X_full_kin),
        "5_Classique+BEI (HGB)": (lambda: HistGradientBoostingRegressor(max_iter=100, learning_rate=0.03, max_leaf_nodes=6, min_samples_leaf=15, l2_regularization=5.0, random_state=SEED), X_bei),
    }

    cv_rows = []
    for name, (mfn, Xmat) in models.items():
        res = cv_groupee_repetee(mfn, Xmat, y, groups, n_plis=5, n_rep=10, seed=SEED)
        res["modele"] = name
        cv_rows.append(res)
    cv_df = pd.DataFrame(cv_rows)[["modele", "r2_mean", "r2_std", "mae_mean", "mae_std"]]
    cv_df.to_csv(proc_dir / "phase4_cv_results.csv", index=False)
    print(cv_df.round(4).to_string(index=False))

    # 3. Test de permutation sur le gain de MAE (Modèle 2 vs Modèle 3)
    mae_m2 = float(cv_df.loc[cv_df["modele"] == "2_Classique (Ridge)", "mae_mean"].iloc[0])
    mae_m3 = float(cv_df.loc[cv_df["modele"] == "3_Classique+BEI (Ridge)", "mae_mean"].iloc[0])
    gain_obs = mae_m2 - mae_m3  # positif si BEI réduit la MAE
    rng = np.random.default_rng(SEED)
    null_gains = []
    for i in range(200):  # 200 permutations × 50 plis = 10 000 fits rapides
        y_p = rng.permutation(y)
        r2_p = cv_groupee_repetee(models["2_Classique (Ridge)"][0], X_classic, y_p, groups, n_plis=5, n_rep=3, seed=SEED + i)["mae_mean"]
        r3_p = cv_groupee_repetee(models["3_Classique+BEI (Ridge)"][0], X_bei, y_p, groups, n_plis=5, n_rep=3, seed=SEED + i)["mae_mean"]
        null_gains.append(r2_p - r3_p)
    p_perm = float((1 + np.sum(np.array(null_gains) >= gain_obs)) / (len(null_gains) + 1))
    print(f"\nTest de permutation (gain MAE Modèle 2 -> 3) : gain_obs = {gain_obs:.5f} yd | p_perm = {p_perm:.3f}")

    # 4. Robustesse : seuils d'actions et IPW (biais de sélection)
    print("\n=== 3. ROBUSTESSE (SEUILS) ET IPW (BIAIS DE SÉLECTION) ===")
    for thr in [15, 30, 50]:
        sub = df[df["n_sep_all"] >= thr]
        r, p = stats.pearsonr(sub["BEI"], sub["sep_adj_all"])
        print(f"  Seuil n_sep >= {thr:2d} (n={len(sub):2d}) : r(BEI, sep_adj_all) = {r:+.3f} (p={p:.3f})")

    # IPW sur les 107 WR
    df["inclus"] = (df["n_sep_all"].fillna(0) >= 30).astype(int)
    X_sel = SimpleImputer(strategy="median").fit_transform(df[["combine_height", "combine_weight", "forty", "ngs_athleticism_score"]])
    X_sel = StandardScaler().fit_transform(X_sel)
    logit = LogisticRegression(random_state=SEED).fit(X_sel, df["inclus"])
    p_inc = np.clip(logit.predict_proba(X_sel)[:, 1], 0.1, 0.99)
    w_ipw = 1.0 / p_inc[df["inclus"] == 1]
    # Corrélation pondérée IPW
    bx = df_main["BEI"].to_numpy()
    by = df_main["sep_adj_all"].to_numpy()
    mx = np.average(bx, weights=w_ipw)
    my = np.average(by, weights=w_ipw)
    r_ipw = float(np.sum(w_ipw * (bx - mx) * (by - my)) / np.sqrt(np.sum(w_ipw * (bx - mx) ** 2) * np.sum(w_ipw * (by - my) ** 2)))
    print(f"  Corrélation pondérée IPW (n=73) : r_ipw = {r_ipw:+.3f}")

    # 5. Puissance statistique (n = 73, alpha = 0.05, power = 0.80)
    # Pour une corrélation de Pearson, d_eff = TTestPower.solve_power -> t_crit -> r_min
    pwr = TTestPower()
    es_80 = float(np.asarray(pwr.solve_power(effect_size=None, nobs=len(df_main), alpha=0.05, power=0.80, alternative="two-sided")).item())
    r_min_80 = float(es_80 / np.sqrt(es_80 ** 2 + 1.0))
    print(f"\n=== 4. PUISSANCE STATISTIQUE (n={len(df_main)}, alpha=0.05, puissance=80%) ===")
    print(f"  Effet minimal détectable : |r| >= {r_min_80:.3f}")

    summary = {
        "n_main": int(len(df_main)),
        "n_cut": int(len(df_cut)),
        "gain_mae_bei": gain_obs,
        "p_perm": p_perm,
        "r_ipw": r_ipw,
        "r_min_80pct_power": r_min_80,
    }
    (proc_dir / "phase4_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
