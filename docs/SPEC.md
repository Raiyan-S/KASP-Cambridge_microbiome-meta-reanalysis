# SPEC.md — Analysis specification

This file is the single source of truth for how the analysis is done. Every choice
that could change a result is written down here.

**Rule:** if a decision is not in this file, it has not been made. Do not silently
pick one while writing code — add it here first.

Status markers used below:

- `[SET]` — decided, do not change without editing this file
- `[ASK]` — waiting on trainer; a proposed default is given so the question is
  "is this OK?" rather than "what should I do?"

---

## 1. Glossary

Plain-language definitions of terms used in this file.

| Term | Meaning |
|---|---|
| **OTU** | Operational Taxonomic Unit. A cluster of near-identical 16S sequences, roughly standing in for a species. Each study made its own OTUs, so OTU IDs are **not** comparable between studies. |
| **Genus** | A level of biological naming above species (e.g. *Bacteroides*). Genus names **are** shared across studies, which is why everything gets collapsed to this level. |
| **Taxonomy string** | The full naming path stored in each OTU row name, e.g. `k__Bacteria;p__Firmicutes;...;g__Coprococcus;s__;d__denovo15142`. |
| **Relative abundance** | A sample's counts divided by its total reads, so each sample sums to 1. Needed because studies sequenced to very different depths. |
| **Kruskal–Wallis** | A statistical test that asks "are these two groups different?" using ranks instead of raw values. Does not assume a bell curve. |
| **p-value** | Probability of seeing a difference this big if there were really no difference. Small = surprising. |
| **FDR / q-value** | Correction applied because we test hundreds of genera at once. Without it, some genera look significant purely by chance. A q-value is a p-value after this correction. |
| **Effect size** | *How big* the difference is, not just whether it is statistically significant. A p-value alone cannot be pooled meaningfully; an effect size can. |
| **Hedges' g** | One standard effect size: the difference in group means, divided by the spread, with a small-sample correction. |
| **Standard error** | How uncertain an effect size estimate is. Bigger studies give smaller standard errors. |
| **Random-effects meta-analysis** | Combining per-study effect sizes into one overall estimate, weighting confident studies more, while allowing the true effect to genuinely differ between studies. |
| **I²** | Percentage of the variation between studies that is real disagreement rather than random noise. 0% = studies agree; 75%+ = they substantially disagree. |
| **Stouffer's method** | A way of combining p-values (not effect sizes) into one overall p-value. The paper already did this. |
| **CLR** | Centered log-ratio. A transform that makes proportion data behave more like ordinary numbers, so means and standard deviations are meaningful. |
| **Batch effect** | A difference between studies caused by lab technique (sequencing machine, 16S region, DNA kit) rather than biology. |
| **AUC** | Area Under the ROC Curve. A score from 0.5 (coin flip) to 1.0 (perfect) for how well a classifier separates cases from controls. |
| **LOSO** | Leave-One-Study-Out. Train on all cohorts except one, test on the one held out. The honest test of whether a result generalises. |

---

## 2. What lives where

```
data/raw/<folder>_results/                         ← 28 folders, the paper's set
    <id>.metadata.txt                              ← sample metadata
    RDP/<id>.otu_table.100.denovo.rdp_assigned     ← OTU counts WITH taxonomy  ← USE THIS
    <id>.otu_table.100.denovo                      ← no taxonomy, ignore
data/not_used_raw(for_reanalysis)/                 ← 5 folders outside the paper's set
data/file-S3.nonspecific_genera.txt

dataset_info.yaml        ← 34 entries, the full database

microbiomeHD-master(original)/
    data/user_input/results_folders.yaml   ← 30 entries, the paper's analysis set ← USE THIS
    src/util/FileIO.py                     ← case/control label lists
    src/util/util.py                       ← genus collapse + stats functions
    src/data/clean_otu_and_metadata.py     ← QC thresholds
    src/analysis/get_qvalues.py            ← the per-study test
    src/analysis/meta_analyze.py           ← her counting rule
    src/analysis/meta_analyze_stouffer.py  ← her p-value combination
    src/analysis/classifiers.py            ← her per-study random forests
    final/supp-files/file-S1.qvalues.txt   ← ANSWER KEY: 298 genera x 30 datasets
    final/supp-files/file-S3.nonspecific_genera.txt  ← ANSWER KEY: shared genera
    final/supp-files/file-S5.effects.txt   ← her log2 fold changes
```

