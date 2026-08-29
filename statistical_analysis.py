"""
statistical_analysis.py
=======================
Lab: Statistical Analysis — Marketing Channel Performance
Parts 2-3: Pairwise comparisons, effect sizes, multiple comparisons correction

Requires marketing_data.csv produced by data_exploration.py.

What we test and why
--------------------
We are comparing 4 marketing channels on two types of metric:

1. CONTINUOUS metric — CPA (Cost Per Acquisition)
   Test: Independent samples t-test (scipy.stats.ttest_ind)
   Why:  CPA is a continuous numeric variable. The t-test asks:
         "Is the mean CPA of channel A different from channel B?"
   Effect size: Cohen's d — tells us how large the difference is,
         not just whether it is statistically detectable.

2. BINARY outcome — Conversions vs Non-conversions
   Test: Fisher's Exact Test (scipy.stats.fisher_exact)
   Why:  Conversion is a binary event (converted or didn't).
         Fisher's exact test works on count data in a 2×2 table:
         [[conversions_A, non_conversions_A],
          [conversions_B, non_conversions_B]]
         It asks: "Is the conversion rate significantly different?"

Multiple comparisons problem
-----------------------------
With 4 channels we make C(4,2) = 6 pairwise comparisons per metric.
At α = 0.05, we expect 6 × 0.05 = 0.3 false positives just by chance.
That's almost 1 false alarm in every 3 tests — unacceptable for budget decisions.

We apply two corrections:
- Bonferroni: divide α by the number of tests. Very conservative. Controls
  the probability of *any* false positive (family-wise error rate).
  Good when false positives are very costly.
- Benjamini-Hochberg FDR: adjusts p-values to control the *rate* of false
  discoveries among all positive findings. Less conservative than Bonferroni,
  more power to detect real effects.
  Good when we have many tests and can tolerate a small proportion of
  false discoveries.

For budget allocation we prefer FDR — it gives us more signal while keeping
false discovery rate at 5%.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from itertools import combinations
from scipy import stats
from scipy.stats import ttest_ind, fisher_exact, false_discovery_control
import warnings
warnings.filterwarnings("ignore")

sns.set_theme(style="whitegrid", palette="muted")

# ══════════════════════════════════════════════════════════════════════════════
# Load data
# ══════════════════════════════════════════════════════════════════════════════

print("=" * 65)
print("  Parts 2-3 — Statistical Analysis & Multiple Comparisons")
print("=" * 65)

try:
    df = pd.read_csv("marketing_data.csv")
    print(f"\n✓ Loaded marketing_data.csv  ({len(df)} rows)")
except FileNotFoundError:
    raise FileNotFoundError("Run data_exploration.py first to generate marketing_data.csv")

channels = sorted(df["Marketing_Channel"].unique())
channel_pairs = list(combinations(channels, 2))
print(f"  Channels: {channels}")
print(f"  Channel pairs to compare: {len(channel_pairs)}")


# ══════════════════════════════════════════════════════════════════════════════
# PART 2A  T-tests on CPA (continuous metric)
# ══════════════════════════════════════════════════════════════════════════════

def interpret_cohens_d(d):
    """
    Cohen (1988) effect size thresholds for d.
    These tell us whether a statistically significant difference is also
    *practically* meaningful — a crucial distinction in business analytics.
    A tiny difference can be statistically significant with large samples
    but completely irrelevant to budget decisions.
    """
    d = abs(d)
    if d < 0.2:   return "negligible"
    elif d < 0.5: return "small"
    elif d < 0.8: return "medium"
    else:          return "large"


print("\n── Step 4: Pairwise t-tests on CPA ─────────────────────────────")
print("   H₀: The mean CPA of channel A equals the mean CPA of channel B")
print("   H₁: The mean CPAs are different (two-sided)\n")

cpa_results = []

for ch_a, ch_b in channel_pairs:
    # Extract per-campaign CPA for each channel, drop NaN
    cpa_a = df[df["Marketing_Channel"] == ch_a]["CPA"].dropna()
    cpa_b = df[df["Marketing_Channel"] == ch_b]["CPA"].dropna()

    # Filter out extreme outliers (>99th percentile) that could distort results.
    # This is a deliberate choice — we note it as a limitation in the memo.
    cap = df["CPA"].quantile(0.99)
    cpa_a = cpa_a[cpa_a <= cap]
    cpa_b = cpa_b[cpa_b <= cap]

    mean_a = cpa_a.mean()
    mean_b = cpa_b.mean()

    # Independent samples t-test (Welch's, which does NOT assume equal variance)
    # equal_var=False is the safer choice — we do not assume channels have
    # the same spread of CPA values.
    t_stat, p_val = ttest_ind(cpa_a, cpa_b, equal_var=False)

    # Difference from A's perspective: positive means B is more expensive
    diff = mean_b - mean_a
    pct_diff = (diff / mean_a) * 100

    # Cohen's d: standardised effect size
    # Pooled std = sqrt(average of the two variances)
    # This is appropriate when sample sizes are similar.
    pooled_std = np.sqrt((cpa_a.var() + cpa_b.var()) / 2)
    cohens_d = diff / pooled_std if pooled_std > 0 else 0.0
    effect_size = interpret_cohens_d(cohens_d)

    cpa_results.append({
        "Channel_A":    ch_a,
        "Channel_B":    ch_b,
        "Mean_CPA_A":   round(mean_a, 2),
        "Mean_CPA_B":   round(mean_b, 2),
        "Difference":   round(diff, 2),
        "Pct_Diff":     round(pct_diff, 1),
        "t_stat":       round(t_stat, 3),
        "p_value":      round(p_val, 6),
        "Cohens_d":     round(cohens_d, 3),
        "Effect_Size":  effect_size,
        "Sig_raw":      p_val < 0.05,
        "n_A":          len(cpa_a),
        "n_B":          len(cpa_b),
    })

    print(f"  {ch_a} vs {ch_b}")
    print(f"    Mean CPA: £{mean_a:.2f} vs £{mean_b:.2f}  "
          f"(diff={diff:+.2f}, {pct_diff:+.1f}%)")
    print(f"    t={t_stat:.3f}, p={p_val:.4f}, d={cohens_d:.3f} [{effect_size}]"
          f"  {'★ significant' if p_val < 0.05 else ''}\n")

cpa_df = pd.DataFrame(cpa_results)
print(f"Summary: {cpa_df['Sig_raw'].sum()} / {len(cpa_df)} pairs "
      f"significant at α=0.05 (uncorrected)")


# ══════════════════════════════════════════════════════════════════════════════
# PART 2B  Fisher's Exact Test on Conversions (binary outcome)
# ══════════════════════════════════════════════════════════════════════════════
# We aggregate clicks and conversions at channel level for Fisher's exact test.
# Fisher's exact test is preferable to a chi-squared test here because it
# gives an exact p-value regardless of cell count size.

print("\n── Step 5: Fisher's Exact Test on Conversion Rates ─────────────")
print("   H₀: Conversion rate of channel A equals conversion rate of channel B")
print("   H₁: Conversion rates differ (two-sided)\n")

# Aggregate to channel level: total clicks and total conversions
conv_agg = df.groupby("Marketing_Channel").agg(
    Conversions = ("Conversions", "sum"),
    Clicks      = ("Clicks",      "sum"),
).reset_index()
conv_agg["Non_Conversions"] = conv_agg["Clicks"] - conv_agg["Conversions"]
conv_agg["Rate"] = conv_agg["Conversions"] / conv_agg["Clicks"]
conv_agg = conv_agg.set_index("Marketing_Channel")

print("  Channel conversion summary:")
print(conv_agg[["Conversions", "Clicks", "Non_Conversions", "Rate"]]
      .round(4).to_string())
print()

fisher_results = []

for ch_a, ch_b in channel_pairs:
    conv_a    = int(conv_agg.loc[ch_a, "Conversions"])
    no_conv_a = int(conv_agg.loc[ch_a, "Non_Conversions"])
    conv_b    = int(conv_agg.loc[ch_b, "Conversions"])
    no_conv_b = int(conv_agg.loc[ch_b, "Non_Conversions"])

    # 2×2 contingency table
    # [[converted_A, not_converted_A],
    #  [converted_B, not_converted_B]]
    table = [[conv_a, no_conv_a],
             [conv_b, no_conv_b]]

    odds_ratio, p_val = fisher_exact(table, alternative="two-sided")

    rate_a   = conv_agg.loc[ch_a, "Rate"]
    rate_b   = conv_agg.loc[ch_b, "Rate"]
    diff     = rate_b - rate_a
    pct_diff = (diff / rate_a) * 100

    fisher_results.append({
        "Channel_A":   ch_a,
        "Channel_B":   ch_b,
        "Rate_A":      round(rate_a, 4),
        "Rate_B":      round(rate_b, 4),
        "Difference":  round(diff, 4),
        "Pct_Diff":    round(pct_diff, 1),
        "Odds_Ratio":  round(odds_ratio, 3),
        "p_value":     round(p_val, 6),
        "Sig_raw":     p_val < 0.05,
    })

    print(f"  {ch_a} vs {ch_b}")
    print(f"    Conv Rate: {rate_a:.1%} vs {rate_b:.1%}  "
          f"(diff={diff:+.4f}, {pct_diff:+.1f}%)")
    print(f"    OR={odds_ratio:.3f}, p={p_val:.4f}"
          f"  {'★ significant' if p_val < 0.05 else ''}\n")

fisher_df = pd.DataFrame(fisher_results)
print(f"Summary: {fisher_df['Sig_raw'].sum()} / {len(fisher_df)} pairs "
      f"significant at α=0.05 (uncorrected)")


# ══════════════════════════════════════════════════════════════════════════════
# PART 3  Multiple comparisons correction
# ══════════════════════════════════════════════════════════════════════════════

ALPHA = 0.05
n_cpa     = len(cpa_df)
n_fisher  = len(fisher_df)
n_total   = n_cpa + n_fisher

print("\n── Step 6: Multiple Comparisons Correction ──────────────────────")
print(f"\n  Total comparisons made:  {n_total}")
print(f"    CPA (t-test):          {n_cpa}")
print(f"    Conv Rate (Fisher's):  {n_fisher}")
print(f"\n  Expected false positives at α=0.05 (by chance alone):")
print(f"    {n_total} × 0.05 = {n_total * ALPHA:.1f}")
print("  → Without correction, roughly 1 'significant' result would be "
      "a false alarm.")

# ── Bonferroni correction ─────────────────────────────────────────────────────
# Very conservative: set a much lower threshold by dividing α by k tests.
# If ANY ONE of k tests falsely rejects H₀ under Bonferroni, the chance
# of that event is ≤ α overall (family-wise error rate control).
alpha_bonf_cpa    = ALPHA / n_cpa
alpha_bonf_fisher = ALPHA / n_fisher

cpa_df["Sig_Bonferroni"]    = cpa_df["p_value"]    < alpha_bonf_cpa
fisher_df["Sig_Bonferroni"] = fisher_df["p_value"] < alpha_bonf_fisher

print(f"\n  Bonferroni correction:")
print(f"    CPA:    adjusted α = {ALPHA}/{n_cpa} = {alpha_bonf_cpa:.4f}")
print(f"    Fisher: adjusted α = {ALPHA}/{n_fisher} = {alpha_bonf_fisher:.4f}")
print(f"    CPA significant after Bonferroni:    "
      f"{cpa_df['Sig_Bonferroni'].sum()} / {n_cpa}")
print(f"    Fisher significant after Bonferroni: "
      f"{fisher_df['Sig_Bonferroni'].sum()} / {n_fisher}")

# ── Benjamini-Hochberg FDR correction ────────────────────────────────────────
# Less conservative. Controls the *expected proportion* of false discoveries
# among all rejected hypotheses (rather than probability of any false positive).
# More appropriate when we want to identify as many real differences as possible
# while keeping the false discovery rate manageable.
#
# scipy.stats.false_discovery_control(ps, method='bh') returns adjusted p-values.
# A result is significant if the adjusted p-value < α.

cpa_pvals    = cpa_df["p_value"].values
fisher_pvals = fisher_df["p_value"].values

cpa_df["p_value_fdr"]    = false_discovery_control(cpa_pvals,    method="bh")
fisher_df["p_value_fdr"] = false_discovery_control(fisher_pvals, method="bh")

cpa_df["Sig_FDR"]    = cpa_df["p_value_fdr"]    < ALPHA
fisher_df["Sig_FDR"] = fisher_df["p_value_fdr"] < ALPHA

print(f"\n  Benjamini-Hochberg FDR correction:")
print(f"    CPA significant after FDR:    {cpa_df['Sig_FDR'].sum()} / {n_cpa}")
print(f"    Fisher significant after FDR: {fisher_df['Sig_FDR'].sum()} / {n_fisher}")

# ── Which pairs survive correction? ──────────────────────────────────────────
print("\n  CPA pairs surviving FDR correction:")
sig_cpa = cpa_df[cpa_df["Sig_FDR"]][
    ["Channel_A", "Channel_B", "Mean_CPA_A", "Mean_CPA_B",
     "Pct_Diff", "p_value", "p_value_fdr", "Cohens_d", "Effect_Size"]]
if len(sig_cpa):
    print(sig_cpa.to_string(index=False))
else:
    print("  None — no CPA differences survive FDR correction.")

print("\n  Conversion rate pairs surviving FDR correction:")
sig_fisher = fisher_df[fisher_df["Sig_FDR"]][
    ["Channel_A", "Channel_B", "Rate_A", "Rate_B",
     "Pct_Diff", "p_value", "p_value_fdr", "Odds_Ratio"]]
if len(sig_fisher):
    print(sig_fisher.to_string(index=False))
else:
    print("  None — no conversion rate differences survive FDR correction.")

# Save full results
cpa_df.to_csv("cpa_comparison_results.csv", index=False)
fisher_df.to_csv("fisher_comparison_results.csv", index=False)
print("\n✓ Saved: cpa_comparison_results.csv")
print("✓ Saved: fisher_comparison_results.csv")


# ══════════════════════════════════════════════════════════════════════════════
# Visualisation 1 — CPA p-value heatmap
# ══════════════════════════════════════════════════════════════════════════════
# A symmetric matrix where each cell shows the p-value for that channel pair.
# Red = significant (low p-value), Green = not significant.
# The diagonal is 1.0 (a channel compared to itself is always "equal").

fig, ax = plt.subplots(figsize=(7, 6))

# Build symmetric matrix
n_ch = len(channels)
pval_matrix = pd.DataFrame(np.ones((n_ch, n_ch)), index=channels, columns=channels)
for _, row in cpa_df.iterrows():
    pval_matrix.loc[row["Channel_A"], row["Channel_B"]] = row["p_value"]
    pval_matrix.loc[row["Channel_B"], row["Channel_A"]] = row["p_value"]

sns.heatmap(
    pval_matrix, annot=True, fmt=".4f", cmap="RdYlGn",
    vmin=0, vmax=0.1,     # cap at 0.1 to make significant range more visible
    linewidths=0.5, ax=ax,
    annot_kws={"size": 10}
)
ax.set_title("CPA Pairwise t-test P-values\n"
             "(red = more significant, diagonal = 1.0)",
             fontweight="bold")
plt.tight_layout()
plt.savefig("cpa_comparison_heatmap.png", dpi=150, bbox_inches="tight")
plt.close()
print("\n✓ Saved: cpa_comparison_heatmap.png")


# ══════════════════════════════════════════════════════════════════════════════
# Visualisation 2 — Conversion rate comparison bar chart
# ══════════════════════════════════════════════════════════════════════════════

fig, ax = plt.subplots(figsize=(8, 5))
conv_agg_plot = conv_agg.reset_index().sort_values("Rate", ascending=True)
bars = ax.barh(
    conv_agg_plot["Marketing_Channel"],
    conv_agg_plot["Rate"] * 100,
    color=["#4C72B0", "#DD8452", "#55A868", "#C44E52"]
)
for bar, val in zip(bars, conv_agg_plot["Rate"] * 100):
    ax.text(
        bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
        f"{val:.1f}%", va="center", ha="left", fontsize=10
    )
ax.set_xlabel("Conversion Rate (%)")
ax.set_title("Conversion Rate by Marketing Channel\n"
             "(total conversions / total clicks)", fontweight="bold")
plt.tight_layout()
plt.savefig("conversion_rate_comparison.png", dpi=150, bbox_inches="tight")
plt.close()
print("✓ Saved: conversion_rate_comparison.png")


# ══════════════════════════════════════════════════════════════════════════════
# Visualisation 3 — Correction method comparison
# ══════════════════════════════════════════════════════════════════════════════
# Shows how many comparisons survive each correction level.
# The "story" this chart tells: corrections reduce the number of
# "significant" findings, protecting against false alarms.

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
fig.suptitle("Effect of Multiple Comparisons Correction", fontweight="bold")

correction_labels = ["Uncorrected\n(α=0.05)", "Bonferroni", "FDR\n(Benjamini-Hochberg)"]

for ax, (title, df_res, bonf_col, fdr_col) in zip(
    axes,
    [("CPA (t-test)", cpa_df, "Sig_Bonferroni", "Sig_FDR"),
     ("Conversion Rate (Fisher's)", fisher_df, "Sig_Bonferroni", "Sig_FDR")]
):
    counts = [
        df_res["Sig_raw"].sum(),
        df_res[bonf_col].sum(),
        df_res[fdr_col].sum(),
    ]
    bars = ax.bar(correction_labels, counts,
                  color=["#C44E52", "#DD8452", "#55A868"], width=0.5)
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.05,
                str(count), ha="center", va="bottom", fontweight="bold")
    ax.set_ylim(0, len(df_res) + 1)
    ax.set_ylabel("# Significant Pairs")
    ax.set_title(title, fontweight="bold")
    ax.axhline(len(df_res) * 0.05, color="grey", linestyle="--",
               linewidth=1, label="Expected false positives")
    ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("correction_comparison.png", dpi=150, bbox_inches="tight")
plt.close()
print("✓ Saved: correction_comparison.png")

print("\n✓ Parts 2-3 complete. Files saved:")
print("  cpa_comparison_results.csv      — t-test results with corrections")
print("  fisher_comparison_results.csv   — Fisher's test results with corrections")
print("  cpa_comparison_heatmap.png      — p-value heatmap")
print("  conversion_rate_comparison.png  — conversion rate bar chart")
print("  correction_comparison.png       — correction method comparison")
