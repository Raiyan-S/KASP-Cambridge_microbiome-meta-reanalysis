# Poster briefing — what to know cold

Read this, then close it and try to say each section out loud from memory. If you can
do that, you can handle the session.

**Every number in this file comes from one configuration**, recorded in
`results/RUN_CONFIG.txt`: 25 training datasets, 39 genera, 3,467 samples
(1,865 sick / 1,602 healthy), seed 12345. If someone asks "which datasets?", that
file is the answer and it is the same answer for every figure.

---

## The 60-second pitch

> Your gut has trillions of bacteria, and they shift when you're sick. A widely cited
> 2017 paper pooled 28 studies and asked whether some bacteria change in *every*
> disease — a general signature of ill health. It found 51.
>
> It decided by counting: for each bacterium, how many studies found a statistically
> significant difference. That throws away two things — how *big* each difference was,
> and whether the studies actually agreed with each other.
>
> I reproduced the original exactly first, so any later difference is the method and
> not a bug. Then I redid it two ways: combining effect sizes instead of counting, and
> testing whether a classifier trained on some cohorts works on a cohort it has never
> seen.
>
> The short version: the signal is real for colorectal cancer and transfers to a
> completely unseen cohort. For HIV it collapses, and I can show why — a confounder in
> the original data. And most of the paper's 51 shared bacteria rest on studies that
> substantially disagree.

Practise this until it's 45 seconds. Most people will only hear this.

---

## The five numbers

### 1. AUC 0.761 — held-out validation

**What it is.** A colorectal cancer model trained on four cohorts, tested on
`crc_zackular` — 60 people (30 cancer, 30 healthy) from a study that was never in the
original paper and that no model here has seen.

**How.** Random forest, genus-level relative abundance, 37 genera shared across all
five cohorts.

**Why it's solid.** Bootstrap 95% CI [0.62, 0.88]; permutation test p < 0.0001; stable
across five random seeds.

**The comparison that makes it interesting.** The *general* sick-vs-healthy model
scores **0.668** on those same 60 people. So for colorectal cancer, specialisation
buys you about 0.09 of AUC. This is fig5 — both panels, same people.

**What it does NOT prove.** Same processing pipeline, so this tests transfer to new
*people*, not to a different lab's bioinformatics. And 0.76 is a population-level
signal, not a diagnostic test.

**If asked "why is that impressive?"** Because the paper never tested this. Its models
were trained and tested inside single studies.

---

### 2. r = 0.72 → 0.62 — the leak

**What it is.** The paper's global healthy-vs-sick classifier claim is that its
per-dataset scores *correlate* with the per-study scores. That reproduces at r = 0.72.

**The problem.** Two datasets score exactly 1.000 — a perfect classifier, which should
never happen. They are `cdi_schubert` and `noncdi_schubert`, built from **one cohort**:
154 healthy people compared against two different patient groups. Hold one out and its
controls are still in the training set via the other. The model was trained on the
people it was tested on.

**The kicker.** Her code fixes this exact problem for a *different* duplicated pair,
with a comment saying so. It just wasn't applied here.

**Effect.** Removing it: r = 0.62, still significant (p = 0.0016). Her conclusion
survives; the strength was overstated.

**If asked "so is the paper wrong?"** No. The conclusion holds. The effect size was
inflated by a bug.

---

### 3. I² = 84% — the studies disagree

**What it is.** I² is the share of the variation between studies that is real
disagreement rather than sampling noise. 0% = they agree; above 75% = they substantially
contradict each other.

**The finding.** Median I² is 73% across all genera, but **84% among the 51 the paper
calls a shared response** — and 49 of those 51 are above 50%.

**Why that's not an accident.** A genus qualifies as "shared" by being significant in
two *different* diseases. That's easiest to achieve when results are inconsistent, so
the rule preferentially selects the noisiest genera.

**What it does NOT prove.** High heterogeneity is everywhere in this dataset, not just
in her claims. So don't say "her findings are uniquely fragile." Say her shared genera
are the *most* heterogeneous subset.

