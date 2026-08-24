# Walking the whole poster — a session script

A single narrative you can walk a visitor through in about three to five minutes,
left column to right. It's written to be said out loud, with transitions between
sections so it flows as one story rather than eight boxes. Numbers are the ones on
the poster; the disease detail leans on CDI, CRC and HIV.

---

## The one-sentence hook (say this first, before any figure)

> There's a famous 2017 paper that pooled 28 gut-microbiome studies and found 51
> bacteria that supposedly change in *every* disease — a shared "sick gut"
> signature. I reproduced it exactly, then re-analysed the same data a better way,
> and the shared signature mostly falls apart. The reason it falls apart is the
> whole point of the poster: **counting how many studies found something can't
> tell you whether those studies actually agreed.**

That's the entire poster in thirty seconds. Everything else is evidence for it.

---

## Introduction (top-left) — set up the question

Gut bacteria shift when we get ill. The interesting question isn't "does the gut
change in disease" — it's whether the **same** bacteria change in **every**
disease, which would mean a general signature of illness rather than something
specific to each condition.

Duvallet and colleagues in 2017 said yes: **51 genera**, found by **counting** how
many studies reported each one as statistically significant. My problem with that
method: being "significant" depends on how many people were in the study, and it
says nothing about **how big** the change was or **whether the studies agreed**.
So I set out to re-ask the question using the size of each change and the
agreement between studies.

**Transition:** *"Here's exactly what I mean by two ways of combining the same
data —"* (point to Figure 1).

---

## Figure 1, the schematic (the spine of the poster)

Same 28 studies — 30 case–control comparisons, 11 diseases, about 4,000 people —
sent down two paths.

- **Path 1 (the original):** count how many studies call each genus significant. A
  genus that's significant in **two different diseases** becomes part of the
  "shared response." That gives **51 genera**.
- **Path 2 (mine):** pool the actual **effect sizes** with a proper meta-analysis,
  and also measure **I²** — how much the studies **disagree**. That gives **43
  genera**, and only **21** overlap with the original 51.

Same data, two methods, two answers — and the second method reports something the
first one *can't*: how much the studies contradict each other.

**Transition:** *"Before you trust a re-analysis, you have to trust the pipeline,
so —"* (point to Methods).

---

## Methods pipeline + glossary (bottom-left) — earn credibility fast

Four steps: get the MicrobiomeHD data and collapse to genus; normalise with a
centred log-ratio so one bug rising doesn't force the others to look like they
fall; run the statistics **two ways** — reproduce the original counting, and pool
effect sizes with heterogeneity; then a machine-learning test of whether any of
this transfers to a new cohort.

The line to land: **"I reproduced the original exactly — 29 of 30 comparisons
match the published numbers to six decimal places — so where my conclusions differ,
it's the *method* talking, not a different pipeline."** That sentence is what makes
everything on the right-hand side credible. The glossary box is just there so
nobody has to ask what I² or Hedges' g means.

**Transition:** *"So what happens when you combine the studies properly? Start
here —"* (move to Figure 2, top of the middle column).

---

## Figure 2, the heatmap — which bacteria, how big, and do studies agree

Each row is a genus, each column a disease. Colour is the change in patients —
**red = raised in patients, blue = raised in healthy** — and the purple strip on
the right is **I², the study disagreement.**

Two things to point out:

1. **The biology.** The beneficial fibre-fermenters (Faecalibacterium, Roseburia)
   are **blue** — lost in illness — and oral/opportunistic bugs (Fusobacterium,
   Veillonella) are **red** — gained. So "a sick gut" broadly means losing good
   fermenters and gaining oral bacteria. Bold names are the genera both methods
   agree on — those you can trust more.
2. **The catch.** The genera the original paper singled out as "shared" have a
   **median I² of 84%**, versus 68% for everything else. In plain words: **the
   bacteria it called a shared signature are exactly the ones its studies agree on
   least.** That's not bad luck — it's built into counting: a genus reaches
   significance in two different diseases most easily when the results are all over
   the place.

And notice CDI is the **brightest** column while CRC is **pale** — because CDI's
typical effect is **0.62** and CRC's is only **0.13**. CDI is an antibiotic-driven
wipeout of the whole community; CRC only moves a few specific oral bacteria
(Peptostreptococcus, Porphyromonas, Parvimonas). Same colour scale, very different
biology.

**Transition:** *"That's per-genus. Now watch it per-cohort —"* (drop to Figure 3).

---

## Figure 3, the per-dataset panel — where the studies visibly disagree

Each row is one cohort, read across three columns: **diversity change (how many
kinds of bacteria), Shannon (evenness), and AUC (how predictable).**

