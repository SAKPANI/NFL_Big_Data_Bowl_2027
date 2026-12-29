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
From 510 Combine prospects (2023–2025), **107 WRs** have Combine sensor tracking, **83** appear in regular-season (`REG`) NFL games, and **73** meet our minimum reliability threshold (`>= 30` non-penalized `separation_at_pass_forward` snaps). Filtering to active NFL contributors introduces substantial **survivorship bias**: the 73 included WRs are more athletic (`ngs_athleticism_score` `75.8` vs. `69.2`), faster (`4.46 s` vs. `4.50 s` 40-yard dash), drafted higher (mean pick `118` vs. `197`), and include far fewer undrafted free agents (`8/73 = 11%` vs. `22/34 = 65%`).

![Survivorship Bias: Included vs. Excluded WRs](../outputs/fig1_survivorship_bias.png)
*Figure 1 — Takeaway: Active NFL WRs (`n = 73`) are significantly faster, more athletic, and drafted higher than excluded prospects (`n = 34`), necessitating formal selection-bias adjustment.*

### 10 Hz Combine Sensor Processing & `BEI` Pipeline
After filtering `combine_tracking.csv` to `entity_type == 'PLAYER'` (removing 32,095 ball-tracking rows), we smooth `(x, y)` coordinates across `335` WR trials (`CURL_ROUTE_RIGHT`, `COMEBACK_ROUTE_RIGHT`, `DAGGER_ROUTE_LEFT`) using a **Savitzky-Golay filter** (`window = 7` frames / `0.7 s`, polynomial order `2`), matching sensor-provided speed (`corr(s) = 0.9992`) and acceleration (`corr(a) = 0.9733`).

For each trial, we detect active movement onset (`v > 1.5 yd/s`), locate the break point (`t_cut`) at peak angular velocity `|ω|`, and anchor post-break re-acceleration on the **actual minimum-speed frame (`i_min`)** around the break. We define the **Break Efficiency Index (`BEI`)** as:
> *The standardized mean (drill-level z-score) of peak tangential deceleration around the break (`peak_decel`) and `0.5 s` post-minimum re-acceleration (`reaccel_05`).*

![BEI Pipeline Overview](../outputs/fig0_bei_pipeline.png)
*Figure 0 — Takeaway: Four-stage leak-free pipeline converting raw 10 Hz Combine tracking into in-fold `BEI` z-scores linked to context-adjusted NFL separation.*

![COMEBACK_ROUTE_RIGHT Trajectories & Kinematic Profile](../outputs/fig2_cut_trajectories.png)
*Figure 2 — Takeaway: Aligning 10 Hz trajectories on the angular-velocity break point cleanly isolates the deceleration trough (`t = 0 s`) and subsequent re-acceleration.*

### Context-Adjusted NFL Target with Empirical Bayes Shrinkage (`k = 20`)
Raw NFL separation varies heavily by route type (`HITCH` `3.07 yd` vs. `GO` `2.60 yd`), coverage scheme (`MAN_COVERAGE` vs. `ZONE_COVERAGE`), and pre-snap `cushion`. We compute play-level OLS residuals of `separation_at_pass_forward` adjusted for `(route_ran, team_coverage_man_zone, cushion)` across all `REG` snaps, then aggregate per WR using **Empirical Bayes shrinkage (`k = 20`)**:
$$\text{sep\_adj}_i = \frac{n_i \cdot \bar{r}_i + 20 \cdot \mu}{n_i + 20}$$
which pulls low-volume receivers toward the league-wide WR residual mean $\mu$.

### Leak-Free Validation & Selection-Bias Adjustment
To guarantee **zero data leakage**:
1. **In-Fold `BEI` Standardization:** Inside every `GroupKFold` (`5 folds × 10 repeats`, grouped strictly by `nfl_id`), drill-level means and standard deviations for `BEI` are fitted **only on training-fold players** and applied to held-out players.
2. **Pre-Registered FDR Control:** All 9 hypothesis tests (`H1–H4`) were pre-registered prior to modeling and corrected via Benjamini-Hochberg (`fdr_bh`, `α = 0.05`).
3. **Enriched IPW Selection Adjustment:** We fit a logistic inclusion model (`n = 107`) using Combine measurables **plus** `draft_year` (accounting for 3-season vs. 1-season exposure), `is_udfa`, and `draft_round`, then compute the inverse-probability-weighted (`IPW`) correlation.

---

## 3. Key Findings & Visual Analysis

### Finding 1: High Intra-Drill Reliability Collapses Across Different Routes
Within a single repeated drill, 10 Hz sensors are highly reliable: `FORTY_YARD_DASH` `v_max` achieves `r = 0.898` (95% CI `[0.85, 0.93]`, `n = 82`), `GAUNTLET_DRILL` `peak_decel` achieves `r = 0.628` (`[0.49, 0.74]`, `n = 93`), and `COMEBACK_ROUTE_RIGHT` `peak_decel` reaches `r = 0.820` (`[0.46, 0.95]`, `n = 12`). However, **across different break routes** (`CURL`, `COMEBACK`, `DAGGER`), within-player consistency collapses (`v_max`: `r = 0.198`; `peak_decel`: `r = 0.000`; `reaccel_05`: `r = 0.014`).

![Intra-Drill vs. Inter-Route Reliability](../outputs/fig3_drill_reliability.png)
*Figure 3 — Takeaway: Braking mechanics are repeatable within the same drill (`r ≥ 0.63`) but do not generalize across different route drills (`r = 0.00`).*

