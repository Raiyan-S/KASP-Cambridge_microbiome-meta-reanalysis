n_genera=25
"""Change in abundance for every genus in every disease.

Genera are grouped by ecological role so the dysbiosis story is visible:
butyrate / SCFA producers (beneficial fermenters) are lost in disease,
while oral-associated / opportunistic taxa are gained. The classification
is indicative and uses only the two groups that are well established in the
literature; everything else is left uncoloured.
"""

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.stats.meta_analysis import effectsize_smd
import matplotlib.colors as mcolors
from matplotlib.gridspec import GridSpec



# --------------------------------------------------------------------------
# Paths -- works whether run from the project root or from src/
# --------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == 'src' else HERE
RESULTS = ROOT / 'results'
FIGDIR = ROOT / 'figures'
FIGDIR.mkdir(exist_ok=True)

# --------------------------------------------------------------------------
# One consistent visual language across every figure.
# AGREE and DISAGREE mean the same thing in all four -- never reuse them
# for anything else on the poster.
# --------------------------------------------------------------------------
AGREE = '#1b7f5f'      # studies agree / result holds
DISAGREE = '#c0392b'   # studies disagree / result is fragile
NEUTRAL = '#2a6f97'    # teal-blue: the neutral/reference series
LIGHT = '#bcdcf0'      # pale blue connector lines
ACCENT = '#e8a33d'     # amber: middling values




# When the figure is going onto the poster, its own title is suppressed: the
# poster prints that sentence outside the image at 26pt, and a title baked into
# the image would both duplicate it and shrink below the 20pt floor once the
# figure is scaled into a column.
#     POSTER_MODE=1 python poster_figures.py
POSTER_MODE = os.environ.get('POSTER_MODE') == '1'

# A figure drawn at 9 in and printed 14.6 in wide magnifies its text by 1.6x.
# That is still short of the poster's 20 pt floor for the smaller labels, so
# in poster mode every font is scaled up and the figures are given a wider
# aspect ratio -- a tall figure cannot be placed at full column width.
FS = 1.45 if POSTER_MODE else 1.0


def fs(pt):
    return pt * FS


def figsize(normal, poster):
    return poster if POSTER_MODE else normal


plt.rcParams.update({
    'font.size': fs(13),
    'axes.titlesize': fs(17),
    'axes.labelsize': fs(14),
    'xtick.labelsize': fs(12),
    'ytick.labelsize': fs(12),
    'legend.fontsize': fs(14),
    'axes.spines.top': False,
    'axes.spines.right': False,
    'figure.dpi': 110,
})


# Applied only to the two figures that plot points on an otherwise empty
# field (held-out validation and the CRC/HIV mechanism). It is deliberately
# NOT used on the per-dataset panel: that figure already separates its rows
# with alternating bands, and a tinted panel behind them drops the contrast
# to almost nothing. Tick labels stay black -- greying them costs legibility
# at poster distance for no visual gain.
PANEL_RC = {
    'axes.facecolor': '#eef1f4',
    'axes.edgecolor': 'none',
    'axes.axisbelow': True,
    'grid.color': 'white',
    'grid.linewidth': 1.6 * FS,
}


def panel_grid(ax, axis='both'):
    """White gridlines on the tinted panel; alpha would wash them out."""
    ax.grid(axis=axis, color='white', linewidth=1.6 * FS, alpha=1.0, zorder=0)
    for sp in ax.spines.values():
        sp.set_visible(False)


def suptitle(fig, *args, **kwargs):
    if not POSTER_MODE:
        fig.suptitle(*args, **kwargs)


def panel_note(fig, *args, **kwargs):
    """Small note under a figure title -- also redundant on the poster."""
    if not POSTER_MODE:
        fig.text(*args, **kwargs)


def save(fig, name, transparent=False):
    for ext in ('pdf', 'png'):
        fig.savefig(FIGDIR / f'{name}.{ext}', bbox_inches='tight', dpi=300,
                    transparent=transparent)
    plt.close(fig)
    print(f'  wrote figures/{name}.pdf and .png')


def load_effects():
    """Per (study, genus) Hedges' g, rebuilt from the cached moments."""
    E = pd.read_parquet(RESULTS / 'effect_moments.parquet')
    g, v = effectsize_smd(E.m_case.values, E.sd_case.values, E.n_case.values,
                          E.m_ctrl.values, E.sd_ctrl.values, E.n_ctrl.values)
    E['g'], E['var_g'] = g, v
    return E[np.isfinite(E.g) & (E.var_g > 0)].copy()



