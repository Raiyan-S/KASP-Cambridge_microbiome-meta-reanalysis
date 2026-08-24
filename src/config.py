"""Canonical configuration for every classification analysis in this project.

Every notebook and script that trains a healthy-vs-sick model imports from here,
so that any two numbers in the report are computed on the same data.

Before this file existed, three parts of the project used three slightly different
dataset lists, and the resulting AUCs were not comparable with each other. That is
the reason this module exists.

Nothing here affects the reproduction (Phases 1-3) or the meta-analysis (Phase 4).
Those legitimately use all 30 case/control comparisons, because their question is
"what did the original paper find", not "can a model tell sick from healthy".
"""

# ---------------------------------------------------------------------------
# Exclusions, with the reason for each
# ---------------------------------------------------------------------------

# Controls are labelled nonIBD rather than H. A healthy-vs-sick model has no
# healthy group in these studies, so they cannot contribute.
NO_HEALTHY_CONTROLS = ['ibd_papa', 'ibd_gevers']

# Only 4 control samples. An AUC computed against four people carries no
# information and reached 1.000 in early runs. The paper's supplementary text
# excludes this dataset for the same reason; its published code excludes
# cdi_vincent instead, which has 25 controls. We follow the text.
TOO_FEW_CONTROLS = ['cdi_youngster']

# Each of these shares control samples with another dataset:
#   noncdi_schubert shares 154 controls with cdi_schubert
#   ob_zhu          shares  16 controls with nash_zhu
# Holding one out leaves its controls in the training set via its twin, so the
# model is tested on people it trained on. We keep the larger member of each pair.
DUPLICATED_CONTROLS = ['noncdi_schubert', 'ob_zhu']

# Present in MicrobiomeHD but never analysed by the paper. Processed by the same
# pipeline, so the genus names line up, but no model here ever trains on them.
# Reserved as a validation set.
HELD_OUT = ['crc_zackular', 'ob_jumpertz', 'ob_escobar']

EXCLUDED = NO_HEALTHY_CONTROLS + TOO_FEW_CONTROLS + DUPLICATED_CONTROLS

# ---------------------------------------------------------------------------
# Feature construction
# ---------------------------------------------------------------------------

# A genus is kept if it was detected in at least this fraction of training
# datasets. The alternatives are both worse:
#   intersection  -> only 9 genera survive across all studies
#   union + zeros -> ~291 genera, but a zero can mean "not measured here" rather
#                    than "absent", which lets a model identify the study of origin
MIN_DATASET_PREVALENCE = 0.80

# ---------------------------------------------------------------------------
# Model settings
# ---------------------------------------------------------------------------

SEED = 12345
N_TREES = 300
N_BOOTSTRAP = 2000

# ---------------------------------------------------------------------------
# Labels and naming
# ---------------------------------------------------------------------------

CONTROL_LABELS = ['H', 'nonIBD']
CASE_LABELS = ['ASD', 'CD', 'CDI', 'nonCDI', 'CIRR', 'CRC', 'EDD', 'HIV',
               'MHE', 'NASH', 'OB', 'PAR', 'PSA', 'RA', 'T1D', 'T2D', 'UC']

# edd_singh is a C. difficile study named for enteric diarrhoeal disease;
# noncdi_schubert is the second comparison built from the Schubert cohort.
DISEASE_REMAP = {'edd_singh': 'cdi_singh', 'noncdi_schubert': 'cdi_schubert2'}

DISEASE_NAMES = {
    'art': 'arthritis', 'asd': 'autism', 'cdi': 'C. difficile infection',
    'crc': 'colorectal cancer', 'hiv': 'HIV', 'ibd': 'inflammatory bowel disease',
    'liv': 'liver disease', 'nash': 'fatty liver (NASH)', 'ob': 'obesity',
    'par': "Parkinson's", 't1d': 'type 1 diabetes',
}


def disease_of(dataset):
    """Map a dataset name to its disease code."""
    return DISEASE_REMAP.get(dataset, dataset).split('_')[0]


def training_datasets(all_datasets):
    """The canonical training set: everything except the exclusions and held-outs."""
    return sorted(d for d in all_datasets
                  if d not in EXCLUDED and d not in HELD_OUT)


def describe():
    lines = ['Canonical classification configuration', '=' * 38]
    for label, items in [('no healthy controls', NO_HEALTHY_CONTROLS),
                         ('too few controls', TOO_FEW_CONTROLS),
                         ('duplicated controls', DUPLICATED_CONTROLS),
                         ('held out for validation', HELD_OUT)]:
        lines.append(f'{label:26s} {", ".join(items)}')
    lines.append(f'{"genus prevalence rule":26s} present in >= '
                 f'{MIN_DATASET_PREVALENCE:.0%} of training datasets')
    lines.append(f'{"random seed":26s} {SEED}')
    return '\n'.join(lines)


if __name__ == '__main__':
    print(describe())
