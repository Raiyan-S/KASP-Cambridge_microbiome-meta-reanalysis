# What this project is, explained from scratch

No background assumed. Every term is defined the first time it appears.

---

## 1. The biology, in one page

Your gut contains trillions of bacteria — hundreds of different kinds, in wildly
different amounts. Collectively they're called the **gut microbiome**.

Which bacteria you have seems to shift when you're ill. Over the last fifteen years
many research groups have investigated this the same way: take a group of patients
with some disease, take a group of healthy people, measure the bacteria in stool
samples from both, and ask what's different.

### How the bacteria get measured

Every bacterium has a gene called **16S rRNA**. It's present in all of them, and it
varies just enough between species to act as an identifier — like a barcode.

So you extract DNA from a stool sample, sequence only that one gene, and count how
many copies of each variant you find. The output is a long list: *this sample had
3,100 reads of one variant, 218 of another,* and so on.

Two terms fall out of that:

- **OTU** (Operational Taxonomic Unit) — a cluster of near-identical 16S sequences,
  standing in roughly for "one kind of bacterium." Each study defines its own OTUs, so
  OTU #5 in one study has nothing to do with OTU #5 in another.
- **Genus** — a level of biological naming above species. *Bacteroides* is a genus;
  *Bacteroides fragilis* is a species within it. Genus names are shared across all
  studies, which is what makes comparison between them possible at all.

### Why any of this is hard

Every one of these studies is small, and they were all done differently. One enrolled
40 people in France, another 300 in China. Different diets, different DNA extraction
kits, different sequencing machines, different sections of the 16S gene. So the field
ended up with dozens of individual results that don't cleanly agree, and no settled
overall picture.

---

## 2. The paper being re-analysed

**Duvallet et al. (2017), *Nature Communications*.**

She gathered 28 published studies covering 10 diseases and about 5,000 people, and
reprocessed all of them through one identical pipeline — same OTU definitions, same
reference database. That uniform reprocessing is the real contribution, and it's what
makes this project possible in a semester rather than a year.

Then she asked a good question:

> Are there bacteria that change in **every** disease? A general "unhealthy gut"
> signature, rather than something specific to one illness?

### How she answered it

**Step one, per study.** For each genus in each study separately, she ran a statistical
test comparing patients to healthy controls.

The test is **Kruskal–Wallis**. It works on *ranks*: line all the samples up from least
to most of that genus and ask whether the patients cluster toward one end. Rank-based
means it assumes nothing about the shape of the data, which matters because bacterial
abundances are wildly skewed.

It returns a **p-value** — the probability of seeing a difference this big if there
were really no difference at all. Small p-value = surprising = probably real.

Because she tested ~200 genera per study, some would look significant by pure chance.
So she applied **FDR correction**, which adjusts the p-values for the number of tests.
A corrected p-value is called a **q-value**. The convention is that q < 0.05 counts as
significant.

**Step two, combining the studies.** For each genus, she went through the studies and
asked "did this one reach q < 0.05 — yes or no?" Then she counted the yeses:

- significant in **≥ 2 studies of the same disease** → disease-specific
- significant in **≥ 2 different diseases** → part of the shared signature

That produced her headline result: **51 shared genera** — 24 associated with health,
20 with disease, 7 going both ways.

This procedure has a name: **vote counting**.

---

## 3. What's wrong with counting votes

Nothing about it is fraudulent or careless. It was a normal thing to do in 2017. But
it throws away almost everything you know, in two specific ways.

### Problem one: it can't see consistent weak evidence

Imagine four studies that each find the same difference, in the same direction, but
each is a bit too small to be convincing alone:

```
study A   difference present, p = 0.16   →  votes NO
study B   difference present, p = 0.16   →  votes NO
study C   difference present, p = 0.16   →  votes NO
study D   difference present, p = 0.16   →  votes NO
                                     total votes: 0
```

The genus is invisible. It never appears in the results at all.

But four independent studies agreeing perfectly *is* evidence. Combined properly, that
same data gives roughly p = 0.005 — clearly significant. Vote counting can't see it,
because it converts everything to yes/no before combining, and four "no"s add up to
nothing.

This bias runs against small studies systematically — which is most of this dataset.

### Problem two: it can't tell agreement from contradiction

Two genera, both "significant in 2 studies":