# --- functional groups, conservatively assigned ----------------------
# SCFA / butyrate producers: the beneficial fermenters that dominate a
# healthy adult gut. Oral / opportunistic: taxa that normally live in the
# mouth or act as pathobionts, whose appearance in the gut tracks disease
# (the classic colorectal-cancer signature).
SCFA = {
    'Faecalibacterium',
    'Oscillibacter',
    'Clostridium_IV',
    'Lachnospiracea_incertae_sedis',
    'Ruminococcus',
    'Butyricicoccus',
    'Anaerostipes',
    'Coprococcus',
    'Roseburia',
    'Dorea',
    'Gemmiger',
    'Ruminococcus2',
    'Flavonifractor',
}
ORAL = {
    'Enterococcus',
    'Fusobacterium',
    'Haemophilus',
    'Veillonella',
    'Streptococcus',
}

GROUP_COL = {'scfa': '#1b7f5f', 'oral': '#c0392b', 'other': '#c9d2da'}
GROUP_NAME = {
    'scfa': 'SCFA-associated fermenter',
    'oral': 'Oral / opportunistic taxon',
    'other': 'Other gut-associated taxon'
}

def group_of(g):
    return 'scfa' if g in SCFA else 'oral' if g in ORAL else 'other'

W = pd.read_csv(RESULTS / 'meta_within_disease.tsv', sep='\t')
W['short'] = W.genus.str.split('g__').str[-1]

# which genera each method flags, so the overlap can be marked
comp = pd.read_csv(RESULTS / 'method_comparison.tsv', sep='\t', index_col=0)
counted = {
    str(g).split('g__')[-1]
    for g in comp[comp['counting'].notna()].index
}
across = pd.read_csv(RESULTS / 'meta_across_diseases.tsv', sep='\t')
across['short'] = across.genus.str.split('g__').str[-1]
pooled_sig = set(across[across.q < 0.05].short)               # effect-size pooling
both_methods = counted & pooled_sig

eff = W.pivot_table(index='short', columns='disease', values='pooled_g')
qv = W.pivot_table(index='short', columns='disease', values='q')

keep = eff.notna().sum(axis=1) >= eff.shape[1] - 1
eff, qv = eff[keep], qv[keep]

# pick the strongest-moving genera, then order them by group so the blocks
# read top-to-bottom: beneficial fermenters, other commensals, oral taxa
picked = eff.abs().mean(axis=1).sort_values().tail(n_genera).index
grp_rank = {'scfa': 0, 'other': 1, 'oral': 2}
rows = sorted(picked, key=lambda g: (grp_rank[group_of(g)],
                                        -np.nanmean(np.abs(eff.loc[g]))))
eff, qv = eff.loc[rows], qv.loc[rows]

DIS = {'cdi': 'C. difficile', 'crc': 'colorectal\ncancer',
        'hiv': 'HIV', 'ib d': 'IBD', 'ib': 'IBD', 'ob': 'obesity'}
DIS['ibd'] = 'IBD'
cols = [c for c in ['cdi', 'ibd', 'crc', 'hiv', 'ob'] if c in eff.columns]
eff, qv = eff[cols], qv[cols]

fig = plt.figure(figsize=figsize((12.5, 8.0), (13.4, 8.6)))

# Layout:
#   Role/genus names | disease heatmap | colour meter
gs = GridSpec(
    1, 3,
    width_ratios=[0.30, len(cols), 0.30],
    wspace=0.05,
    figure=fig
)

axg = fig.add_subplot(gs[0])
ax = fig.add_subplot(gs[1])
cax = fig.add_subplot(gs[2])

pos = cax.get_position()
cax.set_position([pos.x0 + 0.015, pos.y0, pos.width, pos.height])


# --------------------------------------------------------------------------
# Heatmap
# --------------------------------------------------------------------------

lim = float(np.nanpercentile(np.abs(eff.values), 95))

cmap = mcolors.LinearSegmentedColormap.from_list(
    'eff',
    ['#2166ac', '#77b0d6', '#f2f4f6', '#e08a7a', '#b2182b']
)

im = ax.imshow(
    np.clip(eff.values, -lim, lim),
    cmap=cmap,
    vmin=-lim,
    vmax=lim,
    aspect='auto'
)


# Significance circles
for r in range(eff.shape[0]):
    for c in range(eff.shape[1]):

        if pd.notna(qv.values[r, c]) and qv.values[r, c] < 0.05:
            ax.plot(
                c, r,
                'o',
                mfc='none',
                mec='k',
                mew=fs(1.4),
                ms=fs(8),
                zorder=3
            )

        if pd.isna(eff.values[r, c]):
            ax.add_patch(
                plt.Rectangle(
                    (c - .5, r - .5),
                    1, 1,
                    facecolor='#e9edf1',
                    edgecolor='w'
                )
            )


