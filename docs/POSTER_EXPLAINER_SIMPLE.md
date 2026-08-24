# Understanding the poster — simple explainer

Everything here is written to be said out loud in plain words. Each section
answers the questions people are most likely to ask.

---

## The whole poster in 4 sentences

Your gut is full of bacteria, and they shift when you get sick. A famous 2017
paper pooled 28 studies and asked: are there bacteria that change in **every**
disease — a shared "sick gut" signature? It found 51 such bacteria by
**counting** how many studies called each one significant. We redid it by
measuring **how big** each change is and **whether the studies agree** — and the
"shared signature" turns out to be small, driven mostly by one disease, and
built on studies that disagree with each other.

**The one line to end on:** whether a shared signature is real depends on
whether the studies behind it agree — and counting significant results cannot
tell you that.

---

## A better introduction (you can use this text)

> Gut bacteria change when we are ill. But do the **same** bacteria change in
> **every** illness — a shared signature of a "sick gut"?
>
> Duvallet et al. (2017) said yes: 51 bacteria, found by counting how many
> studies reported each one as statistically significant. But being
> "significant" depends on how many people were in the study, and says nothing
> about how **big** the change was or whether the studies **agreed**.
>
> We reproduce their result exactly, then re-analyse it two ways they did not:
> by the **size** of each change, and by testing whether a computer model
> trained on some studies can spot illness in a study it has never seen.

Why this is better than a long paragraph: it leads with the actual question, it
names the weakness of "counting significant," and it sets up your three aims.

---

## Figure 1 — the flowchart

**What it shows:** the same 28 studies sent down two paths. Path 1 (red) is what
the paper did — count significant studies → 51 bacteria. Path 2 (green) is what
we did — pool the effect sizes → 43 bacteria, of which **21 overlap** with the
paper's 51.

**Likely question — "why two numbers, 51 and 43?"**
They are two different ways of deciding which bacteria "count." Counting asks
*how many studies passed a significance line*. Pooling asks *how big is the
average change, once you combine the studies properly*. They mostly agree
(21 bacteria in common) but not completely.

---

## Figure 2 — the heatmap (bacteria × disease)

**What it shows:** each row is a bacterium, each column is a disease. Colour is
the **change in abundance** in patients: **red = more in patients, blue = more
in healthy people**. The purple strip on the right is **study disagreement (I²)**.
The coloured "Role" squares group bacteria as beneficial fibre-fermenters
(green) or oral/opportunistic bugs (red). Bold names are bacteria flagged by
**both** counting and pooling.

**Q — what is the biology / the unique finding here?**
Two clean patterns. The green fermenters (Faecalibacterium, Roseburia,
butyrate-makers) are **blue** — they are *lost* in illness. The red oral bugs
(Fusobacterium, Enterococcus, Veillonella) are **red** — they are *gained*.
So "a sick gut" broadly means **losing good fermenters and gaining oral
bacteria**. That is the classic picture of dysbiosis, and it holds most strongly
for C. difficile.

**Q — do the two methods (counting and pooling) agree on which bacteria?**
Partly. 21 bacteria are found by both (the bold names). But 30 are found only by
counting and 22 only by pooling. When a bacterium survives *both* methods, you
can trust it more — that is why the bold ones matter.

**Q — what is "study disagreement" (I²) and why does it matter?**
I² is the percentage of the difference between studies that is **real
disagreement** rather than random noise. 0% means the studies agree; above 75%
means they strongly contradict each other. This matters because the paper's
"shared" bacteria have a median I² of **84%** — meaning the bacteria it singled
out are exactly the ones its studies agree on *least*. A shared signature built
on disagreeing studies is shaky.

**Q — why is C. difficile so brightly coloured but colorectal cancer so pale,
even though CRC has a few dark-red squares?**
Because the *size* of the changes is very different.

- In **C. difficile** the typical change is huge — median effect size **0.62**,
  with some bacteria at 1.5–2.2. C. difficile is an acute infection usually
  treated with antibiotics, which wipe out most of the gut community, so almost
  everything shifts dramatically → bright blues and reds.
- In **colorectal cancer** the typical change is small — median effect size only
  **0.13**. Most bacteria barely move → pale colours.
- The few **dark-red CRC squares** are the oral bacteria the tumour environment
  favours — Peptostreptococcus (0.70), Porphyromonas (0.65), Parvimonas (0.61).
  They are genuinely raised, but they are a **handful** of bacteria, not the
  whole community, so the column is mostly pale with a few strong spots.

In short: **C. difficile shifts the entire gut; colorectal cancer shifts only a
few specific bacteria.** Same colour scale, very different biology.

---

## Figure 3 — the per-dataset panel (three columns)

**What it shows:** each row is one dataset (one cohort). There are three columns,
each a different measurement, sharing the same rows so you can read across.

1. **Genera gained / lost** — did patients have *more* or *fewer* kinds of
   bacteria than healthy people? (bar left = fewer, right = more.)
