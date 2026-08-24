# Counting Studies Versus Combining Them

A re-analysis of Duvallet et al. (2017), *Meta-analysis of gut microbiome studies
identifies disease-specific and shared responses*, Nature Communications 8:1784.

The original pooled 28 case–control gut microbiome studies and reported 51 genera
as a shared cross-disease response, identified by counting how many studies found
each genus significant. This project reproduces that result exactly, then redoes
it two ways the original did not: pooling effect sizes with a measure of
between-study disagreement, and testing whether a classifier trained on some
cohorts works on a cohort it has never seen.

---

## The poster

![Counting studies vs. combining them — the conference poster](poster/poster.png)

The full-resolution poster is [`poster/Raiyan_Subedar_Poster.pdf`](poster/Raiyan_Subedar_Poster.pdf),
and the accompanying write-up is [`report/KAUST_lab_report.pdf`](report/KAUST_lab_report.pdf).

The poster makes one argument: whether a shared microbiome signature is real
depends on whether the studies behind it agree, and counting significant results
cannot tell you that. It reads left to right in six panels.

**Panels 1–2** set up the question and the method — the same 28 studies combined
two ways: counting significant hits gives 51 "shared" genera, while pooling
effect sizes with a measure of between-study disagreement (I²) gives 43,
overlapping the original 51 on only 21.

**Panel 3 (Figure 2)** shows the biology — illness broadly means losing
beneficial fermenters and gaining oral/opportunistic taxa, most strongly in
*C. difficile* — and the catch: the genera the original paper called "shared"
are the ones whose studies agree *least*.

**Panel 4 (Figure 3)** shows that disagreement directly, cohort by cohort. The
clearest case is HIV, where two studies of the same disease move in opposite
directions on whether diversity even rises or falls, both significantly.

**Panel 5 (Figure 4)** is the honest test of transfer: a colorectal-cancer
model reaches AUC 0.76 on 60 people from a cohort the original paper never
analysed and no model here had seen, while a general "sick vs healthy" model
manages 0.65 — real, transferable biology where it exists.

**Panel 6 (Figure 5)** explains why CRC transfers and HIV does not: CRC's genera
point the same way across every cohort, while HIV's reverse between cohorts —
the mark of a lifestyle confounder rather than the virus.

---

## Start here

```bash
git clone https://github.com/Raiyan-S/KASP-Cambridge_microbiome-meta-reanalysis.git
cd KASP-Cambridge_microbiome-meta-reanalysis
pip install -r requirements.txt
```

**Then download the raw data** (~3 GB, not stored in this repo) from MicrobiomeHD
on Zenodo and extract it into `data/raw/`. Full instructions are in
[`data/README.md`](data/README.md). Without the raw data the notebooks will run
up to the point that needs it and stop with a clear message.

```bash
jupyter lab src/00_MAIN_pipeline.ipynb
```

**`src/00_MAIN_pipeline.ipynb` runs the whole project end to end** — raw sequence
counts through to the finished A0 poster file. Roughly 20 minutes from scratch,
about a minute afterwards because every expensive step caches its output. Each
cell reports whether it computed or reused, and how to force a recompute.

Everything on the poster is produced by that notebook. Nothing else needs to be
run.

> **Note on what is and isn't in this repository.** To keep it lean, the raw
> data, the cached `data/interim/` tables, and the generated `figures/` and
> `results/` folders are **not** version-controlled — they are reproduced by the
> pipeline above. The original paper PDFs, the authors' unmodified
> `microbiomeHD-master` repository, and example posters are also excluded for
> size and copyright reasons. See `.gitignore` for the full list.

---

## Run with Docker

If you would rather not manage a Python environment, a `Dockerfile` and
`docker-compose.yml` provide the pinned environment ready to run.

```bash
# 1. download the raw data into ./data/raw  (see data/README.md)
# 2. build the image and start Jupyter Lab
docker compose up --build
# 3. open the link it prints, or go to:
#    http://localhost:8888/lab
```

The whole project directory is mounted into the container, so the data you
downloaded on the host is visible inside it, and everything the pipeline
generates (`figures/`, `results/`, `data/interim/`) is written straight back to
your host. Edits to the code take effect without rebuilding.

Without Compose:

