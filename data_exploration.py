"""
data_exploration.py
===================
Lab: Statistical Analysis — Marketing Channel Performance
Part 1: Dataset discovery, loading, cleaning, metric calculation, visualisation

Dataset
-------
Name   : alsayed7/marketing_dataset
Source : Hugging Face
URL    : https://huggingface.co/datasets/alsayed7/marketing_dataset
Why    : 2,000 campaign-level records across 4 marketing channels (Email,
         Paid Ads, Social Media, Influencer Marketing) with all the columns
         needed for this lab: Impressions, Clicks, Conversions, Total_Spend,
         Revenue_Generated. No Kaggle account required — loads via the
         `datasets` library in one line. Score range and channel variety
         produce meaningful statistical differences for Parts 2-4.

Columns in the raw dataset
--------------------------
Campaign_ID        : unique campaign identifier
Campaign_Name      : one of 6 campaign themes
Marketing_Channel  : Email | Paid Ads | Social Media | Influencer Marketing
Start_Date         : campaign start
End_Date           : campaign end
Impressions        : total ad impressions
Clicks             : total clicks
Conversions        : total conversions (purchases / sign-ups)
Total_Spend        : total cost in currency units
Revenue_Generated  : total revenue in currency units
Location           : city (not used in this analysis)
Age_Group          : demographic bucket (not used)
Gender             : demographic (not used)

Metrics we calculate
--------------------
CTR               = Clicks / Impressions          (higher = better)
Conversion_Rate   = Conversions / Clicks          (higher = better)
CPA               = Total_Spend / Conversions     (lower = better)
ROAS              = Revenue_Generated / Total_Spend  (higher = better)
Profit            = Revenue_Generated - Total_Spend
Profit_Margin     = Profit / Revenue_Generated
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")           # non-interactive backend — works without a display
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

# ── Plotting defaults ────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]   # one per channel


# ══════════════════════════════════════════════════════════════════════════════
# STEP 1  Load the dataset
# ══════════════════════════════════════════════════════════════════════════════
# We try the Hugging Face `datasets` library first.
# If it is not installed (or network is unavailable), we fall back to a
# locally downloaded CSV.  The CSV can be obtained from:
#   https://huggingface.co/datasets/alsayed7/marketing_dataset/resolve/main/data/train-00000-of-00001.parquet
# or downloaded via:
#   from datasets import load_dataset
#   ds = load_dataset("alsayed7/marketing_dataset")
#   ds["train"].to_csv("marketing_dataset_raw.csv", index=False)

print("=" * 65)
print("  Part 1 — Data Exploration")
print("=" * 65)

try:
    from datasets import load_dataset
    print("\nLoading dataset from Hugging Face...")
    ds = load_dataset("alsayed7/marketing_dataset")
    df_raw = ds["train"].to_pandas()
    print("✓ Loaded via Hugging Face datasets library")
except Exception as e:
    print(f"Hugging Face load failed ({e}). Trying local CSV...")
    try:
        df_raw = pd.read_csv("marketing_dataset_raw.csv")
        print("✓ Loaded from local CSV")
    except FileNotFoundError:
        raise FileNotFoundError(
            "Could not load dataset.\n"
            "Install the datasets library:  pip install datasets\n"
            "Or download the CSV manually from:\n"
            "  https://huggingface.co/datasets/alsayed7/marketing_dataset"
        )

print(f"\nRaw dataset shape: {df_raw.shape}")
print(f"Columns: {list(df_raw.columns)}")
print(f"\nFirst 3 rows:\n{df_raw.head(3).to_string()}")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 2  Explore the data structure
# ══════════════════════════════════════════════════════════════════════════════

print("\n── Data types ──────────────────────────────────────────────────")
print(df_raw.dtypes)

print("\n── Missing values ──────────────────────────────────────────────")
print(df_raw.isnull().sum())

print("\n── Marketing channels (grouping variable) ──────────────────────")
# Marketing_Channel is the primary group. The lab requires 3-5+ groups.
# We have exactly 4: Email, Paid Ads, Social Media, Influencer Marketing.
print(df_raw["Marketing_Channel"].value_counts())

print("\n── Numeric column ranges ────────────────────────────────────────")
numeric_cols = ["Impressions", "Clicks", "Conversions",
                "Total_Spend", "Revenue_Generated"]
print(df_raw[numeric_cols].describe().round(2).to_string())


# ══════════════════════════════════════════════════════════════════════════════
# STEP 3  Clean and prepare the data
# ══════════════════════════════════════════════════════════════════════════════
# The raw data has floats for Impressions/Clicks/Conversions (e.g. 3,283.2)
# which reflects aggregated/averaged reporting. We keep them as floats —
# statistical tests work fine on continuous data.

df = df_raw.copy()

# Ensure all numeric columns are actually numeric
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Drop rows where any key column is NaN or non-positive
# (zero conversions → infinite CPA; zero clicks → infinite CPA / undefined CR)
before = len(df)
df = df.dropna(subset=numeric_cols)
df = df[(df["Clicks"] > 0) & (df["Conversions"] > 0) & (df["Total_Spend"] > 0)]
after = len(df)
print(f"\n── Cleaning summary ─────────────────────────────────────────────")
print(f"Rows before cleaning: {before}")
print(f"Rows after  cleaning: {after}  ({before - after} dropped)")

# ── Calculate derived marketing metrics ──────────────────────────────────────
# Each formula is standard industry practice.

# CTR: what fraction of people who saw the ad clicked on it?
df["CTR"] = df["Clicks"] / df["Impressions"]

# Conversion Rate: of people who clicked, what fraction converted?
df["Conversion_Rate"] = df["Conversions"] / df["Clicks"]

# CPA: how much did each conversion cost? (lower = more efficient)
df["CPA"] = df["Total_Spend"] / df["Conversions"]

# ROAS: for every £/$ spent, how much revenue came back? (higher = better)
df["ROAS"] = df["Revenue_Generated"] / df["Total_Spend"]

# Profit and Profit Margin
df["Profit"] = df["Revenue_Generated"] - df["Total_Spend"]
df["Profit_Margin"] = df["Profit"] / df["Revenue_Generated"]

# Replace any infinite values that slipped through with NaN
df.replace([np.inf, -np.inf], np.nan, inplace=True)

# Save cleaned dataset for use by the other scripts
df.to_csv("marketing_data.csv", index=False)
print(f"\n✓ Cleaned dataset saved to marketing_data.csv")
print(f"  Shape: {df.shape}")
print(f"  Channels: {sorted(df['Marketing_Channel'].unique())}")
print(f"\nSample sizes per channel:")
print(df["Marketing_Channel"].value_counts().to_string())


# ══════════════════════════════════════════════════════════════════════════════
# STEP 4  Calculate aggregate metrics per channel
# ══════════════════════════════════════════════════════════════════════════════
# We aggregate at channel level: sum the raw counts, then recalculate
# metrics from the sums. This gives the "true" channel-level metric
# rather than the average of per-campaign metrics (which can be misleading
# when campaign sizes vary widely).

agg = df.groupby("Marketing_Channel").agg(
    Impressions     = ("Impressions",      "sum"),
    Clicks          = ("Clicks",           "sum"),
    Conversions     = ("Conversions",      "sum"),
    Total_Spend     = ("Total_Spend",      "sum"),
    Revenue         = ("Revenue_Generated","sum"),
    N_Campaigns     = ("Campaign_ID",      "count"),
).reset_index()

# Recalculate metrics from aggregated totals
agg["CTR"]             = agg["Clicks"]      / agg["Impressions"]
agg["Conversion_Rate"] = agg["Conversions"] / agg["Clicks"]
agg["CPA"]             = agg["Total_Spend"] / agg["Conversions"]
agg["ROAS"]            = agg["Revenue"]     / agg["Total_Spend"]
agg["Profit"]          = agg["Revenue"]     - agg["Total_Spend"]
agg["Profit_Margin"]   = agg["Profit"]      / agg["Revenue"]

# Replace any infinite values
agg.replace([np.inf, -np.inf], np.nan, inplace=True)

print("\n── Channel aggregate metrics ────────────────────────────────────")
display_cols = ["Marketing_Channel", "N_Campaigns", "CPA", "ROAS",
                "Conversion_Rate", "CTR", "Profit", "Profit_Margin"]
print(agg[display_cols].round(4).to_string(index=False))

# Save aggregate summary
agg.to_csv("channel_summary.csv", index=False)
print("\n✓ Channel summary saved to channel_summary.csv")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 5  Visualise — channel metrics overview (bar charts)
# ══════════════════════════════════════════════════════════════════════════════
# Each subplot answers a different business question:
# CPA       → cost efficiency (lower is better)
# ROAS      → revenue return (higher is better)
# Conv Rate → funnel quality (higher is better)
# Profit    → absolute value creation

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Marketing Channel Performance Overview", fontsize=16, fontweight="bold", y=1.01)

channels = agg["Marketing_Channel"].tolist()
x = np.arange(len(channels))

def bar_labels(ax, values, fmt="{:.2f}"):
    """Add value labels to the end of each horizontal bar."""
    for bar, val in zip(ax.patches, values):
        if pd.notna(val):
            ax.text(
                bar.get_width() + bar.get_width() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                fmt.format(val),
                va="center", ha="left", fontsize=9
            )

# ── CPA (lower = better) ─────────────────────────────────────────────────────
ax = axes[0, 0]
bars = ax.barh(channels, agg["CPA"], color=COLORS)
bar_labels(ax, agg["CPA"])
ax.set_xlabel("CPA (£)")
ax.set_title("Cost Per Acquisition — lower is better", fontweight="bold")
ax.invert_xaxis()   # flip so shorter = better visually
ax.set_xlim(ax.get_xlim()[0], ax.get_xlim()[1] * 1.15)

# ── ROAS (higher = better) ────────────────────────────────────────────────────
ax = axes[0, 1]
bars = ax.barh(channels, agg["ROAS"], color=COLORS)
bar_labels(ax, agg["ROAS"])
ax.axvline(1.0, color="red", linestyle="--", linewidth=1, label="Break-even (ROAS=1)")
ax.set_xlabel("ROAS (Revenue / Spend)")
ax.set_title("Return on Ad Spend — higher is better", fontweight="bold")
ax.legend(fontsize=8)

# ── Conversion Rate (higher = better) ────────────────────────────────────────
ax = axes[1, 0]
conv_pct = agg["Conversion_Rate"] * 100
bars = ax.barh(channels, conv_pct, color=COLORS)
bar_labels(ax, conv_pct, fmt="{:.1f}%")
ax.set_xlabel("Conversion Rate (%)")
ax.set_title("Conversion Rate — higher is better", fontweight="bold")

# ── Profit (higher = better) ──────────────────────────────────────────────────
ax = axes[1, 1]
bars = ax.barh(channels, agg["Profit"], color=COLORS)
bar_labels(ax, agg["Profit"], fmt="{:,.0f}")
ax.axvline(0, color="red", linestyle="--", linewidth=1, label="Break-even")
ax.set_xlabel("Total Profit (£)")
ax.set_title("Total Profit — higher is better", fontweight="bold")
ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("channel_metrics_overview.png", dpi=150, bbox_inches="tight")
plt.close()
print("\n✓ Saved: channel_metrics_overview.png")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 6  Visualise — per-campaign distributions
# ══════════════════════════════════════════════════════════════════════════════
# The bar charts above show aggregate (total) performance.
# These distributions show the *variability* within each channel —
# critical for understanding whether aggregate differences are reliable
# or driven by a few outlier campaigns.

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle("Within-Channel Distribution of Key Metrics",
             fontsize=14, fontweight="bold")

channel_order = sorted(df["Marketing_Channel"].unique())
palette = dict(zip(channel_order, COLORS))

# ── CPA distribution: box plot ────────────────────────────────────────────────
ax = axes[0]
# Remove extreme CPA outliers for display (>99th percentile)
cpa_cap = df["CPA"].quantile(0.99)
df_plot = df[df["CPA"] <= cpa_cap]
sns.boxplot(
    data=df_plot, x="Marketing_Channel", y="CPA",
    palette=palette, order=channel_order, ax=ax, width=0.5
)
ax.set_title("CPA Distribution by Channel\n(campaigns capped at 99th pct for display)",
             fontweight="bold")
ax.set_xlabel("")
ax.set_ylabel("CPA (£)")
ax.tick_params(axis="x", rotation=15)

# ── Conversion Rate distribution: box plot ────────────────────────────────────
ax = axes[1]
cr_pct = df.copy()
cr_pct["Conversion_Rate_Pct"] = cr_pct["Conversion_Rate"] * 100
cr_cap = cr_pct["Conversion_Rate_Pct"].quantile(0.99)
cr_plot = cr_pct[cr_pct["Conversion_Rate_Pct"] <= cr_cap]
sns.boxplot(
    data=cr_plot, x="Marketing_Channel", y="Conversion_Rate_Pct",
    palette=palette, order=channel_order, ax=ax, width=0.5
)
ax.set_title("Conversion Rate Distribution by Channel\n(campaigns capped at 99th pct for display)",
             fontweight="bold")
ax.set_xlabel("")
ax.set_ylabel("Conversion Rate (%)")
ax.tick_params(axis="x", rotation=15)

plt.tight_layout()
plt.savefig("channel_distributions.png", dpi=150, bbox_inches="tight")
plt.close()
print("✓ Saved: channel_distributions.png")


# ══════════════════════════════════════════════════════════════════════════════
# STEP 7  Print key insights
# ══════════════════════════════════════════════════════════════════════════════

print("\n── Key observations ─────────────────────────────────────────────")

best_cpa   = agg.loc[agg["CPA"].idxmin(),  "Marketing_Channel"]
worst_cpa  = agg.loc[agg["CPA"].idxmax(),  "Marketing_Channel"]
best_roas  = agg.loc[agg["ROAS"].idxmax(), "Marketing_Channel"]
best_cr    = agg.loc[agg["Conversion_Rate"].idxmax(), "Marketing_Channel"]
best_profit= agg.loc[agg["Profit"].idxmax(),"Marketing_Channel"]

print(f"  Best CPA    (lowest cost per conversion):  {best_cpa}")
print(f"  Worst CPA   (highest cost per conversion): {worst_cpa}")
print(f"  Best ROAS   (most revenue per £ spent):    {best_roas}")
print(f"  Best Conv Rate:                            {best_cr}")
print(f"  Most profitable channel (total):           {best_profit}")

# Print the spread of CPA across channels — large spread = meaningful comparison
cpa_min = agg["CPA"].min()
cpa_max = agg["CPA"].max()
print(f"\n  CPA range: £{cpa_min:.2f} to £{cpa_max:.2f} "
      f"(spread: {(cpa_max/cpa_min - 1)*100:.0f}% difference)")

print(f"\n── Variability check (std dev of per-campaign CPA by channel) ───")
for ch in channel_order:
    subset = df[df["Marketing_Channel"] == ch]["CPA"].dropna()
    print(f"  {ch:<25} mean={subset.mean():.2f}  std={subset.std():.2f}  n={len(subset)}")

print("\n✓ Part 1 complete. Files saved:")
print("  marketing_data.csv           — cleaned dataset for statistical_analysis.py")
print("  channel_summary.csv          — aggregate metrics per channel")
print("  channel_metrics_overview.png — bar chart overview")
print("  channel_distributions.png    — within-channel distribution plots")