**Do not run her code.** It is Python 2.7 with decade-old pinned dependencies. Read
it as a written specification and reimplement in modern Python.

Note on orientation: the raw file has **OTUs as rows, samples as columns**. Her code
transposes immediately so samples are rows. Pick one convention and stay with it.

**macOS junk files.** Three folders contain 188-byte AppleDouble stubs named
`._<filename>` (`cdi_youngster`, `hiv_lozupone`, `hiv_noguerajulian`). They are
artefacts of how the archives were made, not data. A naive glob will match them and
either crash or silently load garbage. Filter them out:

```python
files = [p for p in folder.glob('*.metadata.txt') if not p.name.startswith('._')]
```

Or delete them once: `find data/raw -name '._*' -delete`

---

## 3. The study set `[SET]`

Use the 30 entries in `results_folders.yaml`, not the 34 in `dataset_info.yaml`.

Two folders are used twice, as two different comparisons:

| Dataset ID | Folder | Comparison |
|---|---|---|
| `cdi_schubert` | `cdi_schubert_results` | CDI vs H |
| `noncdi_schubert` | `cdi_schubert_results` | nonCDI vs H |
| `nash_zhu` | `nash_ob_baker_results` | NASH vs H |
| `ob_zhu` | `nash_ob_baker_results` | OB vs H |

Present on disk but **not** in the paper's set, therefore excluded:
`crc_zackular`, `crc_wu`, `ob_escobar`, `ob_jumpertz`, `ob_wu`, `ob_zeevi`.

`ob_wu` and `ob_zeevi` record continuous BMI with no case/control split and cannot
be used regardless.

All 28 folders the paper needs are present on disk. Verified.

**Do not add studies for the reproduction.** Adding studies changes two things at
once and makes any difference uninterpretable. If extra studies are wanted later,
they go in as a clearly separate, separately reported arm.

---

## 4. Case and control labels `[SET]`

Taken verbatim from `src/util/FileIO.py`, function `get_classes()`:

```python
controls = ['H', 'nonIBD']
cases    = ['ASD','CD','CDI','nonCDI','CIRR','CRC','EDD','HIV','MHE',
            'NASH','OB','PAR','PSA','RA','T1D','T2D','UC']
```

**Anything in neither list is silently dropped.** This resolves every multi-tier
study:

| Label | Fate | Appears in |
|---|---|---|
| `adenoma` | dropped | crc_baxter |
| `OW` (overweight) | dropped | ob_goodrich, ob_escobar |
| `T1D_new-onset` | dropped | t1d_alkanani |
| `NT` | dropped unless renamed upstream — **verify** | asd_son |
| `IBDundef` | dropped | ibd_papa |
| `CAMP`, `SALM`, `SHIG`, `STEC` | dropped — **verify**, edd_singh may rename to `EDD` | edd_singh |

Two datasets get relabelled before this step, per
`src/data/clean_otu_and_metadata.py`:

- `cdi_schubert`: `nonCDI` → `ignore-nonCDI` (so only CDI counts as case)
- `noncdi_schubert`: `CDI` → `ignore-CDI` (so only nonCDI counts as case)
- `ob_zhu`: `nonNASH-OB` → `OB`, and `NASH` → `OB-NASH` (so NASH is not a case here)

**Action:** transcribe all of this into `labels.csv` with columns
`dataset, original_label, role` where role is `case` / `control` / `drop`. One row
per label per dataset. This file is checked into the repo and is the thing a
reviewer reads first.

`results_folders.yaml` also carries a `condition` field on some datasets — a sample
filter that must be applied before anything else:

