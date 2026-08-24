# Project proposal — Metagenomics

**Title:** Counting studies versus combining them (placeholder)

**Dataset:** MicrobiomeHD — case–control 16S gut microbiome studies.
The database on disk holds 33 studies. The paper analysed 30 of them
(28 folders, two of which are split into two comparisons each).

**Paper:** Duvallet et al. (2017), *Meta-analysis of gut microbiome studies identifies
disease-specific and shared responses*, Nature Communications.
doi:10.1038/s41467-017-01973-8

**Code:** https://github.com/cduvallet/microbiomeHD (archived, Python 2.7).
A copy is in `microbiomeHD-master(original)/`.

---

## What the paper did

Every analysis was done **one study at a time**, then the per-study answers were
combined afterwards.

**Statistics.** For each genus inside each study, a Kruskal–Wallis test comparing
cases to controls, then FDR correction within that study. A genus was called
*disease-associated* if it reached q < 0.05 in the same direction in at least two
studies of the same disease, and *non-specific* (shared) if it did so in studies of
at least two different diseases.

**Machine learning.** A random forest trained separately on each study, reported as AUC.

**Also in the repo but easy to miss:** she additionally combined the per-study
p-values using **Stouffer's weighted z-score method**, weighted by the square root
of sample size (`src/analysis/meta_analyze_stouffer.py`). So p-value combination
has already been done. This is not a gap.

## The actual gap

Both of her combination rules — counting and Stouffer — work on **significance
only**. Neither one uses effect size, and neither one measures whether the studies
agree with each other.

Specifically, nowhere in the repository is there:

- any inverse-variance weighted pooling of effect sizes
- any standard error or confidence interval on a combined effect
- **any measure of heterogeneity** — no I², nothing that asks whether the studies
  actually point the same way
- any model trained across studies and tested on a held-out cohort

Her `logfold_effect.py` does compute log2 fold changes, but only to annotate
figures. They are never pooled.

So the gap is narrower than "nobody has meta-analysed this dataset", and sharper:
**she combined significance twice, two different ways, but never estimated a
combined effect and never asked whether the studies agree.**

## What I will do

**Part 1 — differential abundance.**

Reproduce her per-study analysis, then re-run it as a proper random-effects
meta-analysis: compute an effect size and its uncertainty for each genus in each
study, pool them weighted by precision, and report the combined effect together
with between-study heterogeneity (I²). Compare against her counting rule and
against her Stouffer result, and against MMUPHin as an established-package check.

The counting rule discards effect size and gives no weight to results that are
consistent but individually non-significant. Pooling uses that information.
Heterogeneity is reported as a result in its own right, not as a nuisance.

Main question: does the shared cross-disease signature (24 health-associated and
20 disease-associated genera in file-S3) survive?

**Part 2 — classification.**

Reproduce the per-study random forests, then compare other model families —
regularised logistic regression, gradient boosting, SVM — and train **across**
studies rather than within them, testing on a held-out cohort. Five diseases have
three or more cohorts and can support this: obesity, CRC, IBD, CDI and HIV.

Also train a classifier to predict **study of origin** using control samples only,
to measure how much of any pooled signal is technical rather than biological. The
metadata records sequencing platform, 16S region and DNA extraction method, so the
result can be attributed to specific variables.

**Caveat to state plainly:** each study contributes one disease, so disease and
study are confounded by construction. The study-of-origin AUC is an upper bound on
the technical contribution, not a clean decomposition.

## Why this is worth doing

Duvallet et al. is widely cited, and the shared-response claim rests on a counting
rule. Meta-analytic tools for microbiome data (MMUPHin, metamicrobiomeR) have
appeared since. Later work applied similar ideas to shotgun data at species level,
but not back to this 16S dataset.

This is a re-analysis, not a new method. A result showing the shared signature does
**not** survive pooling is an acceptable and reportable outcome.

## Deliverables

- Reproduction of the published per-study q-values, checked cell by cell against
  `file-S1.qvalues.txt`, with any discrepancies documented
- Genus lists under counting versus Stouffer versus random-effects pooling, and
  whether the shared response holds under each
- Heterogeneity (I²) reported per genus — the thing no existing analysis provides
- Model comparison and held-out-cohort performance against the published baselines
- A quantification of how much pooled signal is study-of-origin rather than disease
- A reproducible, containerised pipeline in a public repository

## Notes about the data

- The OTU tables already carry full taxonomy in the row names (the `RDP/` files),
  so collapsing to genus is string manipulation, not sequence analysis.
- All studies were reprocessed by the MicrobiomeHD authors through the same
  pipeline with the same reference database. That uniformity is what makes
  cross-study comparison possible at all.
- Case and control labels differ across studies. The mapping is recoverable from
  the paper's own code rather than needing to be invented — see `SPEC.md`.
- Two obesity cohorts (`ob_wu`, `ob_zeevi`) record continuous BMI rather than
  case/control groups. The paper excluded them and so will I.

## Order of questions

1. Pool within each disease — which genera are consistently associated with, for
   example, obesity?
2. Pool across diseases — which genera shift in the same direction in many
   diseases, and how much do the studies disagree?

Note that step 2 is a comparison of *decision rules*, not an attempt to estimate one
common effect across obesity and colorectal cancer. Averaging effects across
unrelated diseases is not meaningful as a point estimate; direction consistency and
I² are the interpretable outputs.
