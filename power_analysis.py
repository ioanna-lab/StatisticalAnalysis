"""
power_analysis.py
=================
Lab: Statistical Analysis — Marketing Channel Performance
Part 4: Statistical power analysis and sample size planning

What is statistical power?
---------------------------
Power = P(reject H₀ | H₀ is false)
     = probability of detecting a real difference when one truly exists
     = 1 - β  (β = probability of a Type II error / false negative)

Standard target: 80% power (β = 0.20). This means:
  - If a real CPA difference exists between channels, we have an 80%
    chance of detecting it with our sample.
  - We accept a 20% chance of missing a real difference (false negative).

Why does this matter for budget decisions?
------------------------------------------
If our test is underpowered (say 40% power), we will MISS real differences
60% of the time. We might conclude "no significant difference" and not
reallocate budget — even when one channel genuinely outperforms another.

Underpowered tests are just as dangerous as uncorrected multiple comparisons:
one wastes budget through false positives, the other through false negatives.

Simulation approach (empirical power)
--------------------------------------
Rather than relying on analytical formulas (which assume normality),
we simulate the experiment thousands of times:
1. Generate synthetic CPA data for two channels from known distributions
2. Run a t-test on each simulated dataset
3. Count how often we correctly reject H₀
4. Power = proportion of simulations that rejected H₀

This approach captures the non-normal nature of real CPA distributions
and gives us more accurate power estimates.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="muted")

np.random.seed(42)   # reproducibility — results will be identical every run

# ══════════════════════════════════════════════════════════════════════════════
# Load data and extract baseline CPA parameters
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 65)
print("  Part 4 — Power Analysis & Sample Size Planning")
print("=" * 65)

try:
    df = pd.read_csv("marketing_data.csv")
    print(f"\n✓ Loaded marketing_data.csv ({len(df)} rows)")
except FileNotFoundError:
    raise FileNotFoundError("Run data_exploration.py first.")

# Load correction results if available (for the adequacy assessment in Step 7c)
try:
    cpa_df    = pd.read_csv("cpa_comparison_results.csv")
    fisher_df = pd.read_csv("fisher_comparison_results.csv")
    have_results = True
except FileNotFoundError:
    have_results = False
    print("  (No comparison results found — run statistical_analysis.py for full adequacy assessment)")

channels = sorted(df["Marketing_Channel"].unique())
cpa_cap  = df["CPA"].quantile(0.99)   # same cap as statistical_analysis.py

# Compute observed CPA statistics per channel
channel_stats = {}
for ch in channels:
    cpa_vals = df[df["Marketing_Channel"] == ch]["CPA"].dropna()
    cpa_vals = cpa_vals[cpa_vals <= cpa_cap]
    channel_stats[ch] = {
        "mean": cpa_vals.mean(),
        "std":  cpa_vals.std(),
        "n":    len(cpa_vals),
    }

print("\n── Observed CPA parameters (basis for power simulation) ─────────")
for ch, s in channel_stats.items():
    print(f"  {ch:<25}  mean=£{s['mean']:.2f}  std=£{s['std']:.2f}  n={s['n']}")

# Use the median channel mean as the "base" for simulation
# and the median CV (coefficient of variation) as the noise model
base_cpa     = np.median([s["mean"] for s in channel_stats.values()])
median_cv    = np.median([s["std"] / s["mean"] for s in channel_stats.values()])
sim_std_frac = median_cv   # std as a fraction of mean (typically 0.5–1.5 for CPA)

print(f"\n  Simulation baseline CPA:  £{base_cpa:.2f}")
print(f"  Coefficient of variation: {sim_std_frac:.2f}  "
      f"(std = {sim_std_frac*100:.0f}% of mean)")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7A  Empirical power function
# ══════════════════════════════════════════════════════════════════════════════

def empirical_power_cpa(
    true_diff_pct: float,   # true difference in CPA as % of base CPA
    base_cpa: float,        # baseline mean CPA for channel A
    n_campaigns: int,       # number of campaigns per channel (sample size)
    n_sim: int = 1000,      # number of Monte Carlo simulations
    alpha: float = 0.05,    # significance threshold
    cv: float = None,       # coefficient of variation (std/mean)
) -> float:
    """
    Estimates the probability of detecting a CPA difference of `true_diff_pct`
    given `n_campaigns` observations per channel.

    Returns: power (float between 0 and 1)

    The simulation:
    - Channel A has mean CPA = base_cpa
    - Channel B has mean CPA = base_cpa × (1 + true_diff_pct)
    - Both have std = mean × cv (log-normal approximation via normal with cap)
    - We run n_sim experiments, each with n_campaigns observations per channel
    - Power = proportion of experiments that correctly detect the difference
    """
    if cv is None:
        cv = sim_std_frac

    mean_b = base_cpa * (1 + true_diff_pct)
    std_a  = base_cpa * cv
    std_b  = mean_b   * cv

    rejections = 0
    for _ in range(n_sim):
        # Generate CPA samples — cap negative values at 10% of mean
        # (CPA can't be zero or negative in practice)
        sample_a = np.random.normal(base_cpa, std_a, n_campaigns)
        sample_b = np.random.normal(mean_b,   std_b, n_campaigns)
        sample_a = np.clip(sample_a, base_cpa * 0.1, None)
        sample_b = np.clip(sample_b, mean_b   * 0.1, None)

        _, p = ttest_ind(sample_a, sample_b, equal_var=False)
        if p < alpha:
            rejections += 1

    return rejections / n_sim


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7B  Power curves: effect size × sample size grid
# ══════════════════════════════════════════════════════════════════════════════

effect_sizes = [0.05, 0.10, 0.15, 0.20]    # 5%, 10%, 15%, 20% CPA difference
n_campaigns_range = [30, 60, 90, 120, 180]  # campaigns per channel

print("\n── Calculating power curves (this takes ~30–60 seconds) ─────────")
power_records = []

for eff in effect_sizes:
    for n in n_campaigns_range:
        pwr = empirical_power_cpa(
            true_diff_pct=eff,
            base_cpa=base_cpa,
            n_campaigns=n,
            n_sim=1000
        )
        power_records.append({
            "Effect_Size_Pct": int(eff * 100),
            "N_Campaigns":     n,
            "Power":           round(pwr, 3),
        })
        print(f"  Effect={eff*100:.0f}%  n={n:3d}  → power={pwr:.3f}")

power_df = pd.DataFrame(power_records)
power_df.to_csv("power_analysis_results.csv", index=False)
print("\n✓ Saved: power_analysis_results.csv")

# ── Print formatted table ─────────────────────────────────────────────────────
print("\n── Power table (rows=effect size, cols=n campaigns per channel) ──")
pivot = power_df.pivot(
    index="Effect_Size_Pct", columns="N_Campaigns", values="Power"
)
pivot.index.name = "Effect (%)"
pivot.columns.name = "N campaigns"
print(pivot.to_string())


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7B  Visualise power curves
# ══════════════════════════════════════════════════════════════════════════════

fig, ax = plt.subplots(figsize=(9, 6))

colors = ["#C44E52", "#DD8452", "#55A868", "#4C72B0"]
for (eff, grp), color in zip(power_df.groupby("Effect_Size_Pct"), colors):
    ax.plot(
        grp["N_Campaigns"], grp["Power"],
        marker="o", linewidth=2, label=f"{eff}% CPA difference",
        color=color
    )

# 80% power reference line — the standard target
ax.axhline(0.80, color="black", linestyle="--", linewidth=1.5,
           label="80% power target")

# Shade the underpowered region
ax.axhspan(0, 0.80, alpha=0.05, color="red")
ax.text(30.5, 0.40, "Underpowered\nzone", color="red", fontsize=9, alpha=0.7)

ax.set_xlabel("Number of Campaigns per Channel", fontsize=12)
ax.set_ylabel("Statistical Power", fontsize=12)
ax.set_title("Power Curves for CPA Comparison\n"
             "Each line = a different true CPA difference between channels",
             fontweight="bold")
ax.set_ylim(0, 1.05)
ax.set_xticks(n_campaigns_range)
ax.legend(fontsize=10, loc="lower right")
ax.yaxis.set_major_formatter(mticker := plt.FuncFormatter(lambda y, _: f"{y:.0%}"))

plt.tight_layout()
plt.savefig("power_analysis_cpa.png", dpi=150, bbox_inches="tight")
plt.close()
print("\n✓ Saved: power_analysis_cpa.png")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7C  Minimum sample size for 80% power
# ══════════════════════════════════════════════════════════════════════════════
# The actual sample sizes in our dataset:
actual_n = {ch: channel_stats[ch]["n"] for ch in channels}

print("\n── Minimum campaigns needed for 80% power ───────────────────────")
TARGET_POWER = 0.80

all_n_test = list(range(10, 300, 10))  # finer grid for minimum-finding

print(f"\n  {'Effect':>10}  {'Min N needed':>15}  {'Min N (per channel)':>20}  Status")
print("  " + "-" * 65)

for eff in effect_sizes:
    min_n = None
    for n in all_n_test:
        pwr = empirical_power_cpa(eff, base_cpa, n, n_sim=500)
        if pwr >= TARGET_POWER:
            min_n = n
            break

    # The smallest actual per-channel sample size limits all comparisons
    smallest_actual = min(actual_n.values())
    if min_n is not None:
        status = "✓ sufficient" if smallest_actual >= min_n else f"✗ need {min_n - smallest_actual} more"
    else:
        status = "✗ needs >300"

    print(f"  {eff*100:>9.0f}%  {min_n if min_n else '>300':>15}  "
          f"{smallest_actual:>20}  {status}")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7D  Adequacy assessment for FDR-significant pairs
# ══════════════════════════════════════════════════════════════════════════════
# For each pair that survived FDR correction in statistical_analysis.py,
# we calculate: what power did we actually have to detect this observed difference?

if have_results:
    sig_cpa = cpa_df[cpa_df["Sig_FDR"]].copy()

    print("\n── Power adequacy for FDR-significant CPA pairs ─────────────────")
    if len(sig_cpa) == 0:
        print("  No CPA pairs survived FDR correction — "
              "no adequacy assessment needed.")
        print("  Interpretation: Either no real differences exist, or the")
        print("  sample is underpowered to detect small effects.")
        print(f"\n  With ~{min(actual_n.values())} campaigns per channel, "
              f"we have 80% power to detect:")
        for eff in effect_sizes:
            pwr = empirical_power_cpa(eff, base_cpa,
                                      min(actual_n.values()), n_sim=500)
            print(f"    {eff*100:.0f}% CPA difference → power = {pwr:.0%}")
    else:
        for _, row in sig_cpa.iterrows():
            ch_a, ch_b = row["Channel_A"], row["Channel_B"]
            obs_diff_pct = abs(row["Pct_Diff"]) / 100
            n_a = channel_stats[ch_a]["n"]
            n_b = channel_stats[ch_b]["n"]
            n_min = min(n_a, n_b)
            pwr = empirical_power_cpa(obs_diff_pct, row["Mean_CPA_A"], n_min)
            print(f"  {ch_a} vs {ch_b}: obs diff={obs_diff_pct*100:.1f}%  "
                  f"n_min={n_min}  power={pwr:.0%}")
            if pwr < 0.80:
                # How many more would we need?
                for extra in range(10, 300, 10):
                    p2 = empirical_power_cpa(obs_diff_pct, row["Mean_CPA_A"],
                                             n_min + extra)
                    if p2 >= 0.80:
                        print(f"    → Need {extra} more campaigns per channel "
                              f"for 80% power")
                        break

    sig_fisher = fisher_df[fisher_df["Sig_FDR"]].copy()
    print("\n── Power adequacy for FDR-significant conversion rate pairs ─────")
    if len(sig_fisher) == 0:
        print("  No conversion rate pairs survived FDR correction.")
    else:
        for _, row in sig_fisher.iterrows():
            print(f"  {row['Channel_A']} vs {row['Channel_B']}: "
                  f"rates {row['Rate_A']:.1%} vs {row['Rate_B']:.1%}  "
                  f"p_adj={row['p_value_fdr']:.4f}")
            print("  (Fisher's test on full population counts — "
                  "power assessment via simulation not required)")

print("\n✓ Part 4 complete. Files saved:")
print("  power_analysis_results.csv  — power values across all effect/n combinations")
print("  power_analysis_cpa.png      — power curves plot")
