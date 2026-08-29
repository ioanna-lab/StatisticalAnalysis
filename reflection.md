# Reflection — Statistical Analysis Lab

## What surprised you about the results?

The most surprising result was how homogeneous the four channels were across
every metric. Going in, the expectation was that channels like Social Media and
Email would perform meaningfully differently from Paid Ads and Influencer
Marketing — this is the typical real-world pattern where acquisition costs
and conversion rates vary substantially by channel. Instead, all four channels
clustered within an 18% CPA range (£0.38–£0.45) and a 2.6 percentage point
conversion rate range (48.4–51.0%). The total profit per channel was nearly
identical (£3.23M–£3.30M). In a real business context, this degree of
uniformity would itself be a flag worth investigating — either the channels
are genuinely interchangeable, or the measurement methodology is flattening
real differences that exist at a more granular level.

The second surprise was the Fisher's exact test result: all 6 conversion rate
pairs were "statistically significant" at p ≈ 0 even after FDR correction,
including the Email vs Social Media pair with an absolute difference of just
0.11 percentage points. This was a clear demonstration of how large sample
sizes make statistical significance meaningless as a decision criterion
without also considering practical significance and effect size.

## How did multiple comparisons correction change your conclusions?

For CPA: it made no difference at all. All 6 CPA pairs had p-values between
0.13 and 0.89 — none were significant even before correction. Bonferroni and
FDR both confirmed 0 significant pairs, which was consistent regardless of
correction method.

For conversion rates: it also made no difference, but in the opposite
direction. All 6 Fisher's pairs had p ≈ 0 before correction and remained
p ≈ 0 after. The corrections had nothing to correct because the p-values
were either uniformly large (CPA) or uniformly tiny (Fisher's).

The key lesson is that corrections matter most in the middle zone — when you
have a mix of genuinely significant and borderline results. In this dataset,
the absence of borderline CPA results meant correction was academic. And the
Fisher's results illustrate a different problem entirely: when n is enormous,
correction alone cannot save you from acting on trivially small differences.
You need effect size thresholds alongside p-value thresholds.

## What are the limitations of this analysis?

**Dataset structure:** Campaign-level aggregates spanning 2+ years produce
one observation per campaign regardless of whether that campaign ran for
3 days or 18 months. This is an inefficient use of data and conflates
channel performance with campaign design, audience targeting, and duration.

**High within-channel variance:** CPA box plots show extreme outliers
(£80–£125) within every channel. This inflates the standard deviation
used in t-tests, making it very difficult to detect between-channel
differences even when they exist. The power analysis confirmed this:
even a 20% true CPA difference would only be detected 36% of the time
with 180 campaigns per channel.

**No causal identification:** Historical campaign data cannot establish
whether channel A performs better than channel B, because campaigns were
not randomly assigned across channels. Observed performance differences
(or their absence) could reflect differences in which campaigns were run
on which channel rather than true channel effects.

**Provenance uncertainty:** The dataset's extreme performance homogeneity
across channels raises questions about whether it reflects real marketing
operations or was synthetically generated. Synthetic datasets designed for
educational purposes often smooth out the real-world heterogeneity that
makes statistical analysis meaningful and difficult.

**Missing confounders:** No information on campaign targeting parameters,
creative type, audience characteristics, seasonality, or competitive
environment — all of which affect CPA and conversion rate independently
of channel choice.

## How would you communicate these findings to non-technical stakeholders?

The core message to a CMO would be: "We ran the numbers rigorously and the
data is telling us something important — not that one channel is winning,
but that we can't tell them apart. That's not a failure of analysis; it's
a finding. It means our current measurement approach isn't sensitive enough
to detect the differences we know must exist. Before we reallocate £500K
in budget, we should invest in better measurement: run a controlled
experiment, get daily data instead of campaign-level aggregates, and
separate the effect of the channel from the effect of the campaign design.
Acting on what we have now would mean moving money based on noise."

The key translation for non-technical audiences:
- "Statistically significant" does not mean "important." The conversion rate
  analysis showed that with millions of data points, even a 0.1 percentage
  point difference registers as "significant." That's a property of the
  data volume, not the business.
- "Not significant" does not mean "no difference exists." The CPA analysis
  couldn't detect differences — but that's partly because our data is too
  noisy, not necessarily because channels are truly identical.
- The right next step is not more analysis of this data; it's collecting
  better data through controlled experimentation.