```
genus X:   +0.80,  +0.75,  +0.82      the studies agree closely
genus Y:   +0.90,  -0.85,  +0.10      the studies contradict each other
```

Vote counting treats these identically. But genus Y is arguably evidence that there's
*no* reliable effect — the studies are pointing opposite ways. Nothing in the method
can distinguish these two situations.

**This is the core of the project.** When you claim a "shared response across
diseases," whether the studies actually agree is the whole question — and the method
used couldn't answer it.

---

## 4. What this project does instead

### The technique: meta-analysis

**Meta-analysis** is the standard way of combining separate studies. It's what medical
researchers use to pool drug trials. Instead of asking each study yes/no, you record
two numbers from each:

1. **Effect size** — *how big* the difference was, not just whether it passed a cutoff.
2. **Standard error** — how uncertain that estimate is. Bigger studies give smaller
   standard errors.

Then you take a weighted average, where precise studies count for more.

The effect size used here is **Hedges' g**: the difference between the group averages,
divided by how spread out the values are. Dividing by the spread is what makes studies
comparable — it turns "0.03 higher in relative abundance" into "0.8 standard
deviations higher," which means the same thing in any study.

### One necessary technical step: CLR

There's a trap in this kind of data. Bacterial abundances are usually expressed as
percentages of a sample, and percentages must add up to 100%. So if *Bacteroides*
rises from 30% to 60%, every other genus's percentage must fall — even if nothing
happened to those bacteria. The data manufactures changes that aren't real.

**CLR** (centered log-ratio) fixes this by changing the question. Instead of "what
share of this sample is this genus," it asks "how does this genus compare to the *other
genera in the same sample*." Mechanically: divide each genus by that sample's
geometric mean, then take the logarithm.

A CLR value of 0 means "exactly typical for this sample"; positive means above average
for that sample, negative below. Because every comparison is internal to one sample,
the add-up-to-100% constraint disappears.

### The number that makes this worth doing: I²

Meta-analysis produces something vote counting cannot: a measure of **how much the
studies disagree with each other**, called **I²**.

```
I² near 0%    the studies agree; differences are just sampling noise
I² around 50% moderate disagreement
I² above 75%  the studies substantially contradict each other
```

I² is precisely the thing needed to tell genus X from genus Y above. No published
analysis of this dataset reports it.

### Fixed vs random effects

One more choice worth understanding. A **fixed-effect** model assumes every study is
measuring one identical true value, and all differences between them are noise. A
**random-effects** model allows each study its own true value, scattered around a
common average.

Random effects is used here, and there's a one-line reason:

> Fixed effect assumes the studies agree. Whether the studies agree is the research
> question. So it can't be assumed.

---

## 5. What was actually done

### Part one: reproduce the original paper

Before changing anything, rebuild her exact result. This is a **control experiment**.
If the pipeline can recreate her published numbers, then any later difference is
caused by the new method rather than by a bug in loading the data. Without it, a
different answer means nothing.

Her code is public but written in Python 2.7 with decade-old dependencies and can no
longer be installed. So it was read as a written specification and reimplemented from
scratch in modern Python.

**Result: exact.** All 30 comparisons match her published q-values, and both of her
published gene lists reproduce at 100%.

### Part two: the new analysis

Same data, same per-study step, different combining rule — effect sizes pooled with a
random-effects model, reporting the pooled effect, a confidence interval, and I².

---

## 6. The numbers

### The data

```
33   study folders available
28   folders the paper used
30   case/control comparisons     (2 folders are read twice — see note below)
11   diseases
```

Two folders yield two comparisons each. Schubert's cohort had healthy people, people
with *C. difficile* infection, and people with diarrhoea *without* it — two separate
disease questions against the same controls. Zhu's cohort splits the same way into
obesity and NASH. Hence 28 studies but 30 comparisons.

```
3,742   samples analysed
2,210   cases
1,816   controls
   23   smallest cohort
  613   largest cohort
```

That 27-fold spread in cohort size is exactly why weighting studies by precision
matters.

### The processing

```
82,665 → 193    OTUs collapsed to genera (one example study)
35 – 193        genera per study, median 78
298 × 30        the final q-value table
31%             of that table is filled — most genera aren't detected in most studies
```

### The results

```
                              genera called "shared"
vote counting (hers)                 51        24 health, 20 disease, 7 mixed
Stouffer (also hers)                111
random-effects pooling (new)         43        12 health, 31 disease

median I², all genera                          73.4%
median I², the genera she calls shared         84.0%
her shared genera with I² ≥ 50%                49 of 51
```

