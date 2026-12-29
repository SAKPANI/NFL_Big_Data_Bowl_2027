# Does 10 Hz Combine Braking Predict NFL Receiver Separation?
**A Leak-Free Evaluation of the *Break Efficiency Index* (BEI) and Cross-Drill Reliability**

---

## 1. Title & Executive Summary
Wide receiver (`WR`) separation in the NFL is rarely won in a straight line; it is created at the break point (*cut*), where a receiver decelerates sharply to freeze a defensive back and re-accelerates out of the stem. Traditional NFL Scouting Combine stopwatches (`forty`, `ten_yd_split`) capture linear speed and burst but miss deceleration mechanics, while classical agility tests (`three_cone`, `short_shuttle`) are missing for over 60% of prospects.

Using **10 Hz NFL Scouting Combine sensor data** (2023–2025 draft classes) and **regular-season NFL tracking/play-level performance** (`player_play.csv`), we introduce the **Break Efficiency Index (`BEI`)**, a kinematic metric quantifying peak deceleration and `0.5 s` post-break re-acceleration across three standardized Combine break routes (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`). We test whether `BEI` predicts context-adjusted regular-season separation (`separation_at_pass_forward`, `n = 73` WRs) under a strictly leak-free validation framework.

**Key Finding:** While 10 Hz braking kinematics are reliable within a repeated drill (`peak_decel` `r = 0.82` on `COMEBACK_ROUTE_RIGHT`), consistency collapses across different routes (`peak_decel` `r = 0.000`). Consequently, **`BEI` does not predict regular-season NFL separation** (`r = +0.021`, 95% CI `[-0.28, +0.28]`, `p_FDR = 0.968`), whereas a classic Combine baseline (`height`, `weight`, `forty`, `ten_yd_split`) achieves `R² = +0.147` in player-grouped cross-validation. For NFL front offices, this rigorous null result prevents scouting departments from chasing single-rep drill noise and provides a concrete protocol fix.

---

## 2. Methodology & Feature Engineering

### Data Scope & Survivorship Bias
From 510 Combine prospects (2023–2025), **107 WRs** have Combine sensor tracking, **83** appear in regular-season (`REG`) NFL games, and **73** meet our minimum reliability threshold (`>= 30` non-penalized `separation_at_pass_forward` snaps). Filtering to active NFL contributors introduces substantial **survivorship bias** (*Figure 1*): the 73 included WRs are more athletic (`ngs_athleticism_score` `75.8` vs. `69.2`), faster (`4.46 s` vs. `4.50 s` 40-yard dash), drafted higher (mean pick `118` vs. `197`), and include far fewer undrafted free agents (`8/73 = 11%` vs. `22/34 = 65%`).

> **[Insert Figure 1: `fig1_biais_selection.png` — Survivorship Bias: Included (`n=73`) vs. Excluded (`n=34`) WRs]**

### 10 Hz Combine Sensor Processing & `BEI` Definition
After filtering `combine_tracking.csv` to `entity_type == 'PLAYER'` (removing 32,095 ball-tracking rows), we smooth `(x, y)` coordinates across `335` WR trials (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`) using a **Savitzky-Golay filter** (`window = 7` frames / `0.7 s`, polynomial order `2`), which closely matches sensor-provided speed (`corr(s) = 0.9992`) and acceleration (`corr(a) = 0.9733`).

For each trial, we detect active movement onset (`v > 1.5 yd/s`), locate the break point (`t_cut`) at peak angular velocity `|ω|`, and anchor post-break re-acceleration on the **actual minimum-speed frame (`i_min`)** around the break (*Figure 2*). We define the **Break Efficiency Index (`BEI`)** as:
> *The standardized mean (drill-level z-score) of peak tangential deceleration around the break (`peak_decel`) and `0.5 s` post-minimum re-acceleration (`reaccel_05`).*

> **[Insert Figure 2: `fig2_trajectoires_cut.png` — `COMEBACK_ROUTE_RIGHT` Trajectories & Break-Aligned Kinematic Profile]**