| Dataset | Keep only |
|---|---|
| `ibd_gevers` | `sample_location == 'stool'` (biopsies excluded) |
| `ibd_morgan` | `SampleType == 'stool'` |
| `ibd_willing` | `SampleType == 'stool'` |
| `nash_wong` | `Status_s == 'Baseline'` |
| `ob_zupancic` | `visit_number == 1` |
| `hiv_lozupone` | `time_point == '1'` |
| `hiv_noguerajulian` | `cohort in ['BCN0','STK']` |
| `cdi_youngster` | `n_sample == 0` |
| `ob_goodrich` | `n_sample == 0` |
| `edd_singh` | `Time Point == 1` |

`ibd_papa` sets `healthy: nonIBD`, overriding the default control label.

---

## 5. Her pipeline, in exact order `[SET]`

This is the reproduction target. Order matters — filtering happens at **OTU** level,
before the genus collapse.

1. Load the RDP OTU table and the metadata file. Transpose so samples are rows.
2. Apply the `condition` sample filter from section 4.
3. Keep only samples that appear in **both** the OTU table and the metadata.
4. Drop samples with **≤ 100 total reads**.
5. Drop OTUs with **< 10 reads** summed across all samples.
6. Drop OTUs present in **≤ 1% of samples**.
7. Drop samples with ≤ 100 reads again (step 5–6 may have emptied some).
8. Convert to **relative abundance** — divide each sample by its own total. Still at
   OTU level.
9. **Collapse to genus:** split the taxonomy string on `;`, keep the first 6 fields
   (`k__` through `g__`), sum matching rows.
10. Assign case/control per section 4; drop everything else.
11. **Kruskal–Wallis** per genus, cases vs controls (`scipy.stats.kruskal`).
12. **Benjamini–Hochberg FDR** within that study
    (`statsmodels.stats.multitest.multipletests(method='fdr_bh')`).
13. Sign the q-value by `mean(cases) − mean(controls)`. Negative means higher in
    healthy. This is why `file-S1` contains negative numbers.

Two details that are easy to get wrong:

- **Her collapse discards unannotated taxa.** Any taxonomy string ending in `__`
  (empty genus) is thrown away entirely, not lumped. See the loop in
  `collapse_taxonomic_contents_df`.
- Relative abundance is computed **before** dropping unannotated OTUs, so the
  genus-level values do **not** sum to 1. That is her behaviour; match it.

---

## 6. Decisions

### `[SET]` Reproduction target
`file-S1.qvalues.txt` — 298 genera × 30 datasets. Compare cell by cell, not just
final lists. Report: fraction of cells matching in sign, correlation of q-values,
and set overlap with `file-S3` (24 health / 20 disease / 7 mixed).

### `[SET]` Reproduction bar
Close is enough. Trainer confirmed. Document discrepancies, time-box it, move on.
Do not chase an exact match.

### `[SET]` Negative result
If the shared signature does not survive pooling, that is a finding, not a failure.
Trainer confirmed.

### `[SET]` Language split — Python throughout
Everything in Python. `statsmodels.stats.meta_analysis` covers the whole core
analysis:

- `effectsize_smd()` → Hedges' g and its variance, from mean/SD/n per group
- `combine_effects()` → pooled random-effects estimate, tau², **I²**, Cochran's Q

Verified working. This removes the R dependency from the critical path and avoids
learning a second language mid-project.

**R is deferred to an optional end-stage check**, for two things only:

- **MMUPHin** — R-only, and promised in the proposal as the established-package
  comparison. If time runs out, say so explicitly in the write-up rather than
  leaving it unmentioned.
- **REML + Knapp–Hartung** via `metafor`, if the estimator choice below needs it.

### `[SET]` Per-study then pool — never pool samples
Do **not** run one Kruskal–Wallis across all samples from all studies at once.
Studies used different 16S regions (V1-V2, V3-V5, V4), sequencers (454, MiSeq) and
DNA extraction kits. Those differences move genus abundances more than most
diseases do, so a pooled-sample test mostly detects which lab ran the sample.
Aggregating groups can also reverse the direction of an effect.

Meta-analysis keeps the per-study step and combines the **summaries**.