**Known weakness — say it before they find it.** I² is computed on CLR-transformed
data. For one genus checked, I² was 81% on CLR and 36% on relative abundance. A full
comparison wasn't done. This is in the limitations.

---

### 4. 43 → 15 — non-independence

**What it is.** Pooling effect sizes gives 43 shared genera. Remove the two datasets
that share control samples with others, and only 15 remain.

**Why that's a real finding and not just "less data".** Fifteen control trials removing
two *random* datasets gave a median of 41 (range 21–47). None fell to 15. The collapse
is specific to the duplication.

**Also.** The effect sizes barely change (r = 0.983) — it's the *significance* that
evaporates, which is the signature of duplicated evidence inflating apparent precision.

**Honest framing.** This is a caveat on my own result as much as on hers.

---

### 5. *Bacteroides* g = −1.84 — why HIV fails

**What it is.** The general model reaches only 0.64 on HIV, and disease-specific HIV
models score *below chance* on held-out cohorts. Not noise — systematically
anti-predictive, meaning the rule learned in one cohort reverses in the next.

**Why.** The genera that flip sign between cohorts are *Prevotella*, *Alloprevotella*,
*Catenibacterium*, *Dialister*, *Megasphaera* — all markers of the Prevotella-rich gut
community type — and *Bacteroides*, which is the opposite pole of the same axis.

**The literature.** Noguera-Julian et al. 2016, *EBioMedicine*: the Prevotella
enterotype tracks **men who have sex with men, independently of HIV status**, and
after stratifying for sexual orientation there was no solid evidence of an
HIV-specific dysbiosis.

**Demonstrated in our own data — this is the strong part.** Among **HIV-negative
participants only**, where the disease cannot be the cause:

| genus | effect of risk group | p |
|---|---|---|
| *Bacteroides* | **−1.84** | 0.0001 |
| *Succinivibrio* | +1.44 | 0.002 |
| *Prevotella* | +0.84 | 0.15 |

For comparison, the *HIV* effect on *Bacteroides* in the same cohort is +0.77 — less
than half the size, opposite direction.

**Quote *Bacteroides*, not *Prevotella*.** *Prevotella* only reaches significance if
you add back a third cohort that her config file excludes (`cohort: [BCN0, STK]`).
*Bacteroides* is significant on her own sample set and makes the identical point,
because the two are near mutually exclusive — a *Bacteroides* shift **is** an
enterotype shift.

**Contrast with CRC.** *Peptostreptococcus*, *Porphyromonas*, *Parvimonas* and
*Escherichia/Shigella* are elevated in **all four** CRC cohorts — despite those cohorts
using different 16S regions, sequencers and extraction kits. Real biology survives
technical variation; a confounder doesn't survive a change in who was recruited.

---

## The models story, in one table

| result | number |
|---|---|
| general model, leave-one-dataset-out, mean | 0.599 |
| general model, best disease (CDI) | 0.82 |
| general model, worst diseases (t1d, par, asd) | 0.46–0.51 |
| general model on colorectal cancer | 0.52 |
| CRC specialist on an unseen cohort | **0.761** |
| general model on those same 60 people | 0.668 |
| leave-one-**disease**-out, mean change | −0.017 (n.s.) |

**What it adds up to.** A general "sick gut" classifier exists but is weak. Removing an
entire disease from training barely changes it, which means it was never using
disease-specific information in the first place.

### Specialist versus generalist — the result worth leading with

Across all 22 held-out datasets the average difference is +0.003 and 11 of 22 favour
the specialist, so overall **neither wins**. But the average hides the finding:

| disease | specialist minus generalist | cohorts |
|---|---|---|
| colorectal cancer | **+0.202** | 4 of 4 favour the specialist |
| C. difficile | **+0.067** | 3 of 3 favour the specialist |
| obesity | +0.003 | split |
| IBD | −0.062 | 2 of 2 favour the generalist |
| type 1 diabetes | −0.132 | 2 of 2 |
| **HIV** | **−0.200** | 3 of 3 favour the generalist |