### Context-Adjusted NFL Target with Empirical Bayes Shrinkage (`k = 20`)
Raw NFL separation varies heavily by route type (`HITCH` `3.07 yd` vs. `GO` `2.60 yd`), coverage scheme (`MAN_COVERAGE` vs. `ZONE_COVERAGE`), and pre-snap `cushion`. We therefore compute play-level OLS residuals of `separation_at_pass_forward` adjusted for `(route_ran, team_coverage_man_zone, cushion)` across all `REG` snaps. To prevent noisy low-snap players from distorting correlations, we aggregate per WR using **Empirical Bayes shrinkage (`k = 20`)**:
$$\text{sep\_adj}_i = \frac{n_i \cdot \bar{r}_i + 20 \cdot \mu}{n_i + 20}$$
which pulls low-volume receivers toward the league-wide WR residual mean $\mu$.

### Leak-Free Validation & Selection-Bias Adjustment
To guarantee **zero data leakage**:
1. **In-Fold `BEI` Standardization:** Inside every `GroupKFold` (`5 folds × 10 repeats`, grouped strictly by `nfl_id`), drill-level means and standard deviations for `BEI` are fitted **only on training-fold players** and applied to held-out players.
2. **Pre-Registered FDR Control:** All 9 hypothesis tests (`H1–H4`) were pre-registered prior to modeling and corrected via Benjamini-Hochberg (`fdr_bh`, `α = 0.05`).
3. **Enriched IPW Selection Adjustment:** We fit a logistic inclusion model (`n = 107`) using Combine measurables **plus** `draft_year` (accounting for 3-season vs. 1-season NFL exposure), `is_udfa`, and `draft_round`, then evaluate the inverse-probability-weighted (`IPW`) correlation.

---

## 3. Key Findings & Visual Analysis

### Finding 1: High Intra-Drill Reliability Collapses Across Different Routes
Within a single repeated drill, 10 Hz sensors are highly reliable (*Figure 3*): `FORTY_YARD_DASH` `v_max` achieves `r = 0.898` (95% CI `[0.85, 0.93]`, `n = 82`), `GAUNTLET_DRILL` `peak_decel` achieves `r = 0.628` (`[0.49, 0.74]`, `n = 93`), and `COMEBACK_ROUTE_RIGHT` `peak_decel` reaches `r = 0.820` (`[0.46, 0.95]`, `n = 12`). However, **across different break routes** (`CURL`, `COMEBACK`, `DAGGER`), within-player consistency collapses (`v_max`: `r = 0.198`; `peak_decel`: `r = 0.000`; `reaccel_05`: `r = 0.014`).

> **[Insert Figure 3: `fig3_fiabilite.png` — Intra-Drill vs. Inter-Route Reliability]**

### Finding 2: Combine `BEI` Does Not Predict Regular-Season NFL Separation
None of the 9 pre-registered tests survive multiple-testing correction (*Table 1*, *Figure 4*). Across all `REG` routes (`H3a`), `BEI` correlates at `r = +0.021` (95% CI `[-0.277, +0.284]`, `p_FDR = 0.968`); controlling for classic Combine measurables (`H3b`) yields `r_partial = +0.050` (`[-0.239, +0.288]`, `p_FDR = 0.968`). Crucially, `H4` confirms no separation advantage on break routes (`r = -0.043`) or against `MAN_COVERAGE` (`r = -0.134`) compared to `GO` routes (`r = -0.114`) or `ZONE_COVERAGE` (`r = +0.022`).

**Table 1 — Pre-Registered Hypothesis Tests (`H1–H4`, Benjamini-Hochberg FDR)**

| Hypothesis | n | r | 95% Bootstrap CI | Raw p | FDR p |
|---|---:|---:|---|---:|---:|
| H1: `peak_decel_z` → `sep_adj_cut` | 71 | -0.001 | [-0.244, +0.228] | 0.990 | 0.990 |
| H2a: `reaccel_05_z` → `sep_adj_cut` | 71 | -0.067 | [-0.326, +0.174] | 0.578 | 0.968 |
| H2b: `speed_retention_z` → `sep_adj_cut` | 71 | -0.085 | [-0.284, +0.159] | 0.479 | 0.968 |
| H3a: `BEI` → `sep_adj_all` | 73 | +0.021 | [-0.277, +0.284] | 0.860 | 0.968 |
| H3b: `BEI` → `sep_adj_all` \| Classic | 73 | +0.050 | [-0.239, +0.288] | 0.673 | 0.968 |
| H4a: `BEI` → `sep_adj_cut` | 71 | -0.043 | [-0.308, +0.195] | 0.722 | 0.968 |
| H4b: `BEI` → `sep_adj_go` | 67 | -0.114 | [-0.438, +0.199] | 0.357 | 0.968 |
| H4c: `BEI` → `sep_adj_man` | 68 | -0.134 | [-0.370, +0.094] | 0.277 | 0.968 |
| H4d: `BEI` → `sep_adj_zone` | 77 | +0.022 | [-0.250, +0.259] | 0.851 | 0.968 |