*Optional:* run the naive pooled-sample version deliberately as a strawman figure.
It demonstrates the problem better than prose.

### `[ASK]` Effect size for pooling
**Proposed:** Hedges' g on CLR-transformed genus abundances.

**The problem.** Meta-analysis combines *effect sizes*, but the paper only ever
produced *p-values*. A p-value says "is there a difference"; it does not say how big
the difference is. Kruskal–Wallis gives no effect size at all, so one has to be
chosen. This is the single biggest gap in the original proposal.

**What Hedges' g is.** Take the average abundance of a genus in cases, subtract the
average in controls, then divide by how spread out the values are. Dividing by the
spread is what makes studies comparable — it converts "0.03 higher in relative
abundance" into "0.8 standard deviations higher", which means the same thing in every
study regardless of scale. The "Hedges" part is a small correction for small samples.

**How to compute it.** Do not derive the formula. Record six numbers per genus per
study — mean, SD and n, for cases and for controls — and hand them to
`metafor::escalc(measure="SMD", ...)`, which returns the effect size and its standard
error.

**What CLR is and why.** Relative abundances are proportions, so they all sum to 1.
That means if one genus goes up, the others must mathematically go down even if
nothing happened to them. CLR (centered log-ratio) divides each sample by its own
geometric mean and takes logs, which removes that constraint and makes means and
standard deviations behave sensibly.

**Important — keep this separate from the reproduction.** CLR divides each sample by
a *different* number, so it changes the ordering of samples, which changes ranks,
which changes Kruskal–Wallis p-values. (An earlier note in this file said transforms
do not affect KW; that is only true for a transform applied identically to every
sample, like plain `log`. It is not true for CLR or for relative abundance.)

So: reproduce her q-values on relative abundance exactly as she did, and compute
effect sizes on CLR as a separate, clearly-reported step. Do not let CLR leak back
into the reproduction.

**Alternatives if the trainer prefers:** log2 fold change (simpler and common in
microbiome work, but unstable for rare genera), or rank-biserial correlation (stays
closer to her Kruskal–Wallis test, but is a less standard meta-analysis input).

### `[ASK]` Zero handling for CLR
**Proposed:** multiplicative replacement (`zCompositions::cmultRepl`).

**The problem.** CLR takes a logarithm, and `log(0)` is undefined. Microbiome tables
are mostly zeros — a genus simply is not detected in most samples — so this is not an
edge case, it is most of the data.

**The two options.** Add a small constant to every zero (a "pseudocount", e.g. `+0.5`)
— crude but easy to explain. Or use multiplicative replacement, which estimates a
plausible small value for each zero based on that sample's sequencing depth, and is
the standard choice in compositional analysis.

**Why it matters.** Whatever number replaces zero drives the effect size for rare
genera, because those are mostly zeros. Common genera are barely affected. So this
choice mainly decides how much you trust results about rare bacteria.

### `[ASK]` Normalisation
**Proposed:** match the paper — relative abundance, no rarefaction.

**The problem.** Sequencing depth is arbitrary: one sample might get 2,000 reads and
another 50,000, for purely technical reasons. Comparing raw counts would mostly
compare how much each sample got sequenced.

**The options.** *Relative abundance* divides each sample by its own total so every
sample sums to 1 — this is what she did (verified: there is no rarefaction anywhere in
her code). *Rarefaction* instead randomly discards reads until every sample has the
same depth. Both are widely used and both are criticised — rarefaction for throwing
away real data, relative abundance for being compositional (see the CLR note above).

**Why match her.** Any deviation here means the reproduction will not match, and you
would not be able to tell whether a later difference came from your new method or from
this. Change it only as a deliberate, separately-reported sensitivity check.

### `[ASK]` Unannotated genera
**Proposed:** for the reproduction, **drop** them, matching her code exactly.

**The problem.** RDP could not assign every OTU to a genus. In `crc_zeller`, 10,005
OTUs came back with an empty `g__` field. Something has to be done with them.

**What her code does.** `collapse_taxonomic_contents_df()` throws away any taxonomy
string ending in `__`. They are discarded entirely, not kept as an "unclassified"
group.