Read it this way:

> Specialising helps exactly where a real disease-specific biology exists. It *hurts*
> for HIV — and it hurts consistently, in all three cohorts — because a specialist
> trained on one HIV cohort learns that cohort's confounder rather than the disease.
> The general model does better there precisely because it can't fit the confounder.

That is the same conclusion as the *Bacteroides* result, reached from the modelling
side instead of the statistics side. Two independent routes to it is worth saying.

**Do not say "specialists beat generalists."** The overall test is p = 0.90. Say it
depends on the disease, and give CRC and HIV as the two poles.

---

## Hard questions

**"Did you find the paper is wrong?"**
No. Its numbers reproduce exactly — that's how I know my pipeline is right. Its methods
were standard in 2017. The point is that vote counting can't distinguish studies that
agree from studies that contradict each other, and for a claim about a *shared*
response that distinction is the whole question.

**"Why should I believe your reproduction?"**
All 30 comparisons match the published q-values to 1e-6, and both published gene lists
reproduce at 100%. I couldn't run her code — it's Python 2.7 with dependencies that no
longer install — so I reimplemented it from the source as a specification.

**"Which datasets did you use?"**
25 for the models. Excluded: two IBD studies whose controls are `nonIBD` rather than
healthy, `cdi_youngster` (4 controls), and two datasets that share control samples with
others. Three more are held out entirely as a validation set. It's in
`results/RUN_CONFIG.txt` and one config file drives every figure.

**"Isn't AUC 0.76 too low to be useful?"**
Yes, clinically. It's a population-level association, not a diagnostic. The claim is
that the signal is *real and transferable*, not that it's deployable.

**"Why only 60 samples in the validation?"**
That's the size of the held-out cohort. The confidence interval [0.62, 0.88] reflects
that uncertainty honestly, and a permutation test rules out chance.

**"Did you try to improve the general model?"**
Yes, and nothing worked. Against a baseline of 0.599: restricting to the 11 genera the
meta-analysis flags gives 0.583, gradient boosting 0.566, logistic regression 0.550.
Requiring genera to be both significant *and* consistent across studies leaves too few
to model at all — which is itself the finding, and the same one the meta-analysis
reports. When three different algorithms land in the same place, the ceiling is in the
data, not the model.

**"Which genera are important?"**
Careful here. Random forest and logistic regression rank them almost independently
(Spearman −0.13). Report the ranking as model-specific, not as biology.

**"Did you do the CLR sensitivity check?"**
Partially — a relative-abundance versus CLR comparison is in `clf_representation.tsv`.
The full I² sensitivity analysis was not done and is stated as the main outstanding
limitation.

---

## If you don't know

Say so, then say what you'd do:

> "I don't know — I'd check X."

Do not guess at a number. One invented figure undoes every real one.

---

## If asked how much was AI-assisted

Answer plainly. Something like:

> "I used an AI assistant heavily for the code. I directed the analysis, chose what to
> test, and verified the results — including catching several claims that didn't
> survive checking, which I then corrected or dropped."

That's true and it's defensible. Being caught understating it is much worse than saying
it upfront.

---

## Three things to avoid saying

1. **"The global model rescues HIV."** It reaches 0.64 there, and one of its three
   cohorts is below chance. It is less wrong than the specialist, not good.
2. **"Disease-specific models beat general ones."** Across 22 held-out datasets the
   mean difference is +0.003, p = 0.90. Say instead that it depends on the disease:
   +0.20 for colorectal cancer, −0.20 for HIV.
3. **"*Prevotella* differs in healthy controls at p < 0.001."** Only with the cohort
   her config excludes. Say *Bacteroides*.

---

## The one sentence to end on

> Vote counting can't tell whether the studies agree, and for a claim about a shared
> cross-disease response, that's the entire question.