### Finding 2: Combine `BEI` Does Not Predict Regular-Season NFL Separation
None of the 9 pre-registered tests survive multiple-testing correction (*Table 1*). Across all `REG` routes (`H3a`), `BEI` correlates at `r = +0.021` (95% CI `[-0.277, +0.284]`, `p_FDR = 0.968`); controlling for classic Combine measurables (`H3b`) yields `r_partial = +0.050` (`[-0.239, +0.288]`, `p_FDR = 0.968`). Crucially, `H4` confirms no separation advantage on break routes (`r = -0.043`) or against `MAN_COVERAGE` (`r = -0.134`) compared to `GO` routes (`r = -0.114`) or `ZONE_COVERAGE` (`r = +0.022`).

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

![Combine BEI vs. Context-Adjusted NFL Separation](../outputs/fig4_bei_vs_separation.png)
*Figure 4 — Takeaway: Across 73 NFL WRs, higher Combine `BEI` shows no linear relationship with context-adjusted regular-season separation (`r = +0.021`, `p_FDR = 0.968`).*

### Finding 3: Classic Combine Outperforms In-Fold `BEI` in Cross-Validation
In leak-free `5×10` player-grouped CV (*Table 2*), the **Classic Combine (Ridge)** baseline (`height`, `weight`, `forty`, `ten_yd_split`) explains meaningful out-of-sample variance (`R² = +0.147 ± 0.253`, `MAE = 0.138 ± 0.024 yd`) over the naive mean (`R² = -0.102`). Adding in-fold `BEI` degrades generalization (`R² = +0.084 ± 0.234`, `MAE = 0.143 yd`), as do full kinematics (`R² = +0.071`) and non-linear `HistGradientBoosting` (`R² = +0.079`).

**Table 2 — Leak-Free Player-Grouped Cross-Validation (`5×10`, `n = 73` WRs)**

| Model | Mean R² (± SD) | Mean MAE (yd, ± SD) |
|---|---:|---:|
| 1. Naive (Mean) | -0.102 (± 0.169) | 0.163 (± 0.030) |
| 2. Classic Combine (Ridge) | **+0.147 (± 0.253)** | **0.138 (± 0.024)** |
| 3. Classic + `BEI` (Ridge, in-fold) | +0.084 (± 0.234) | 0.143 (± 0.024) |
| 4. Classic + Full Kinematics (Ridge) | +0.071 (± 0.245) | 0.144 (± 0.026) |
| 5. Classic + `BEI` (HistGradientBoosting) | +0.079 (± 0.229) | 0.142 (± 0.025) |

![Out-of-Sample Model Comparison](../outputs/fig5_model_comparison.png)
*Figure 5 — Takeaway: Classic Combine measurables remain the best out-of-sample baseline (`R² = +0.147`); adding 10 Hz `BEI` or non-linear trees reduces CV performance.*

### Finding 4: Robustness to Snap Thresholds, Enriched IPW, and Power
The null result is invariant across snap thresholds (`n_sep >= 15`: `r = -0.023`; `>= 50`: `r = +0.008`) and after **enriched IPW correction** (`r_ipw = -0.036`). Using the exact Fisher z-transformation, `n = 73` provides 80% power (`α = 0.05`) to detect effects of `|r| >= 0.323`. Large predictive effects are ruled out, while subtle effects (`|r| < 0.25`) remain below detection power.

![Robustness & Statistical Power Forest Plot](../outputs/fig6_robustness_power.png)
*Figure 6 — Takeaway: All 9 pre-registered hypotheses and the IPW-adjusted estimate cluster tightly around zero inside the underpowered band (`|r| < 0.323`).*

---

## 4. Football Application
A rigorously proven null result is an actionable **decision-support guardrail** for NFL scouting and coaching staffs:
1. **For Scouts & Draft Analytics — Do Not Grade Single-Rep Route Braking:** Because inter-route reliability is near zero (`peak_decel` `r = 0.000`), grading a prospect's deceleration from one isolated `CURL` or `COMEBACK` rep primarily reflects quarterback-receiver timing rather than a transferable athletic trait. Anchor draft boards on proven signal (`R² = +0.147` from frame and linear speed) until multi-rep Combine data exist.
2. **For Combine Operations — Mandate 2–3 Repetitions:** Given strong within-drill repeatability (`r = 0.820` on `COMEBACK_ROUTE_RIGHT`), teams and league organizers should require 2–3 standardized reps per break route to separate true motor skill from execution noise.
3. **For WR Coaches — Use 10 Hz Sensors for Practice Consistency:** While a single Combine rep does not predict NFL separation, our `r = 0.820` intra-drill reliability on `COMEBACK_ROUTE_RIGHT` proves that 10 Hz shoulder-pad sensors reliably track a receiver's mechanical repeatability when the route is repeated. WR coaches can deploy `peak_decel` and `reaccel_05` across 3–5 identical practice reps to monitor footwork consistency, detect late-week fatigue, and benchmark return-to-play deceleration symmetry after lower-body injuries.

---

## 5. Limitations & Next Steps
- **Measurement-Error Attenuation:** Near-zero inter-route reliability attenuates any true underlying correlation; our findings prove that *current single-rep Combine route tracking* fails to predict NFL separation, not that braking biomechanics are irrelevant in football.
- **Unopposed Combine Environment:** Combine drills lack press coverage, leverage, and route-stem deception—key drivers of NFL separation.
- **Sample Size & Exposure:** `n = 73` WRs limits power for small effects (`|r| < 0.32`).
- **Next Steps:** Compare **in-game 10 Hz break kinematics** (from `game_tracking`) directly against Combine reps to quantify how defensive coverage alters a receiver's deceleration profile.