**The alternative.** Lump them at the next level up, so `f__Lachnospiraceae;g__`
becomes one row and `f__Ruminococcaceae;g__` becomes another. This keeps the data but
creates rows that are mixtures of unknown bacteria, which are hard to interpret and
hard to compare across studies.

**Note:** this reverses an earlier working assumption in this project. Her code drops;
lumping is a deviation and must be labelled as one.

### `[SET]` Dropped labels stay dropped — everywhere
The same `labels.csv` governs the reproduction, the meta-analysis and the machine
learning. Do not widen the case definition for the new analysis.

Reason: if the new method *and* the sample set both change, a different answer
cannot be attributed to either one. The label rule is held fixed so that the
comparison is controlled.

**Read labels from the `DiseaseState` column of each raw metadata file. Do NOT use
the `sample_size` field in the yaml** — that field documents the groupings reported
in the original papers, and the MicrobiomeHD curators already harmonised the actual
data. The two disagree in several places:

| Dataset | yaml `sample_size` says | `DiseaseState` actually contains |
|---|---|---|
| `asd_son` | `NT: 44` | `H: 44` — already renamed |
| `edd_singh` | `CAMP`,`SALM`,`SHIG`,`STEC` | `EDD: 222` — already merged |
| `t1d_alkanani` | `T1D: 21`, `T1D_new-onset: 35` | `T1D: 57` — already merged |
| `art_scher` | `NORA: 44`, `CRA: 26` | `RA: 70` — already merged |
| `ibd_willing` | `CCD`,`ICD`,`ICCD` | `CD: 53` — already merged |
| `crc_baxter` | `adenoma: 198` | `nonCRC: 198` — different name |
| `crc_zeller` | `H: 75`, `CRC: 41` | `H: 88`, `CRC: 53` — different counts |

Cost of the rule, read from the actual metadata — about 646 samples:

| Label dropped | n | Where |
|---|---|---|
| `OW` (overweight) | 359 | `ob_goodrich` 335, `ob_turnbaugh` 24 |
| `nonCRC` (adenoma) | 198 | `crc_baxter` |
| `postFMT_CDI` | 55 | `cdi_youngster` — likely already removed by its `condition` filter |
| `nonNASH-OB` | 25 | `nash_ob_baker` — see note below |
| `' '` (blank) | 8 | `ibd_huttenhower` |
| `IBDundef` | 1 | `ibd_alm` |

`nonNASH-OB` is not really dropped. `fix_ob_zhu()` renames it to `OB` and renames
`NASH` to `OB-NASH` for the `ob_zhu` dataset. So it is a case for `ob_zhu` and
dropped for `nash_zhu`. That is the folder split working as designed.

### `[ASK]` Sensitivity arm on `OW`
**Proposed:** one pre-registered sensitivity analysis, run *after* the main result
is finished and reported separately.

**The problem.** `OW` means overweight — people who are heavier than healthy but not
obese. The paper's label lists count them as neither case nor control, so all 359 are
discarded. That is a defensible call, but it is a judgement, not a fact.

**Why it is worth revisiting.** 359 samples is the largest single group thrown away,
and it sits in obesity, the disease with the most cohorts. Obesity therefore carries
the most weight in any pooled estimate, so this choice moves the headline result more
than any other dropped label.

**Why the others are not worth revisiting.** `nonCRC` is precancerous tissue, which
genuinely is not cancer. The blank label is missing data. `IBDundef` is one sample.

**Hard rule if you run it.** Never mix definitions across studies within one
comparison. If `OW` counts as a case in one obesity cohort it must count in all of
them — `ob_goodrich` **and** `ob_turnbaugh`. Otherwise "obesity" means different
things in different studies, which is exactly the inconsistency the harmonisation step
exists to prevent.

### `[ASK]` Random-effects estimator
**Proposed:** Paule–Mandel (`combine_effects(..., method_re='iterated')` in
statsmodels).