- **CDI** shows the biggest diversity loss anywhere — about 10–12 fewer genera in
  patients — and the best predictability. When the whole community collapses, it's
  easy to detect.
- **HIV is the showstopper:** two cohorts move in **opposite directions, both
  significantly** — one gains ~13 genera, the other loses ~11. Same disease,
  opposite result. That single row pair is the clearest picture of why "counting
  significant studies" is dangerous.
- The three columns don't always agree within a row, and that's expected — number
  of bacteria, evenness, and predictability are three different things.

**Transition:** *"So can a computer actually use any of this? Two questions —
does it transfer, and is the HIV contradiction real biology or an artefact."*
(cross to the right column).

---

## Key findings box (top-right) — the take-home, before the last two figures

Four lines, in biology-first order:

1. **Illness = losing fermenters, gaining oral bacteria** — strongest in CDI.
2. **Colorectal cancer has a real, transferable signature** — the oral bugs.
3. **HIV's "signature" is a lifestyle confounder, not the virus.**
4. **A shared signature is only real if the studies agree** — and counting can't
   tell you that.

Then use Figures 4 and 5 as the proof for lines 2 and 3.

---

## Figure 4, held-out validation — the honest test of transfer

I trained models and tested them on **60 people from a colorectal-cancer cohort
the original paper never analysed and no model here had seen.** Each dot is a
person; the y-axis is the model's guessed risk, 0 to 1.

Two models: a **general** "sick vs healthy" model reaches **0.653**, but a model
**built specifically for CRC** reaches **0.763**. So the CRC signal is real and it
**transfers to a brand-new cohort** — but you have to look at the right bacteria; a
one-size model dilutes it. The clouds overlap a lot, which is honest: this is a
**population-level signal, not a diagnostic test.**

Worth saying: a *general* cross-cohort model across all diseases only averages
**0.599**, and removing an entire disease from training barely changes it
(**−0.017**) — meaning it was never really using disease-specific biology. The
ceiling is in the data, not the algorithm.

**Transition:** *"And when transfer fails completely — HIV — here's why."*

---

## Figure 5, CRC vs HIV mechanism — real biology versus a confounder

Each dot is one study's effect size for a key bacterium; left panel CRC, right
panel HIV.

- **CRC (left):** every cohort's dots land on the **same side** — different labs,
  kits and sequencers, same direction. Real biology survives that, which is why the
  CRC model transferred.
- **HIV (right):** the dots straddle **both sides** — the cohorts disagree on
  direction, so a model trained on some cohorts learns a rule that **reverses** on
  the next and scores below chance.

**Why HIV flips:** the culprit genera — Prevotella and its partners — track a gut
type tied to **diet and lifestyle risk group**, not the virus. Testing it
directly, among **HIV-negative people only**, *Bacteroides* differs by risk group
at effect size **−1.84 (p = 0.0001)** — bigger than, and opposite to, the apparent
HIV effect. Different HIV studies enrolled different mixes of these groups, so the
"HIV signal" genuinely points in opposite directions in different studies. **The
models were detecting lifestyle, not HIV.**

---

## Closing (say this as they step back)

> So the same 28 studies tell two different stories. Count significant results and
> you get 51 shared bacteria and a tidy headline. Measure how big each change is
> and whether the studies agree, and you find only **CDI** is genuinely loud,
> **CRC** is real but subtle and specific, **HIV** is a lifestyle confounder
> wearing a disease's name, and most of the rest is too small or too inconsistent
> to trust. I didn't prove the paper wrong — its numbers reproduce exactly. I'm
> showing that for a claim about a *shared* response, **whether the studies agree
> is the entire question, and counting can't answer it.**

---

## If they ask about the other diseases

- **IBD:** real but moderate — some fermenter loss, AUC ~0.66.
- **Obesity:** the famous "obesity microbiome" is **weak** here — tiny effects,
  diversity barely moves, AUC ~0.52–0.64 across four cohorts.
- **T1D, ASD, Parkinson's, NASH, liver, arthritis:** small cohorts, weak or
  inconsistent signals — included for breadth, not where the story is.
- **`t1d_mejialeon`'s below-chance AUC (0.318):** only 29 people with **8 healthy
  controls** and **no real signal** (p = 0.84), so that's small-sample noise — not
  a meaningful reverse signal like HIV's.

## Three numbers to know cold

- **51 vs 43, overlap 21** — the two methods' gene lists.
- **I² 84% vs 68%** — shared genera disagree *more*, not less.
- **CRC specialist 0.763 vs general 0.653** on an unseen cohort — real, transferable,
  but needs the right model.