# Disease labels
ax.set_xticks(range(len(cols)))
ax.set_xticklabels(
    [DIS.get(c, c) for c in cols],
    fontsize=fs(15)
)

ax.set_yticks([])

# Gridlines
ax.set_yticks(
    np.arange(-.5, len(rows)),
    minor=True
)

ax.set_xticks(
    np.arange(-.5, len(cols)),
    minor=True
)

ax.grid(
    which='minor',
    color='white',
    lw=fs(1.6)
)

ax.tick_params(which='minor', length=0)

ax.set_title(
    'Change in abundance, patients vs healthy',
    fontsize=fs(16),
    loc='left',
    pad=12
)


# --------------------------------------------------------------------------
# Functional-group strip + genus names
# --------------------------------------------------------------------------

gcolours = [
    GROUP_COL[group_of(g)]
    for g in rows
]

axg.imshow(
    [[0]] * len(rows),
    cmap='Greys',
    vmin=0,
    vmax=1,
    aspect='auto'
)

for r, c in enumerate(gcolours):
    axg.add_patch(
        plt.Rectangle(
            (-.5, r - .5),
            1, 1,
            facecolor=c,
            edgecolor='white',
            lw=fs(1.2)
        )
    )

axg.set_xlim(-.5, .5)
axg.set_ylim(len(rows) - .5, -.5)

axg.set_xticks([])
axg.set_yticks(range(len(rows)))

# Keep genus names slightly smaller
axg.set_yticklabels(
    [r.replace('_', ' ') for r in rows],
    fontsize=fs(12.5),
    style='italic'
)


# Bold genera identified by BOTH methods
for lab, name in zip(axg.get_yticklabels(), rows):
    if name in both_methods:
        lab.set_weight('bold')


# Role heading
axg.set_title(
    'Role',
    fontsize=fs(15),
    loc='center',
    pad=12
)


# --------------------------------------------------------------------------
# Colour meter
# --------------------------------------------------------------------------

cb = fig.colorbar(
    im,
    cax=cax,
    extend='both'
)

cb.ax.tick_params(
    labelsize=fs(14)
)

# Top of meter
cb.ax.text(
    0.5, 1.06,
    'Raised in patients',
    transform=cb.ax.transAxes,
    ha='center',
    va='bottom',
    fontsize=fs(14),
    color='#b2182b',
    weight='bold'
)

# Bottom of meter
cb.ax.text(
    0.5, -0.06,
    'Raised in healthy',
    transform=cb.ax.transAxes,
    ha='center',
    va='top',
    fontsize=fs(14),
    color='#2166ac',
    weight='bold'
)


# --------------------------------------------------------------------------
# Bottom legend
# --------------------------------------------------------------------------

from matplotlib.lines import Line2D

handles = [
    plt.Rectangle(
        (0, 0),
        1, 1,
        color=GROUP_COL[k]
    )
    for k in ('scfa', 'oral', 'other')
]

labels = [
    GROUP_NAME[k]
    for k in ('scfa', 'oral', 'other')
]

# Significant difference marker
handles.append(
    Line2D(
        [0], [0],
        marker='o',
        ls='',
        mfc='none',
        mec='k',
        mew=fs(1.4),
        ms=fs(9)
    )
)

labels.append(
    'differs at q < 0.05'
)

# Both-methods marker
handles.append(
    Line2D(
        [0], [0],
        marker='$\\mathbf{Aa}$',
        ls='',
        color='k',
        ms=fs(13)
    )
)

labels.append(
    'bold name = flagged by both methods'
)

ax.legend(
    handles,
    labels,
    frameon=False,
    fontsize=fs(14),
    loc='upper left',
    bbox_to_anchor=(-0.28, -0.17),
    ncol=4,
    handlelength=1.1,
    columnspacing=1.3,
    handletextpad=0.5
)


# --------------------------------------------------------------------------
# Remove spines
# --------------------------------------------------------------------------

for a in (ax, axg):
    for sp in a.spines.values():
        sp.set_visible(False)


# --------------------------------------------------------------------------
# Figure title
# --------------------------------------------------------------------------

suptitle(
    fig,
    'Top 25 genera by effect size across diseases',
    fontsize=fs(18),
    x=0.01,
    ha='left',
    y=1.0
)

fig.tight_layout()

save(
    fig,
    'fig10_effect_heatmap'
)