> **[Insert Figure 4: `fig4_bei_vs_separation.png` — Combine `BEI` vs. Context-Adjusted NFL Separation]**

### Finding 3: Classic Combine Outperforms In-Fold `BEI` in Cross-Validation
In leak-free `5×10` player-grouped CV (*Table 2*, *Figure 5*), the **Classic Combine (Ridge)** baseline (`height`, `weight`, `forty`, `ten_yd_split`) explains meaningful out-of-sample variance (`R² = +0.147 ± 0.253`, `MAE = 0.138 ± 0.024 yd`) over the naive mean (`R² = -0.102`). Adding in-fold `BEI` degrades generalization (`R² = +0.084 ± 0.234`, `MAE = 0.143 yd`), as do full kinematics (`R² = +0.071`) and non-linear `HistGradientBoosting` (`R² = +0.079`).

**Table 2 — Leak-Free Player-Grouped Cross-Validation (`5×10`, `n = 73` WRs)**

| Model | Mean R² (± SD) | Mean MAE (yd, ± SD) |
|---|---:|---:|
| 1. Naive (Mean) | -0.102 (± 0.169) | 0.163 (± 0.030) |
| 2. Classic Combine (Ridge) | **+0.147 (± 0.253)** | **0.138 (± 0.024)** |
| 3. Classic + `BEI` (Ridge, in-fold) | +0.084 (± 0.234) | 0.143 (± 0.024) |
| 4. Classic + Full Kinematics (Ridge) | +0.071 (± 0.245) | 0.144 (± 0.026) |
| 5. Classic + `BEI` (HistGradientBoosting) | +0.079 (± 0.229) | 0.142 (± 0.025) |

> **[Insert Figure 5: `fig5_comparaison_modeles.png` — Out-of-Sample Model Comparison]**

### Finding 4: Robustness to Snap Thresholds, Enriched IPW, and Power
The null result is invariant across snap thresholds (`n_sep >= 15`: `r = -0.023`; `>= 50`: `r = +0.008`) and after **enriched IPW correction** (`r_ipw = -0.036`, *Figure 6*). Using the exact Fisher z-transformation, `n = 73` provides 80% power (`α = 0.05`) to detect effects of `|r| >= 0.323`. Large predictive effects are therefore ruled out, while subtle effects (`|r| < 0.25`) remain below detection power.

> **[Insert Figure 6: `fig6_robustesse_puissance.png` — Forest Plot of Hypotheses, IPW & Statistical Power]**

---

## 4. Football Application
A rigorously proven null result is an actionable **decision-support guardrail** for NFL scouting and analytics departments:
1. **Do Not Grade Route Braking from Single-Rep Combine Drills:** Because inter-route reliability is near zero (`peak_decel` `r = 0.000`), evaluating a prospect's deceleration from one isolated `CURL` or `COMEBACK` rep primarily grades quarterback-receiver timing and drill pacing rather than a stable athletic trait.
2. **Mandate Multi-Repetition Protocols at the Combine:** Given strong intra-drill reliability (`r = 0.82` on `COMEBACK_ROUTE_RIGHT`), teams and league organizers should require **2–3 standardized repetitions** per break route—ideally with controlled stems—to separate true motor skill from execution noise.
3. **Anchor Draft Boards on Proven Signal:** Today, frame and linear speed (`R² = +0.147`) remain more reliable predictors of context-adjusted NFL separation than single-rep route kinematics.

---

## 5. Limitations & Next Steps
- **Measurement-Error Attenuation:** Near-zero inter-route reliability attenuates any true underlying correlation; our findings prove that *current single-rep Combine route tracking* fails to predict NFL separation, not that braking biomechanics are irrelevant in football.
- **Unopposed Combine Environment:** Combine drills lack press coverage, leverage, and route-stem deception—key drivers of NFL separation.
- **Sample Size & Exposure:** `n = 73` WRs limits power for small effects (`|r| < 0.32`).
- **Next Steps:** Compare **in-game 10 Hz break kinematics** (from `game_tracking`) directly against Combine reps to quantify how defensive coverage alters a receiver's deceleration profile.
