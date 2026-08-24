# The Figure 2 → Figure 3 story (poster-session script)

Everything below is written to be said out loud. Figures 2 and 3 are two halves
of one argument, so tell them as one story.

---

## The through-line (open and close with this)

> A disease only leaves a **detectable, transferable** mark on the gut when its
> effect is both **large** and **consistent across studies**. Figure 2 shows how
> large each disease's effect is and how much the studies agree; Figure 3 shows
> whether that turns into a whole-gut change you can measure and a signal a
> computer can actually learn. Read together, they show this is true for very
> few diseases — CDI is the clean case, CRC is the subtle-but-real case, and HIV
> is the trap.

**How the two figures connect, in one sentence:** Figure 2 is the *cause* (which
bacteria move, by how much, and whether cohorts agree — the purple I² strip);
Figure 3 is the *consequence* (does the whole community shift, and can a model
tell sick from healthy). Big + consistent in Fig 2 → strong, repeatable AUC in
Fig 3.

---

## CDI — the loud disease (lead with this one)

**Figure 2:** the *C. difficile* column is the brightest on the board. The
typical change is huge — median effect size **0.62**, with *Faecalibacterium*
crashing at **−2.18** (a beneficial fibre-fermenter, wiped out) and opportunists
like *Pyramidobacter* rising **+1.55**. That's because CDI is an acute infection
usually following antibiotics, which flatten most of the resident community.
Almost every genus moves.

**Figure 3:** exactly what you'd predict. The CDI cohorts show the **biggest
loss of diversity** anywhere in the dataset — patients carry about **10–12 fewer
genera** than controls (`cdi_schubert` −10, p ≈ 10⁻²⁰), Shannon drops with it,
and it's the **most predictable** disease: AUC **0.87** on a held-out
`cdi_schubert`, **0.82** on `edd_singh`.

**The point to make:** CDI has *high* study disagreement too (I² in the 80s), but
it still transfers, because the effect is so large it survives being inconsistent
in the details. Size beats noise here. This is the one disease where "a sick gut"
really is a whole-community collapse.

---

## CRC — the quiet but real disease

**Figure 2:** the colorectal-cancer column looks almost the opposite of CDI —
mostly **pale**, median effect only **0.13**. Most of the gut barely moves. But
look at the **few dark-red squares**: oral-associated bacteria that the tumour
surface favours — *Peptostreptococcus* (0.70), *Porphyromonas* (0.65),
*Parvimonas* (0.61). A handful of genera, strongly raised, against a quiet
background.

**Figure 3:** because the change is confined to a few bacteria, the
whole-community columns look unremarkable — diversity barely moves and even
disagrees between cohorts (`crc_baxter` and `crc_zeller` gain a few genera;
`crc_wang`, `crc_chen`, `crc_zackular` show essentially nothing). The general
model only reaches ~0.5–0.63. **But** a model *built for CRC* reaches **0.763** on
`crc_zackular` — 60 people from a cohort the original paper never touched and no
model here had seen — versus **0.653** for the general model.

**The point to make:** CRC is the mirror image of CDI. Not a collapse, but a
**specific, reproducible fingerprint** in a few oral bacteria. That's why the
diversity columns look flat while the signal is genuinely there — you just have
to look at the right genera, which is exactly what a specialist model does and a
one-size-fits-all model dilutes. This is real, transferable biology hiding in a
pale column.

---

## HIV — the trap (this is your most striking slide)

**Figure 2:** moderate colours, but the story is which genera **flip** —
*Prevotella*, *Alloprevotella*, *Catenibacterium* point one way in one cohort and
the other way in the next.

**Figure 3:** this is where it becomes undeniable. The two big HIV cohorts move
in **opposite directions, both significantly**: `hiv_lozupone` patients **gain**
~13 genera (p ≈ 10⁻⁴), `hiv_noguerajulian` patients **lose** ~11 (p ≈ 10⁻⁴).
Same disease, opposite diversity change, both real. The AUCs split to match —
0.71 on one cohort, below 0.5 on the other, and an HIV-specialist model inverts
to **below chance**.

**Why (the confounder):** the flipping genera aren't tracking the virus — they
track a gut **enterotype tied to diet and sexual-behaviour risk group**. Testing
it directly, among **HIV-negative people only**, *Bacteroides* differs by risk
group at effect size **−1.84** (p = 0.0001) — *larger than, and opposite to*, the
apparent HIV effect. Different HIV studies enrolled different proportions of
these lifestyle groups, so the "HIV signal" genuinely points in opposite
directions in different studies.

**The point to make:** HIV is the whole poster's thesis in one disease. Counting
significant results would have called some of these bacteria a "shared response."
Figure 3 shows the cohorts contradict; Figure 2's genus flips show why; and the
confounder test shows what's really driving it. **A signature is only real if the
studies agree — and here they don't.**

---

## The rest, briefly (know these in case you're asked)

- **IBD (inflammatory bowel disease):** a genuine but moderate signal — some loss
  of fermenters, modest diversity change, AUC around 0.66. Real, weaker than CDI.
- **Obesity:** the famous "obesity microbiome" is **weak** here — tiny effect
  sizes (~0.12), diversity barely moves, AUC ~0.52–0.64 across its four cohorts.
  A good example of a widely-claimed signature that's small when measured
  carefully.
- **NASH / liver:** small cohorts, moderate signals, not enough studies to pool
  confidently.
- **ASD (autism), Parkinson's, arthritis, T1D:** small cohorts and weak or
  inconsistent signals; included for breadth, not where the story lives.

**The unifying line for the rest:** most diseases sit between CRC and HIV —
enough of a signal to publish, not enough to transfer reliably. Only CDI clears
the bar comfortably.

---

## Why `t1d_mejialeon` has such a bad AUC (below chance, 0.318)

Three things stack up, and it's worth saying plainly rather than treating 0.318
as a meaningful "reverse signal":

1. **It's tiny and lopsided.** Only **29 people — 21 patients and just 8 healthy
   controls.** AUC is computed over patient–healthy pairs, so with 8 controls a
   handful of mis-ranked people swings the score wildly. The estimate is simply
   unstable.
2. **There's no real signal to find.** Its diversity difference is **−0.96
   genera, p = 0.84** — nothing. The other T1D cohort (`t1d_alkanani`) is
   *slightly positive* and also non-significant. The two T1D cohorts don't even
   agree on the *direction* of a change that neither can show exists.
3. **So the global model applies a rule that doesn't fit.** Trained mostly on
   other diseases plus `t1d_alkanani`, it ranks this cohort essentially at
   random, and on 29 people "random" landed at 0.32 rather than 0.50.

**The clean way to say it:** unlike HIV — where below-chance is *systematic*,
caused by a real confounder that reverses the signal — T1D `mejialeon` is
below-chance because of **small sample size on top of a genuinely weak, and
inconsistent, T1D signal.** It's noise, not an anti-signal. It's a good honest
example of why we report cohort-by-cohort instead of one headline number.

---

## Closing line (say this last)

> So the same data tells two stories depending on how you read it. Count
> significant results and you get 51 "shared" bacteria. Look at how big each
> change is and whether the studies agree — Figures 2 and 3 — and you find that
> only CDI is loud, CRC is real but subtle, HIV is a lifestyle confounder
> wearing a disease's name, and most of the rest is too small or too
> inconsistent to trust. Agreement between studies is the whole game.