```bash
docker build -t microbiome-meta-reanalysis .
docker run --rm -p 8888:8888 -v "$(pwd)":/project microbiome-meta-reanalysis
```

The image contains only the environment and code (~1 GB); the raw data is never
copied into it. Jupyter runs with authentication disabled for convenient local
use — do not publish that port to an untrusted network.

---

## What is where

Items marked *(not in repo)* are reproduced by the pipeline or downloaded
separately — see the note above and `.gitignore`.

```
├── src/
│   ├── 00_MAIN_pipeline.ipynb    the whole project, start to finish
│   ├── config.py               THE dataset list and model settings
│   ├── poster_figures.py       every figure definition (a module, not a notebook)
│   ├── heatmap.py, crc_vs_hiv.py   standalone working copies of two figures
│   └── notebooks/              the detailed working, one notebook per phase
│
├── poster/
│   ├── build_poster.py         assembles the A0 PowerPoint
│   ├── metagenomics_poster.pptx    the editable poster
│   ├── Raiyan_Subedar_Poster.pdf   the final poster (print-ready)
│   └── assets/                 funder logos, tool logos, the KAUST template
│
├── data/
│   ├── README.md               how to obtain the raw data
│   ├── raw/                    MicrobiomeHD studies as downloaded  (not in repo)
│   ├── interim/                cached genus-level tables            (not in repo)
│   └── not_used_raw(...)/      the held-out validation cohorts      (not in repo)
│
├── figures/                    generated figures                    (not in repo)
├── results/                    generated tables (TSV/parquet)       (not in repo)
├── docs/                       written material (see below)
├── report/
│   ├── KAUST_lab_report.pdf     the compiled report
│   └── KAUST_lab_report/        its LaTeX source
├── reference/                  paper, supplement, course notes       (not in repo)
└── microbiomeHD-master(original)/   the authors' own repository      (not in repo)
```

### `src/config.py` — read this before changing anything

Every dataset exclusion and model setting lives in one file, and everything else
imports it.

That file exists because of a mistake worth recording. Earlier, three separate
analyses each kept their own list of datasets and the lists had quietly drifted
apart. Two figures ended up reporting different AUCs for the same disease. The
analyses were not wrong — they were answering slightly different questions on
slightly different data, which is harder to notice and worse.

**Nothing should hard-code a dataset list, a random seed, or a forest size.**
`results/RUN_CONFIG.txt` records exactly what was used on the last run.

---

## The five poster figures

| Poster | File | What it shows |
|---|---|---|
| Figure 1 | `fig11_schematic.png` | The same 28 studies, combined two ways |
| Figure 2 | `fig10_effect_heatmap.png` | Effect size per genus per disease, with I² |
| Figure 3 | `fig12_dataset_panel.png` | Richness, Shannon and AUC per dataset |
| Figure 4 | `fig5_heldout_validation.png` | Sixty people neither model has seen |
| Figure 5 | `fig7_crc_vs_hiv_mechanism.png` | Real biology versus a confounder |

The other figures in `figures/` are generated by the same script but are not on
the poster. `fig1`, `fig2`, `fig4`, `fig6`, `fig8` and `fig9` were either
superseded or kept for the report. They still build, and notebook 13 walks
through each one.

Figures are drawn twice from the same code. `POSTER_MODE=1` scales the fonts up
and suppresses each figure's own title, because a figure drawn at 10 inches and
printed 14.6 inches wide on A0 would otherwise render its labels below the 20 pt
floor, and the poster prints that title outside the image at 30 pt.

```bash
POSTER_MODE=1 python src/poster_figures.py    # poster versions
python src/poster_figures.py                  # report versions, titles included
```

---

## `src/notebooks/` — the detailed working

`00_MAIN_pipeline.ipynb` is the condensed path to the poster. These are the
per-phase notebooks, with the explanation and the intermediate checks that the
master notebook skips over. Several contain analyses that are **not** in the
master notebook at all.

