# Figure guide

For each figure: what kind of plot, how to read it, what to point at, what to say.
Written against the final versions in `figures/`.

---

# The story, in order

The poster should read as one argument, not six results. This order works:

| # | Figure | The beat |
|---|---|---|
| 0 | *(text panel)* | 28 studies, 3,742 people, 11 diseases, one uniform pipeline |
| 1 | **fig1** | The paper counted significant studies. Counting misses real effects. |
| 2 | **fig2** | And the 51 genera it calls a shared response are the ones studies agree on *least*. |
| 3 | **fig8** | So does a shared signal exist at all? One model, all diseases — only partly. |
| 4 | **fig5** | Give one disease its own model, test on people nobody has used: 0.76 vs 0.67. |
| 5 | **fig9** | What is it using? Losing good bacteria — plus, in CRC, gaining bad ones. |
| 6 | **fig7** | Why CRC transfers and HIV doesn't. |

**Why this order works.** It is one argument in two halves. The first two figures say
the original method cannot tell agreement from disagreement, and that its headline
result is built on the disagreeing genera. That earns the question the second half
answers: if the statistics are shaky, is there any shared signal a model can find?
The answer — weak in general, real for colorectal cancer, actively misleading for
HIV — lands harder once the audience knows why you doubted the original list.

**The single sentence tying it together:**

> Whether a microbiome signature is real depends on whether the studies behind it
> agree — and you cannot tell that by counting how many found something significant.

**If you have space for only four:** **fig1 → fig2 → fig8 → fig7**. That keeps both
halves — the problem with counting, and what the models say about it. Dropping to the
four models figures alone (fig8 → fig5 → fig9 → fig7) also works and is self-contained,
but it loses the reason the project exists.

**Layout.** Put fig1 and fig2 in the left column under a heading like *"Counting studies
hides disagreement"*, and the model figures under *"So is there a shared signal?"*. Two
headed columns read far better than six equal panels.

**One caution.** Your mentor asked you to lead with the models. Leading with fig1 and
fig2 is the stronger *argument*, but be ready to say in one sentence why the statistics
come first — "this is what motivated the modelling" — so it doesn't look like you
ignored the steer.

---

# fig1 — why pool instead of count

**Plot type.** A forest plot — the standard meta-analysis figure. One row per study,
plus a diamond for the combined result.

**How to read it.**
- Each dot is one study's effect size; the horizontal line is its 95% confidence
  interval; the caps are its ends.
- Dot size is how much that study counts toward the combined answer.
- **The rule: if a study's line touches the zero line, that study found nothing
  significant.**
- The green diamond is the pooled estimate; its width is its confidence interval.

**What to point at.** Trace the zero line down with your finger — every interval
crosses it. Then the diamond, sitting clear of zero.

**Say this.**
> "Seventeen studies measured *Bilophila*. Not one found a significant difference on
> its own, so the counting rule gives it zero votes and never reports it. Combined, the
> effect is clear — 0.19, interval 0.11 to 0.27."

**Volunteer.** Six of the seventeen point the other way. The claim is not that they all
agree — it is that none is individually significant yet the pooled estimate is, and I²
of 29% says the disagreement is modest.

**Why 17 and not 20.** Three datasets use `nonIBD` rather than healthy controls and are
excluded from cross-disease pooling, so they're excluded here too and the picture
matches the number.

---

# fig2 — do the studies agree?

**Plot type.** Two vertical box plots with the individual genera as dots behind.

**How to read it.**
- y-axis is **I²** — the percentage of the difference between studies that is real
  disagreement rather than random noise. Near 0 means the studies agree; above 50%
  means they substantially don't.
- Left box: every other genus. Right box: the 51 the paper calls a shared response.
- The thick line in each box is the median.

**Why box plots and not histograms.** The two groups are different sizes (144 vs 51),
so raw counts would not be comparable. A box plot describes each group's shape
independently of how many are in it.

**What to point at.** The right box sits higher. Medians 68% vs 84%.

**Say this.**
> "The genera the paper singles out as a shared cross-disease response are the ones
> whose underlying studies agree *least*. That follows from the rule itself — a genus
> qualifies by being significant in two different diseases, which is easiest when
> results are inconsistent."

**Volunteer.** High disagreement is common throughout this dataset, not unique to her
claims. The point is that her shared set is the *most* disagreeing subset, not that it
is uniquely bad.

---

# fig8 — one model for all diseases

**Plot type.** A dot plot. One row per disease, one dot per dataset, a vertical bar
at the median.

**How to read it.**
- x-axis is AUC: 0.5 is a coin flip, 1.0 is perfect.
- Each dot is one dataset that was held out of training entirely.
- The thick bar is the median for that disease.
- Colour: green ≥ 0.70, amber 0.60–0.70, red below.

**What to point at.** The spread. CDI at 0.82 down to T1D at 0.46 — the same model,
wildly different results. Colorectal cancer sits at 0.52, essentially chance.

**Say this.**
> "One model trained on everything, tested on each dataset it had never seen. It works
> for acute infection and some liver disease, and is at chance for autism, Parkinson's
> and type 1 diabetes. So a single general 'sick gut' classifier exists, but it isn't
> useful for most diseases — including colorectal cancer, which needs its own model."

**Volunteer.** This excludes `cdi_youngster`, which has only 4 controls, the two
datasets that share control samples, and the two IBD studies whose controls are
`nonIBD` rather than healthy. Including cdi_youngster would have put CDI near 0.94,
which would have been flattering and wrong. The exact list is in
`results/RUN_CONFIG.txt`, and one config file drives every figure here.