**The problem.** Random-effects pooling assumes each study has its own true effect,
scattered around a common average. To weight the studies you need to estimate how much
they scatter (called tau²). Different formulas estimate it differently, and with few
studies they disagree noticeably.

**The options.** *DerSimonian–Laird* is the old default — fast, but tends to
underestimate the scatter, which makes confidence intervals too narrow and results look
more certain than they are. *Paule–Mandel* and *REML* both handle small numbers of
studies better; they are iterative rather than one-shot. Simulation studies routinely
recommend either over DerSimonian–Laird.

**What statsmodels offers.** `method_re='iterated'` (Paule–Mandel) and
`method_re='chi2'` (DerSimonian–Laird). REML is not available — that needs R's
`metafor`. Paule–Mandel is a fully defensible choice and does not require R.

**Why it matters here.** You have only 3–10 studies per disease. That is exactly the
regime where the old default overstates confidence, so the conservative choice is the
right one — especially since the whole point of the project is to be more careful than
vote counting was.

**Report both.** Run Paule–Mandel as the headline and DerSimonian–Laird alongside. If
they agree the result is robust; if they differ, that is itself worth a sentence.

### `[ASK]` Genus inclusion threshold for pooling
**Proposed:** pool a genus only if it appears in ≥ 3 studies of that disease.

**The problem.** Not every genus is detected in every study. Some appear in only one
or two. You cannot meaningfully pool a genus seen in a single study, and you certainly
cannot measure whether studies "agree" when there is only one of them.

**Why a threshold is needed.** I² is a measure of disagreement between studies. With
two studies it is wildly unstable; with one it is undefined. Without a minimum, the
results table fills up with heterogeneity numbers computed from almost nothing, and
those are the rows most likely to look dramatic.

**The trade-off.** A higher threshold means fewer genera tested but more trustworthy
numbers. Three is a common minimum in meta-analysis practice. Whatever is chosen, the
count of genera excluded by it must be reported.

### `[ASK]` Compute
Laptop is sufficient — see section 9. Ask anyway; if a cluster is offered, the only
thing worth putting on it is the random forest hyperparameter search.

---

## 7. Phases

### Phase 0 — Repo setup
- `git init`, push to a public repository
- Directory layout: `data/raw/`, `data/interim/`, `data/processed/`,
  `results/`, `src/`, `spec/`
- Fix a random seed and record it here: `SEED = _____`
- Delete the `.tar.gz` files once extracted folders are verified — currently
  everything is stored twice

### Phase 1 — Ingest and collapse
For each of the 28 folders:

1. Read `RDP/*.rdp_assigned` and `*.metadata.txt`
2. Apply steps 1–9 of section 5
3. Write `data/interim/<dataset>.genus.parquet` and `<dataset>.meta.parquet`
4. **Skip if the parquet already exists** — makes reruns free and lets you resume
   after a crash

Process **one study at a time**. Never hold two raw tables in memory.

Output: ~250–330 genera per study, roughly 2 MB each.

**Check:** total sample count after filtering, per study, written to
`results/phase1_sample_counts.csv`. Compare against `sample_size` in
`results_folders.yaml`. Numbers will be slightly lower because of the QC filters;
large gaps mean a bug.

### Phase 2 — Labels
1. Write `labels.csv` by transcribing section 4
2. Apply it; write `data/processed/genus_all.parquet` (all studies stacked) and
   `data/processed/metadata_all.parquet` with columns
   `sample_id, dataset, disease, label, sequencer, region, dna_extraction`

**Check:** every dataset has at least one case and at least one control. Her code
raises an error otherwise — so should yours.

### Phase 3 — Reproduce
1. Per-study Kruskal–Wallis + BH FDR + signed q (section 5, steps 10–13)
2. Write `results/qvalues.tsv` in the same shape as `file-S1`
3. Apply her counting rule from `meta_analyze.py`:
   - `|q| ≤ 0.05` → significant, sign gives direction
   - disease-associated: significant in ≥ 2 studies of the same disease, same direction
   - shared/core: significant in ≥ 2 different **diseases**, same direction
   - for the cross-disease step, first drop `ibd_papa`, `ibd_gevers`, `hiv_lozupone`
     (no healthy controls)
