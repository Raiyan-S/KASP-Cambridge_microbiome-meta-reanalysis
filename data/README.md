# Data

The raw sequence data is **not** stored in this repository — it is large
(~3 GB) and belongs to the original authors. This folder is created empty; the
pipeline populates `interim/` automatically once `raw/` is in place.

```
data/
├── raw/                        MicrobiomeHD studies, as downloaded (you provide)
├── interim/                    cached genus-level tables (generated, git-ignored)
└── not_used_raw(for_reanalysis)/   held-out validation cohorts (you provide)
```

## How to obtain the raw data

The 16S OTU tables come from **MicrobiomeHD** (Duvallet et al. 2017), hosted on
Zenodo:

> MicrobiomeHD raw data — DOI [10.5281/zenodo.840333](https://doi.org/10.5281/zenodo.840333)

Download the per-study `*_results.tar.gz` archives and extract them into
`data/raw/`, so each study is its own `<study>_results/` folder. This project's
analysis set is the 28 studies listed in `src/config.py`; the exact folder
names expected are the 28 under `data/raw/` plus the reserved validation
cohorts under `data/not_used_raw(for_reanalysis)/`
(`crc_zackular_results`, `ob_jumpertz_results`, `ob_escobar_results`).

Each `<study>_results/` folder must contain the RDP-assigned OTU table and the
matching metadata file, exactly as packaged on Zenodo. Nothing needs renaming.

## Regenerating everything downstream

Once `raw/` is populated:

```bash
jupyter lab ../src/00_MAIN_pipeline.ipynb   # runs the whole project end to end
```

or, to rebuild only the intermediate tables and results:

```bash
cd ../src/notebooks && jupyter nbconvert --execute --to notebook --inplace \
  12_regenerate_all_results.ipynb 13_figures.ipynb
```

The first run takes ~20 minutes; afterwards every expensive step reads its
cache in `interim/`.