2. **Shannon diversity change** — a fancier diversity score that also accounts
   for how evenly the bacteria are spread, not just how many kinds.
3. **AUC — general model** — how well one "sick vs healthy" computer model does
   on that dataset when it was held out of training. 0.5 = coin flip, 1.0 =
   perfect.

**Q — why do some datasets contradict each other?**
This is the whole point of the figure, and the best example is **HIV**:

- `hiv_lozupone` patients **gain** about 12 kinds of bacteria (p < 0.001).
- `hiv_noguerajulian` patients **lose** about 10 kinds (p < 0.001).

Same disease, opposite directions, both highly significant. The same happens in
colorectal cancer (`crc_baxter` gains, others barely move). Studies of the *same
disease* disagree — which is exactly why you cannot trust a "shared signature"
that was found by counting significant results.

**Q — why don't the three columns always agree within one dataset?**
Because they measure different things. A dataset can lose *kinds* of bacteria
(column 1) but keep its Shannon diversity steady (column 2) if the survivors
become more even. And the model's AUC (column 3) depends on *which* bacteria
shift, not on how many — so a dataset with little diversity change can still be
easy or hard to classify. The three columns disagreeing is normal; it shows that
"number of bacteria," "evenness," and "predictability" are three separate
things.

---

## Figure 4 — testing on people nobody has used

**What it shows:** 60 people (30 healthy, 30 colorectal-cancer) from a study that
was **never** in the original paper and that no model here has seen. Two models
score them: one trained only on colorectal cancer, one general "sick vs healthy"
model.

**Q — what is "model's predicted risk score" (the y-axis)?**
It's the model's guess, from 0 to 1, of how likely each person is to be a
patient, based only on their gut bacteria. 0 = "looks healthy," 1 = "looks like
a patient." Each dot is one person. If the model works, the cancer dots sit
**higher** than the healthy dots. They do — the cancer-specific model reaches
**AUC 0.76**, meaning in 76% of random patient–healthy pairs the patient scores
higher. The clouds overlap a lot, which is honest: this is a
**population-level signal, not a diagnostic test.**

---

## Figure 5 — why colorectal cancer transfers but HIV fails

**What it shows:** each dot is one study's effect size for a key bacterium. Left
panel = colorectal cancer, right panel = HIV. Dots coloured by which study they
came from.

- **Colorectal cancer (left):** all the dots for each bacterium sit on the
  **same side** — every cohort agrees, even though they used different labs,
  sequencers and kits. Real biology survives that. So a model trained on one CRC
  cohort works on another.
- **HIV (right):** the dots for each bacterium are on **both sides** — the
  cohorts disagree about direction. So a model trained on one HIV cohort learns
  a rule that **reverses** in the next, and does worse than guessing.

**Q — what is causing the HIV contradiction?**
A **confounder** — something other than HIV that differs between the cohorts.
The bacteria that flip (Prevotella, Alloprevotella, Catenibacterium) are markers
of a gut "community type" that tracks **diet and lifestyle**, not the virus. In
our own data, among **HIV-negative people only**, these bacteria differ sharply
by the participants' risk group:

- *Prevotella* differs by risk group with effect size **+1.13** (p < 0.001),
- *Bacteroides* (its opposite) by **−1.61** (p < 0.001),

while the **HIV** effect on the same bacteria is small and often not significant
(Prevotella −0.43, p = 0.06). In plain words: **the cohorts recruited different
kinds of people, and that — not the virus — is what the models were picking up.**
Different HIV studies enrolled different proportions of these lifestyle groups,
so the "HIV signal" points in opposite directions in different studies.

---

## Key findings box — the take-home

- **Illness = losing fermenters, gaining oral bacteria** — strongest in C.
  difficile.
- **Colorectal cancer has a real, transferable signature** (oral bacteria, AUC
  0.76 on unseen people).
- **HIV's "signature" is a lifestyle confounder**, not the virus.
- **A shared signature is only real if the studies agree** — counting
  significant results cannot tell you that.

---

## Fast answers to tough questions

**"Did you prove the paper wrong?"**
No. We reproduced its numbers exactly — that's how we know our pipeline is
correct. Its method was standard in 2017. We're showing that *counting* can't
tell agreeing studies from disagreeing ones, and for a claim about a *shared*
response that difference is everything.

**"Isn't AUC 0.76 too low to be useful?"**
Clinically, yes. It's a population-level association, not a diagnostic. The point
is that the signal is real and transfers, not that it's a medical test.

**"Why is one bacterium 'good' and another 'bad'?"**
We only labelled the two well-established groups: fibre-fermenting butyrate
producers (beneficial) and oral/opportunistic bacteria (usually not). Debatable
ones we left as "other."

**"How much was done with AI / help?"**
Answer plainly: you directed the analysis, chose what to test, and checked the
results — including catching claims that didn't survive checking and correcting
them.

**If you don't know something:** say "I don't know — I'd check X." One invented
number undoes every real one.