---

# fig5 — tested on people nobody has used

**Plot type.** Two strip plots — every dot is one person, jittered so they don't
overlap. The same 60 people appear in both panels, scored by two different models.

**How to read it.**
- Left panel: a model trained only on colorectal cancer cohorts. AUC 0.76.
- Right panel: the general sick-vs-healthy model. AUC 0.67.
- In each, left column is 30 healthy people, right column 30 cancer patients.
- Vertical position is the model's predicted risk score; the black bar is the median.

**What to point at.** The left panel separates; the right panel barely does. Same
people, same day, different model.

**Say this.**
> "These 60 people are from a study that was never in the original paper, and no model
> here has ever seen them. The cancer-specific model scores the patients higher — in 76%
> of random patient–healthy pairs, the patient gets the higher score. The general
> sick-versus-healthy model manages only 67% on the same people. So for colorectal
> cancer there is genuine disease-specific signal, not just a general illness signal."

**Volunteer before you're asked.** The clouds overlap a lot — that *is* what an AUC of
0.76 looks like. It is a population-level signal, not a diagnostic test. Anyone who
says "that looks like a lot of overlap" is right, and agreeing is the correct answer.

---

# fig9 — which bacteria, and which direction

**Plot type.** A grid. Rows are bacteria, columns are models, a marker where that
model uses that genus in its top 8.

**How to read it.**
- ▼ blue = that bacterium is **depleted** in patients.
- ▲ red = **enriched** in patients.
- The GLOBAL column is the general healthy-vs-sick model; the rest are per-disease.
- Rows above the dotted line are the general model's own top 8.

**What to point at.** A wall of blue arrows pointing down — then the red cluster in the
`crc` column pointing up.

**Say this.**
> "The general model is built almost entirely on beneficial bacteria being lost —
> *Faecalibacterium*, *Roseburia*, butyrate producers. All eight point down. Colorectal
> cancer is the one disease with its own signature, and it's the opposite direction:
> *Peptostreptococcus*, *Porphyromonas*, *Parvimonas* are oral bacteria being gained.
> Two different mechanisms — general illness depletes, colorectal cancer also enriches."

**On the colours.** Blue-down / red-up is the standard depleted/enriched convention in
this field. It says nothing about good or bad — here both directions are unhealthy.
Green would have implied "up is good," which would be wrong.

**Caveat if pressed.** These are random-forest importances. Logistic regression ranks
the genera almost independently (Spearman −0.13), so this is one model's view, not a
biological ranking.

---

# fig7 — why CRC transfers and HIV doesn't

**Plot type.** Two dot plots. One row per bacterium, one dot per study.

**How to read it.**
- Right of the vertical line = more of that bacterium in patients; left = more in
  healthy people.
- Green = every study agrees on direction. Red = they don't.

**What to point at.** Left panel, all dots on one side. Right panel, dots on both.

**Say this.**
> "These are the bacteria the colorectal cancer model uses. Every one is elevated in
> patients in all four cohorts — and those cohorts used different 16S regions,
> different sequencers, different DNA kits. Real biology survives that.
>
> On the right are the bacteria driving the HIV models. Same genera, opposite
> directions in different studies. They are markers of a gut community type that tracks
> diet and lifestyle, and there is a published paper showing that once you account for
> that, no HIV-specific signature remains. A model trained on one HIV cohort learns a
> rule that reverses in the next."

**The reference,** if asked: Noguera-Julian et al. 2016, *EBioMedicine*.

---

# If you're asked about a plot type

> "It's a [forest plot / strip plot / box plot]. The x-axis is X, the y-axis is Y, and
> the thing to look at is Z."

Naming the axes and the takeaway is enough.

---

# The six sentences that carry the poster

In the order they appear.

1. **fig1** — "Seventeen studies measured this genus, none of them significant on its
   own, so counting never reports it. Pooled, the effect is clear."
2. **fig2** — "The 51 genera the paper calls a shared response are the ones its studies
   agree on least — median I² of 84%."
3. **fig8** — "One model for all diseases works for acute infection and not much else."
4. **fig5** — "Give colorectal cancer its own model and it reaches 0.76 on 60 people
   nobody has used; the general model gets 0.67 on the same people."
5. **fig9** — "Illness generally means losing good bacteria; colorectal cancer also
   means gaining specific bad ones."
6. **fig7** — "It transfers for CRC because the biology is consistent, and fails for
   HIV because a confounder differs between cohorts."

**If someone only stops for thirty seconds**, say 2 and 4. Those are the finding and
the evidence; the rest is how you got there.


---

# One thing to know about every figure

All the classification figures are built from **one** dataset list and **one** feature
rule, defined in `src/config.py` and applied by `src/rerun_all.py`. The exact list is
written to `results/RUN_CONFIG.txt` each time it runs:

- **25 training datasets**, 39 genera, 3,467 samples (1,865 sick / 1,602 healthy)
- excluded: `ibd_papa` and `ibd_gevers` (controls are `nonIBD`, not healthy),
  `cdi_youngster` (4 controls), `noncdi_schubert` and `ob_zhu` (share control samples
  with another dataset)
- held out entirely and never trained on: `crc_zackular`, `ob_jumpertz`, `ob_escobar`
- a genus is kept if it was detected in at least 80% of the 25 training datasets
- seed 12345 throughout, so every number reproduces exactly

**If asked "which datasets did you use?"** — that list, and it is the same for every
figure. Earlier drafts of this project used slightly different lists in different
places, which made two figures quote different AUCs for the same disease. Fixing that
is why `config.py` exists.