4. Also reproduce her Stouffer result from `meta_analyze_stouffer.py` — weighted by
   √(sample size). This is the baseline your new method must beat, and it is easy to
   forget it exists.
5. Compare to `file-S1` and `file-S3`; write `results/reproduction_report.md`

**Gate:** do not start Phase 4 until this report exists and the discrepancies are
understood. A wrong reproduction makes every later result wrong and invisible.

### Phase 4 — Meta-analysis (the new work)
1. Extend the per-study loop to also record mean, SD and n per group per genus
2. `escalc()` → effect size + standard error
3. `rma()` per genus **within** each disease → pooled effect, CI, I²
4. `rma()` per genus **across** all diseases → same outputs, but interpret as
   direction consistency plus heterogeneity, **not** as one common effect
5. Run MMUPHin independently as the established-package comparison
6. Build the comparison table: which genera are called shared by counting, by
   Stouffer, by random-effects pooling, and by MMUPHin

**Headline output:** I² per genus. No existing analysis of this dataset reports it.

### Phase 5 — Classification
Input table: samples as rows, genera as columns, plus `label` and `dataset`.
Values are relative abundance or CLR.

1. Reproduce per-study random forest AUCs; compare to `table5.classifier_results.md`
2. LOSO cross-validation across studies, for the five diseases with ≥ 3 cohorts:
   obesity, CRC, IBD, CDI, HIV
3. Compare model families: random forest, regularised logistic regression, gradient
   boosting, SVM
4. Study-of-origin classifier, **controls only**, to avoid learning disease instead

Rules:

- `dataset` is **never** a feature. It is the grouping variable for LOSO.
- All preprocessing (filtering, CLR reference set) must be fit **inside** the
  training fold. Fitting on all data first is the classic way cross-study microbiome
  results get inflated.
- Nested CV for hyperparameters
- Decide and record how genera missing from a study are handled: intersection only,
  or fill with zero `[ASK]`

### Phase 6 — Write-up
- Docker or conda-lock environment
- README with a one-command rerun
- Discrepancy log from Phase 3
- Explicit statement of the disease/study confound and what it prevents concluding

---

## 8. Verification checklist

Run before claiming any phase is done.

- [ ] Sample counts per study match `results_folders.yaml` within QC losses
- [ ] Every dataset has ≥ 1 case and ≥ 1 control
- [ ] Genus counts per study are in the 200–350 range
- [ ] Sign agreement with `file-S1` reported as a percentage
- [ ] `file-S3` overlap reported as counts: health / disease / mixed
- [ ] Her Stouffer result reproduced, not just her counting result
- [ ] Random seed fixed and recorded
- [ ] No LOSO fold has preprocessing fit outside it
- [ ] Study-of-origin classifier uses controls only
- [ ] Pipeline runs end to end from a clean checkout

---

## 9. Compute

Measured on the largest study actually used (`ob_goodrich`, 150 MB,
72,256 OTUs × 1,032 samples):

```
read from disk : 10.5 s
genus collapse :  2.4 s
peak memory    :  1.6 GB
result         :  249 genera, 2.1 MB
```

All 28 studies: roughly 3–5 minutes, once. After Phase 1 the working data is about
14 MB total and everything downstream runs in seconds to minutes.

**Requirement:** 16 GB RAM comfortable, 8 GB workable if studies are processed one
at a time. No cluster needed.

---

## 10. Open questions for trainer

1. Effect size choice — Hedges' g on CLR? (section 6)
2. Zero replacement method for CLR?
3. Normalisation — match the paper, or rarefy?
4. Unannotated genera — drop (matching her) or lump?
5. Random-effects estimator — REML + Knapp–Hartung?
6. Minimum studies per genus before pooling — 3?
7. Missing genera in the ML table — intersection or zero-fill?
8. Compute available?
9. **How should the write-up handle the fact that she already did Stouffer?** The
   contribution is effect-size pooling and heterogeneity, not p-value combination.
   Worth confirming this framing is enough for the project scope.
