# Executive Memo — Marketing Channel Performance Analysis

**To:** Chief Marketing Officer
**From:** Marketing Analytics
**Date:** August 2026
**Dataset:** alsayed7/marketing_dataset (Hugging Face) — 2,000 campaign records,
2022–2024, campaign-level aggregates across 4 channels and 6 campaign themes
**Total campaigns analysed:** 2,000 (Email: 504, Influencer Marketing: 525,
Paid Ads: 488, Social Media: 483)

---

## Executive Summary

We analysed 2,000 campaigns across four marketing channels — Email, Paid Ads,
Social Media, and Influencer Marketing — using Welch's t-tests for CPA
differences, Fisher's exact test for conversion rate differences, and both
Bonferroni and Benjamini-Hochberg FDR corrections for multiple comparisons.
Monte Carlo power analysis (1,000 simulations per configuration) assessed data
adequacy. The main finding is counterintuitive: **the four channels perform
almost identically on every measurable metric.** No CPA difference is
statistically significant at any correction level. Conversion rate differences
are statistically detectable only because of very large sample sizes, but the
absolute gaps (0.3–5.4 percentage points) are not meaningfully large enough to
justify budget reallocation. This result itself is the recommendation: **do not
shift budget based on this dataset.** The data does not support differential
treatment of channels at the current level of measurement granularity.

---

## Key Findings

### 1. Channel performance — nearly indistinguishable

| Channel | CPA (£) | ROAS | Conv Rate | Total Profit (£) | N campaigns |
|---|---|---|---|---|---|
| Email | 0.38 | 2.61 | 50.9% | 3,267,671 | 504 |
| Social Media | 0.40 | 2.61 | 51.0% | 3,262,244 | 483 |
| Influencer Marketing | 0.40 | 2.56 | 50.7% | 3,232,079 | 525 |
| Paid Ads | 0.45 | 2.62 | 48.4% | 3,302,546 | 488 |

The spread across all channels is extremely narrow: CPA ranges from £0.38 to
£0.45 (an 18% spread), ROAS from 2.56 to 2.62, and conversion rate from 48.4%
to 51.0%. All channels are profitable (ROAS well above 1.0). Total profit is
essentially identical across all four (£3.23M–£3.30M). There is no clearly
dominant channel on any metric.

### 2. CPA comparisons — no statistically significant differences