Per disease, pooled within each:

```
disease   genera tested   significant   median I²
cdi            102             69         72.9%
crc             65              8         35.9%
ibd             61             13         38.2%
ob              79              1         43.3%
hiv             46              0         53.6%
```

---

## 7. What it means

**The main finding.** Of the ~50 genera the paper reports as a shared cross-disease
signature, only a handful hold up as both statistically significant *and* consistent
across studies. For most of the rest, the underlying studies substantially disagree —
and the original method had no way to reveal that.

**A genus that holds up.** *Escherichia/Shigella* appears in 18 studies, all pointing
the same direction, with low heterogeneity and a tight confidence interval. This is a
genuinely well-supported cross-disease signal, and pooling states it more strongly than
vote counting could.

**A genus that doesn't.** *Blautia* is on the paper's shared health-associated list.
Its two obesity studies flatly contradict each other — one finds it higher in obesity,
the other lower. Vote counting records one vote each and moves on.

**Two methods, two answers.** Vote counting and Stouffer are *both hers*, and they
disagree on the direction of 7 genera. That's before effect sizes enter the picture —
evidence on its own that the choice of combining rule changes the conclusion.

---

## 8. Honest limitations

Stated plainly, because a result presented without its caveats invites the caveats to
be found by someone else.

**High heterogeneity is everywhere in this dataset**, not only in her claims — median
I² is 73% across all genera. So the correct statement is not "her findings are
uniquely fragile." It's that the genera she singles out are the *most* heterogeneous
(84% vs 68%), which makes sense: the counting rule preferentially picks up genera that
behave inconsistently across diseases.

**One disease dominates.** 69 of the 91 within-disease significant genera come from
CDI alone. Obesity yielded 1; HIV yielded 0.

**Two "studies" aren't independent.** `cdi_schubert` and `noncdi_schubert` share the
same 154 control samples; `nash_zhu` and `ob_zhu` share 16. Meta-analysis assumes
independence between studies. This is inherited from the original design rather than
introduced here, but it needs a sensitivity check.

**Disease and study are confounded.** Each study contributes one disease, so it is
impossible to fully separate "this genus responds to disease" from "this lab's
protocol produces this reading."

**Small k.** Six of the eight most consistent genera rest on only 3 studies each. An
I² of 0% with 3 studies more often means "too few studies to detect disagreement" than
"the studies genuinely agree."

**Was the paper wrong?** No. It did what was standard at the time, and its numbers
reproduce exactly — which is how we know this pipeline is correct. Better tools exist
now. High disagreement between studies doesn't make findings false; it makes the
evidence weaker than a count of significant studies implies.

---

## 9. Glossary

| Term | Meaning |
|---|---|
| **16S rRNA** | A gene present in all bacteria, variable enough to identify them — a barcode |
| **OTU** | A cluster of near-identical 16S sequences; roughly one kind of bacterium. Not comparable between studies |
| **Genus** | A naming level above species (*Bacteroides*). Shared across studies, so everything is collapsed to it |
| **Relative abundance** | Each sample's counts divided by its total, so every sample sums to 1 |
| **Kruskal–Wallis** | A rank-based test for whether two groups differ. Assumes no particular data shape |
| **p-value** | Probability of a difference this large if there were truly none. Small = surprising |
| **FDR / q-value** | A p-value corrected for having run hundreds of tests at once |
| **Vote counting** | Combining studies by counting how many crossed a significance cutoff |
| **Stouffer's method** | Combining the p-values themselves into one, weighted by study size |
| **Meta-analysis** | Combining studies by pooling effect sizes, weighted by precision |
| **Effect size** | How big a difference is, independent of whether it's statistically significant |
| **Hedges' g** | Difference in group means divided by the spread, so studies become comparable |
| **Standard error** | How uncertain an estimate is. Shrinks as studies get larger |
| **CLR** | Centered log-ratio. Measures each genus against the others in its own sample, removing the sum-to-100% problem |
| **I²** | Percentage of variation between studies that is real disagreement, not noise |
| **tau²** | The estimated variance of the true effects between studies |
| **Random effects** | A model allowing each study its own true effect, rather than one shared value |
| **Batch effect** | A difference caused by lab technique — machine, kit, protocol — rather than biology |