| | Notebook | Also contains |
|---|---|---|
| 01 | `understand_paper_method` | how the original code actually works |
| 02 | `reproduce_original_study` | the full per-dataset reproduction |
| 03 | `reproduce_counting_and_stouffer` | Stouffer's method, and a bug in the published script |
| 04 | `meta_analysis` | estimator comparison, sensitivity analyses |
| 05 | `classification` | within-study models, the published AUC check |
| 06 | `global_model` | the train/test leak in the published pipeline |
| 07 | `leave_one_disease_out` | attempts to improve the general model, including the failures |
| 08 | `feature_importance` | which genera each model uses, and how little the algorithms agree |
| 09 | `representation` | relative abundance versus CLR |
| 10 | `hiv_confounder` | **the MSM confounder result** — not in the master notebook |
| 11 | `alpha_diversity` | richness and Shannon across all 32 datasets |
| 12 | `regenerate_all_results` | rebuilds every file in `results/` from `config.py` |
| 13 | `figures` | every figure rendered, with the reasoning and the corrections behind each |

They expect to be run from `src/notebooks/`.

**Run notebook 12 after changing `config.py`.** It rebuilds every classification
result from that one configuration and records what it used in
`results/RUN_CONFIG.txt`. Without it, the tables in `results/` silently stop
matching the settings that are supposed to have produced them.

### Why `poster_figures.py` is a module and not a notebook

Because three things import it: `00_MAIN_pipeline.ipynb`, `poster/build_poster.py`,
and notebook 13. A notebook cannot be imported, so turning it into one would mean
each of those keeping its own copy of the figure code — which is precisely the
failure that made `config.py` necessary, only harder to spot, because two copies
of a plotting function produce two figures that *look* right.

Notebook 13 walks through every figure with the reasoning behind it and renders
them, so there is a notebook to read and run. It calls the module rather than
restating it.

---

## Documentation

| File | For |
|---|---|
| `docs/EXPLAINER.md` | the whole project explained from scratch |
| `docs/SPEC.md` | every methodological decision and why |
| `docs/Metagenomics.md` | the original project proposal |

---

## What it found

**The reproduction holds.** 29 of 30 comparisons match the published q-values to
1e-6. The exception differs in the third decimal on two non-significant genera,
traceable to a change in scipy's Kruskal–Wallis tie correction since 2017. No
genus changes direction, and none crosses q = 0.05.

**The shared cross-disease response is not robust.** Pooling effect sizes gives
43 genera rather than 51 — but the count is not the point. Median I² among the
paper's 51 is **84%**, against 68% for every other genus. The genera singled out
as a shared response are the ones whose underlying studies agree *least*, which
follows from the selection rule itself: a genus qualifies by reaching
significance in two different diseases, and that is easiest when results are
inconsistent.

**A general classifier exists but is weak.** Mean AUC 0.599 across held-out
datasets. Removing an entire disease from training changes it by −0.017
(p = 0.46), so it was never using disease-specific information — and neither
feature selection nor a different algorithm improves it. The ceiling is in the
data.

**Where real disease-specific biology exists, a specialist finds it.** The
colorectal cancer model reaches 0.763 on 60 people from a cohort the original
paper never analysed; the general model manages 0.653 on the same people.

**Where the label is confounded, specialising hurts.** HIV specialists score
below chance on held-out cohorts. Among HIV-negative participants alone,
*Bacteroides* differs by risk group at g = −1.84 (p = 0.0001) — larger than the
apparent HIV effect, and in the opposite direction.

> Whether a microbiome signature is real depends on whether the studies behind
> it agree — and you cannot tell that by counting how many found something
> significant.

## Limitations

- I² is computed on CLR-transformed data; a full sensitivity analysis against
  relative abundance was not completed.
- The held-out cohorts share the same bioinformatics pipeline, so transfer to a
  different laboratory is untested.
- Six of the eleven diseases have fewer than three cohorts and cannot be pooled.
- Zeros are handled with a simple pseudocount before the CLR transform.

---

## Citation

This is a re-analysis of, and depends on the data from:

> Duvallet, C., Gibbons, S.M., Gurry, T., Irizarry, R.A. & Alm, E.J. (2017).
> Meta-analysis of gut microbiome studies identifies disease-specific and shared
> responses. *Nature Communications* **8**, 1784.
> https://doi.org/10.1038/s41467-017-01973-8

Raw data: MicrobiomeHD, Zenodo DOI [10.5281/zenodo.840333](https://doi.org/10.5281/zenodo.840333).

## Licence

Code and written material are released under the MIT Licence (see `LICENSE`).
Third-party data and the original publication remain under their own terms.
