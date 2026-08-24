import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon
from statsmodels.stats.meta_analysis import effectsize_smd
from scipy.stats import mannwhitneyu
import config as C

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

E = load_effects()
E = E.copy()
E['short'] = E.genus.str.split('g__').str[-1]

crc = ['crc_baxter', 'crc_chen', 'crc_wang', 'crc_zeller']
hiv = ['hiv_dinh', 'hiv_lozupone', 'hiv_noguerajulian']
crc_g = ['Peptostreptococcus', 'Porphyromonas', 'Parvimonas', 'Escherichia/Shigella']
hiv_g = ['Prevotella', 'Alloprevotella', 'Catenibacterium', 'Dialister', 'Megasphaera']

pc = E[E.dataset.isin(crc)].pivot_table(index='short', columns='dataset', values='g')
ph = E[E.dataset.isin(hiv)].pivot_table(index='short', columns='dataset', values='g')

# Stacked vertically rather than side by side: a 2.8:1 panel is too wide
# for a poster column, and the comparison reads better one above the other.
rc = plt.rc_context(PANEL_RC)
rc.__enter__()
fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharex=True)
# one colour per study, so each dot says which cohort it came from -- the
# whole HIV point is that different cohorts land on opposite sides
STUDY_COL = {'crc_baxter': '#1b7f5f', 'crc_chen': '#4c9f70',
                'crc_wang': '#8bbf9f', 'crc_zeller': '#2a6f97',
                'hiv_dinh': '#e8a33d', 'hiv_lozupone': '#c0392b',
                'hiv_noguerajulian': '#6b4c9a'}
nice = lambda d: d.replace('_', ' ')

for ax, tab, genera, studies, title in [
        (axes[0], pc, crc_g, crc,
            'CRC — transfers' if POSTER_MODE
            else 'CRC  —  transfers'),
        (axes[1], ph, hiv_g, hiv,
            'HIV — fails' if POSTER_MODE
        else 'HIV  —  fails')]:

    rows = [g for g in genera if g in tab.index]
    for i, g in enumerate(rows):
        vals = tab.loc[g].dropna()
        # connector line green when all cohorts agree in direction, red when
        # they do not -- the dot colours then say which cohort is which
        same = np.sign(vals).nunique() == 1
        ax.plot([vals.min(), vals.max()], [i, i],
                color=(AGREE if same else DISAGREE), lw=3, alpha=0.35, zorder=1)
        for ds in vals.index:
            ax.scatter(vals[ds], i, s=120, zorder=3, color=STUDY_COL[ds],
                        edgecolor='white', linewidth=1.3)
    ax.axvline(0, color='k', lw=1.6)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows, fontsize=fs(16))
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel('Effect size' if POSTER_MODE else
                    'Effect size   (right = higher in patients)', fontsize=fs(16))
    ax.set_title(title, fontsize=fs(20), loc='left')
    handles = [plt.Line2D([0], [0], marker='o', ls='', mec='white', mew=1.2,
                      mfc=STUDY_COL[d], ms=fs(14), label=nice(d)) # <-- Increased ms
           for d in studies]
    if 'HIV' in title:
            # bbox_to_anchor=(x, y). 
            # x=1.0 puts it exactly at the right edge. Increase to 1.1 to push it outside.
            ax.legend(handles=handles, frameon=False, fontsize=fs(14),
                      loc='upper right', bbox_to_anchor=(1.5, 1), 
                      handletextpad=0.2, labelspacing=0.25)
    else:
            # Keeps the CRC legend where it normally is
            ax.legend(handles=handles, frameon=False, fontsize=fs(14),
                      loc='upper right', 
                      handletextpad=0.2, labelspacing=0.25)
    panel_grid(ax, axis='x')

fig.tight_layout()
save(fig, 'fig7_crc_vs_hiv_mechanism')