**CPA pairwise t-tests (Welch's, uncorrected and corrected):**

| Pair | Mean CPA A (£) | Mean CPA B (£) | Diff | p-value | Cohen's d | Significant? |
|---|---|---|---|---|---|---|
| Email vs Influencer Marketing | 2.92 | 2.84 | −£0.07 | 0.886 | −0.009 | No |
| Email vs Paid Ads | 2.92 | 3.64 | +£0.72 | 0.211 | 0.080 | No |
| Email vs Social Media | 2.92 | 3.23 | +£0.31 | 0.591 | 0.034 | No |
| Influencer Marketing vs Paid Ads | 2.84 | 3.64 | +£0.79 | 0.135 | 0.095 | No |
| Influencer Marketing vs Social Media | 2.84 | 3.23 | +£0.38 | 0.471 | 0.046 | No |
| Paid Ads vs Social Media | 3.64 | 3.23 | −£0.41 | 0.493 | −0.044 | No |

**Result: 0 of 6 CPA pairs significant — at any correction level.**

All Cohen's d values are negligible (< 0.2). The p-values are all large
(0.13–0.89), indicating that observed CPA differences are entirely consistent
with random variation. Bonferroni and FDR corrections make no practical
difference since nothing is significant to begin with.

*Note on the per-campaign CPA means (£2.84–3.64) vs aggregate CPA (£0.38–0.45):
the per-campaign distribution is heavily right-skewed with extreme outliers
(visible in the box plots reaching £80–£125), which is why the t-test means
differ from the aggregate. The t-test compares per-campaign distributions
which have high variance. The aggregate metric is more representative of
true channel efficiency.*

### 3. Conversion rate comparisons — statistically significant but not practically meaningful

**Fisher's exact test results (all 6 pairs, after FDR correction):**

| Pair | Rate A | Rate B | Absolute diff | Odds Ratio | Sig after FDR? |
|---|---|---|---|---|---|
| Email vs Influencer Marketing | 50.9% | 50.7% | −0.15pp | 1.006 | Yes |
| Email vs Paid Ads | 50.9% | 48.4% | −2.52pp | 1.106 | Yes |
| Email vs Social Media | 50.9% | 51.0% | +0.11pp | 0.996 | Yes |
| Influencer Marketing vs Paid Ads | 50.7% | 48.4% | −2.36pp | 1.099 | Yes |
| Influencer Marketing vs Social Media | 50.7% | 51.0% | +0.26pp | 0.990 | Yes |
| Paid Ads vs Social Media | 48.4% | 51.0% | +2.63pp | 0.900 | Yes |

**Result: 6 of 6 pairs significant after FDR correction.**

This is a textbook example of the distinction between statistical significance
and practical significance. Fisher's exact test operates on raw conversion
counts in the millions — at that scale, even a 0.1 percentage point difference
produces p ≈ 0. But odds ratios in the range 0.90–1.11 are barely different
from 1.0 (no effect). The largest gap is Paid Ads vs Social Media at 2.63pp —
meaningful only if conversion volume is enormous and even marginal rate
improvements drive substantial revenue.

**Practical conclusion: none of these conversion rate differences justify
budget reallocation on their own.**

### 4. Power analysis — severely underpowered for CPA comparisons

| True CPA difference | Power at 90 campaigns/channel | Power at 180 campaigns/channel |
|---|---|---|
| 5% | 6.2% | 6.3% |
| 10% | 10.0% | 10.0% |
| 15% | 13.9% | 20.9% |
| 20% | 19.1% | 35.8% |

Even at 180 campaigns per channel, the analysis cannot reliably detect CPA
differences below 20%. The reason is high within-channel variance: CPA
distributions have extreme outliers (campaigns reaching £80–£125 CPA) that
inflate variance and swamp between-channel signal. To achieve 80% power for
a 20% CPA difference, we would need dramatically more campaigns or a
fundamental reduction in within-channel CPA noise (e.g. by controlling for
campaign type and audience before comparing channels).

---

## Recommendations

### Budget allocation

**Recommendation: maintain current allocation. Do not shift budget based on
this analysis.**

| Channel | Current share | Recommended share | Rationale |
|---|---|---|---|
| Email | 25% | 25% | Lowest aggregate CPA (£0.38), but difference not statistically confirmed |
| Social Media | 25% | 25% | Highest conversion rate (51.0%), but by only 0.1pp vs nearest competitor |
| Influencer Marketing | 25% | 25% | Comparable on all metrics |
| Paid Ads | 25% | 25% | Slightly higher aggregate CPA; not statistically distinguishable |

For a £500K monthly budget: reallocating based on non-significant differences
means moving money based on noise. The expected cost of acting on a false
positive exceeds the expected benefit of the marginal performance differences
observed.

### Strategic actions

1. **Redesign measurement.** Campaign-level aggregates spanning 2+ years
   conflate channel effects with campaign design, audience, and duration
   effects. Controlled per-channel experiments with matched parameters are
   the correct approach.

2. **Segment by campaign theme × channel.** The dataset contains 6 campaign
   themes (Seasonal Steals, Cart to Couch, Flash Sale Frenzy, etc.) nested
   within each channel. A two-way analysis could surface real differences
   hidden in the pooled data.

3. **Investigate CPA outliers.** Box plots show extreme per-campaign CPA
   outliers (£80–£125) across all channels. Understanding what drives these
   (campaign type, audience, creative quality) would yield more actionable
   insight than comparing channel averages.

4. **Collect daily granularity data.** One observation per campaign regardless
   of duration is an inefficient use of the data. Daily data would multiply
   the effective sample size and substantially improve power for CPA detection.

5. **Validate dataset provenance.** The extreme homogeneity across channels
   (CPA within 18%, conversion rate within 2.6pp, ROAS within 2.4%) is
   atypical of real marketing data. Confirm whether this reflects actual
   operations or a synthetically generated/heavily preprocessed dataset.

---

## Statistical Caveats

**Dataset limitations:**
- Public dataset of uncertain provenance. Channel performance homogeneity
  suggests possible synthetic generation.
- Campaign-level aggregates only — one observation per campaign regardless
  of duration.
- No information on campaign targeting, creative type, audience overlap,
  or seasonality.
- CPA >99th percentile outliers excluded from t-tests (~1% of campaigns).

**Multiple comparisons:**
- 12 total tests (6 CPA + 6 conversion rate). Expected false positives at
  α=0.05 without correction: 0.6.
- Both Bonferroni and FDR corrections applied. For CPA: both methods
  confirm 0 significant pairs. For conversion rates: both methods confirm
  all 6 pairs significant (driven by sample size, not effect size).

**Statistical vs practical significance:**
- Fisher's exact is extremely sensitive at n in the millions. Odds ratios
  of 0.90–1.11 confirm negligible practical effect despite p ≈ 0.
- All Cohen's d for CPA are negligible (< 0.1). No meaningful effect size
  exists in this data.

**Power analysis limitations:**
- Monte Carlo simulation assumes CPA follows an approximately normal
  distribution with clipping. Real CPA distributions are right-skewed,
  so power estimates may be slightly optimistic.
- Power estimates used observed means and standard deviations as ground
  truth — themselves estimates from finite samples.
- The analysis remains underpowered for all effect sizes tested, meaning
  we cannot rule out that real differences exist but are undetectable
  with this dataset structure.

---

## Next Steps

1. ☐ Validate dataset provenance with data engineering team
2. ☐ Design controlled holdout experiment with matched campaign parameters
3. ☐ Request daily-granularity channel data from analytics platform
4. ☐ Run segmented analysis by campaign theme × channel (6 × 4 = 24 cells)
5. ☐ Investigate outlier campaigns (CPA > £80) to understand root causes
6. ☐ Re-run full analysis with internal proprietary data before any budget decision

---

*Analysis produced by: `data_exploration.py`, `statistical_analysis.py`,
`power_analysis.py`. All code and outputs available in this repository.*
