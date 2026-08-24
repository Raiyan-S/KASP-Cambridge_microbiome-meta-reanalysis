"""
Poster figures.

Generates three figures sized and styled for a printed poster (large fonts,
vector output). Run from the project root or from src/:

    python src/poster_figures.py

Writes PDF (vector, for printing) and PNG (300 dpi, for slides) into figures/.

Figures
-------
1. concept_vote_vs_pool   why counting votes loses information
2. shared_genera_i2       the paper's 51 shared genera, ranked by how much
                          their underlying studies disagree
3. hiv_inversion          two HIV cohorts whose effect sizes point opposite ways
4. disease_agreement      pairwise study agreement, one panel per disease
"""

import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon
from statsmodels.stats.meta_analysis import effectsize_smd

import config as _C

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


# ==========================================================================
# FIGURE 1 -- the concept
# ==========================================================================

def fig_concept(E=None):
    """Bilophila: found by pooling, invisible to vote counting.

    17 studies -- the three datasets whose controls are 'nonIBD' rather than
    healthy are excluded from cross-disease pooling, so they are excluded here
    too and the picture matches the number.
    """
    if E is None:
        E = load_effects()
    GENUS = 'Bilophila'
    EXCLUDE = ['ibd_papa', 'ibd_gevers', 'hiv_lozupone']
    row = [g for g in E.genus.unique() if g.endswith('g__' + GENUS)][0]
    d = E[(E.genus == row) & (~E.dataset.isin(EXCLUDE))].copy()
    d['lo'] = d.g - 1.96 * np.sqrt(d.var_g)
    d['hi'] = d.g + 1.96 * np.sqrt(d.var_g)
    d['w'] = 1 / d.var_g
    d = d.sort_values('g')

    pooled = (d.g * d.w).sum() / d.w.sum()
    pse = np.sqrt(1 / d.w.sum())
    plo, phi = pooled - 1.96 * pse, pooled + 1.96 * pse

    fig, ax = plt.subplots(figsize=figsize((10, 7.6), (13.6, 6.6)))
    ypos = np.arange(len(d))[::-1] + 1.0

    for (_, r), yv in zip(d.iterrows(), ypos):
        # capped interval, like a standard error bar
        ax.plot([r.lo, r.hi], [yv, yv], color=NEUTRAL, lw=1.7, zorder=2, alpha=0.9)
        for x in (r.lo, r.hi):
            ax.plot([x, x], [yv - 0.22, yv + 0.22], color=NEUTRAL, lw=1.7, zorder=2)
        ax.plot(r.g, yv, 'o', color=NEUTRAL, zorder=3,
                ms=5 + 9 * (r.w / d.w.max()) ** 0.5)

    ax.add_patch(Polygon([[plo, -0.9], [pooled, -0.45], [phi, -0.9], [pooled, -1.35]],
                         closed=True, facecolor=AGREE, edgecolor='none', zorder=4))

    ax.axvline(0, color='k', lw=1.5, zorder=1)
    ax.axvline(pooled, color=AGREE, lw=1, ls=':', zorder=1)

    ax.set_yticks(list(ypos) + [-0.9])
    ax.set_yticklabels([x.replace('_', ' ') for x in d.dataset] + ['POOLED'], fontsize=fs(11))
    ax.get_yticklabels()[-1].set_weight('bold')
    ax.get_yticklabels()[-1].set_color(AGREE)
    ax.get_yticklabels()[-1].set_fontsize(fs(13))
    ax.set_ylim(-2.0, len(d) + 0.8)

    lim = max(abs(d.lo.min()), abs(d.hi.max())) * 1.06
    ax.set_xlim(-lim, lim)
    ax.set_xlabel('Effect size      (right of the line = more in patients)', fontsize=fs(13))

    # Annotation in the empty lower-left, clear of every interval.
    ax.text(-lim * 0.96, -0.9,
            'every interval crosses zero\n0 of 17 studies significant\nvote counting reports nothing',
            fontsize=fs(12.5), color=DISAGREE, va='center', ha='left')
    ax.text(pooled + lim * 0.06, -0.9,
            f'pooled {pooled:.2f}  [{plo:.2f}, {phi:.2f}]\nq = 0.006     I² = 29%',
            fontsize=fs(12.5), color=AGREE, weight='bold', va='center', ha='left')

    suptitle(fig, f'{GENUS}: no single study is significant.\n'
                 'Pooled across 17, the effect is clear.',
                 fontsize=fs(18), x=0.012, ha='left', y=0.99)
    ax.grid(axis='x', alpha=0.2)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    save(fig, 'fig1_concept_vote_vs_pool')


# ==========================================================================
# FIGURE 2 -- the paper's 51 shared genera, ranked by disagreement
# ==========================================================================

def fig_shared_genera():
    """Heterogeneity: the paper's shared genera vs everything else."""
    comp = pd.read_csv(RESULTS / 'method_comparison.tsv', sep='\t', index_col=0)
    across = pd.read_csv(RESULTS / 'meta_across_diseases.tsv', sep='\t')
    across['short'] = across['genus'].str.split('g__').str[-1]
    across['I2'] = across['I2'].clip(lower=0)

    paper = set(comp[comp['counting'].notna()].index)
    shared = across[across.short.isin(paper)]['I2'].values
    other = across[~across.short.isin(paper)]['I2'].values

    fig, ax = plt.subplots(figsize=figsize((6.4, 6.4), (9.6, 5.6)))
    rng = np.random.default_rng(3)

    for i, (vals, colour, label) in enumerate(
            [(other, NEUTRAL, f'all other\ngenera\n(n={len(other)})'),
             (shared, DISAGREE, f"the paper's\n'shared response'\n(n={len(shared)})")]):
        bp = ax.boxplot([vals], positions=[i], widths=0.5,
                        patch_artist=True, showfliers=False, zorder=2)
        bp['boxes'][0].set(facecolor=colour, alpha=0.25, edgecolor=colour, linewidth=2)
        for part in ('whiskers', 'caps'):
            for ln in bp[part]:
                ln.set(color=colour, linewidth=2)
        bp['medians'][0].set(color=colour, linewidth=4)
        ax.scatter(i + rng.uniform(-0.15, 0.15, len(vals)), vals,
                   s=20, color=colour, alpha=0.4, zorder=3, edgecolor='none')
        ax.text(i, -12, label, ha='center', va='top', fontsize=fs(12.5), color=colour)
        ax.text(i + 0.33, np.median(vals), f'{np.median(vals):.0f}%',
                color=colour, fontsize=fs(14), weight='bold', va='center')

    ax.axhline(50, color='k', lw=1.2, ls='--', zorder=1)
    ax.text(-0.45, 52, 'Substantial disagreement  ↑', fontsize=fs(11.5))
    ax.set_xticks([]); ax.set_xlim(-0.6, 1.6)
    ax.set_ylim(-30, 103); ax.set_yticks([0, 25, 50, 75, 100])
    ax.spines['bottom'].set_visible(False)
    ax.set_ylabel('I²  —  how much the studies disagree (%)', fontsize=fs(13))
    suptitle(fig, 'The genera called a "shared response"\n'
             'are the ones whose studies agree LEAST',
                 fontsize=fs(17), x=0.012, ha='left', y=0.99)
    ax.grid(axis='y', alpha=0.2)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    save(fig, 'fig2_shared_genera_i2')


# ==========================================================================
# FIGURE 3 -- the HIV inversion
# ==========================================================================

def fig_hiv_inversion(E):
    """Two HIV cohorts, one point per genus.

    If the studies agreed, points would lie along the rising diagonal.
    They lie along the falling one.
    """
    a, b = 'hiv_lozupone', 'hiv_noguerajulian'
    p = (E[E.dataset.isin([a, b])]
         .pivot_table(index='genus', columns='dataset', values='g').dropna())
    r = p[a].corr(p[b])
    lim = np.ceil(max(p[a].abs().max(), p[b].abs().max()) * 10) / 10

    fig, ax = plt.subplots(figsize=(7.6, 7.6))
    ax.axhline(0, color='k', lw=0.9)
    ax.axvline(0, color='k', lw=0.9)
    ax.plot([-lim, lim], [-lim, lim], ls='--', lw=2.2, color=AGREE, zorder=1)

    agree_mask = np.sign(p[a]) == np.sign(p[b])
    ax.scatter(p.loc[agree_mask, a], p.loc[agree_mask, b], s=70, alpha=0.75,
               color=NEUTRAL, edgecolor='white', linewidth=0.8, zorder=3)
    ax.scatter(p.loc[~agree_mask, a], p.loc[~agree_mask, b], s=70, alpha=0.85,
               color=DISAGREE, edgecolor='white', linewidth=0.8, zorder=3)

    # Trend line through the points -- makes the downward tilt unmissable.
    z = np.polyfit(p[a], p[b], 1)
    xs = np.linspace(-lim, lim, 10)
    ax.plot(xs, np.polyval(z, xs), lw=3.2, color=DISAGREE, zorder=2)

    # Label the two lines in place rather than in a legend box, so nothing
    # sits on top of the data.
    ax.text(lim * 0.62, lim * 0.80, 'if the studies\nagreed', color=AGREE,
            fontsize=fs(14), ha='center', weight='bold')
    ax.text(-lim * 0.60, -lim * 0.55, 'what they\nactually show', color=DISAGREE,
            fontsize=fs(14), ha='center', weight='bold')

    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    ax.set_xlabel('Effect size in Lozupone 2013')
    ax.set_ylabel('Effect size in Noguera-Julian 2016')
    ax.set_title('Two HIV studies, same bacteria, opposite answers\n'
                 f'r = {r:+.2f}   —   {(~agree_mask).mean():.0%} of genera '
                 'disagree on direction', fontsize=fs(18), loc='left', pad=14)
    ax.set_aspect('equal')
    fig.tight_layout()
    save(fig, 'fig3_hiv_inversion')


# ==========================================================================
# FIGURE 4 -- study agreement, per disease
# ==========================================================================

def fig_disease_agreement(E):
    """One panel per disease: do its cohorts agree with each other?

    Every point is one genus, compared between the two largest cohorts of
    that disease. Three diseases tilt up. HIV tilts down.
    """
    pairs = {
        'CDI': ('cdi_schubert', 'cdi_vincent'),
        'CRC': ('crc_baxter', 'crc_zeller'),
        'Obesity': ('ob_goodrich', 'ob_zupancic'),
        'HIV': ('hiv_lozupone', 'hiv_noguerajulian'),
    }

    fig, axes = plt.subplots(1, 4, figsize=(17, 4.6))
    for ax, (name, (a, b)) in zip(axes, pairs.items()):
        p = (E[E.dataset.isin([a, b])]
             .pivot_table(index='genus', columns='dataset', values='g').dropna())
        r = p[a].corr(p[b])
        lim = np.ceil(max(p[a].abs().max(), p[b].abs().max()) * 10) / 10
        colour = AGREE if r > 0 else DISAGREE

        ax.axhline(0, color='k', lw=0.8); ax.axvline(0, color='k', lw=0.8)
        ax.plot([-lim, lim], [-lim, lim], ls=':', lw=1.4, color='grey')
        ax.scatter(p[a], p[b], s=34, alpha=0.6, color=colour,
                   edgecolor='white', linewidth=0.5)

        z = np.polyfit(p[a], p[b], 1)
        xs = np.linspace(-lim, lim, 10)
        ax.plot(xs, np.polyval(z, xs), lw=3, color=colour)

        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.set_title(f'{name}\nr = {r:+.2f}', fontsize=fs(19), color=colour)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_aspect('equal')

    axes[0].set_ylabel('Effect size,\nsecond cohort')
    axes[0].set_xlabel('Effect size, first cohort')
    suptitle(fig, 'Do two studies of the same disease agree?   '
                 'Each point is one genus.', fontsize=fs(21), y=1.06)
    fig.tight_layout()
    save(fig, 'fig4_disease_agreement')


# ==========================================================================

# ==========================================================================
# FIGURE 5 -- held-out validation
# ==========================================================================

def fig_heldout():
    """Same 60 unseen people, scored by two different models.

    Left: a model trained only on colorectal cancer cohorts.
    Right: one general sick-vs-healthy model trained on every disease.
    If specialisation mattered, the left panel would separate better.
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import roc_auc_score

    CACHE = ROOT / 'data' / 'interim'
    load = lambda ds: (pd.read_parquet(CACHE / f'{ds}.abun.parquet'),
                       pd.read_parquet(CACHE / f'{ds}.labels.parquet')['y'])
    # The dataset list and feature rule come from src/config.py so that this
    # figure and clf_global_loso.tsv describe the same model.
    import collections
    import config as C

    TEST = 'crc_zackular'
    all_ds = [f.stem.replace('.abun', '') for f in sorted(CACHE.glob('*.abun.parquet'))]
    T = {d: load(d) for d in all_ds}

    def fit_predict(train_ds, feats=None):
        if feats is None:
            common = set(T[TEST][0].columns)
            for d in train_ds:
                common &= set(T[d][0].columns)
            feats = sorted(common)
            Xtr = pd.concat([T[d][0][feats] for d in train_ds])
            Xte = T[TEST][0][feats]
        else:
            Xtr = pd.concat([T[d][0].reindex(columns=feats).fillna(0.0)
                             for d in train_ds])
            Xte = T[TEST][0].reindex(columns=feats).fillna(0.0)
        ytr = pd.concat([T[d][1] for d in train_ds])
        # forest size and seed come from config.py, not a literal: this was
        # hardcoded at 500 while every other model used 300, so the figure
        # and the notebook reported different AUCs for the same test
        m = RandomForestClassifier(n_estimators=_C.N_TREES,
                                   random_state=_C.SEED, n_jobs=-1)
        m.fit(Xtr.values, ytr.values)
        return m.predict_proba(Xte.values)[:, 1], len(feats), len(ytr)

    crc_train = ['crc_baxter', 'crc_chen', 'crc_wang', 'crc_zeller']
    glob_train = C.training_datasets(all_ds)

    # 80% prevalence rule, identical to rerun_all.py. Using the union of all
    # genera instead inflates this model's score, because a zero then encodes
    # "this study never measured it" and leaks the study of origin.
    counts = collections.Counter()
    for d in glob_train:
        counts.update(T[d][0].columns)
    thresh = int(round(C.MIN_DATASET_PREVALENCE * len(glob_train)))
    gfeats = sorted([g for g, c in counts.items() if c >= thresh])

    p_spec, nf_s, ntr_s = fit_predict(crc_train)
    p_glob, nf_g, ntr_g = fit_predict(glob_train, feats=gfeats)
    yte = T[TEST][1]; yv = yte.values

    rng = np.random.default_rng(1)
    def boot(p):
        b = [roc_auc_score(yv[i], p[i]) for i in
             (rng.integers(0, len(yv), len(yv)) for _ in range(1500))
             if len(np.unique(yv[i])) > 1]
        return roc_auc_score(yv, p), np.percentile(b, 2.5), np.percentile(b, 97.5)

    panels = [(p_spec, 'Trained on colorectal cancer only',
               f'{ntr_s} samples, {nf_s} genera'),
              (p_glob, 'One general sick-vs-healthy model',
               f'{ntr_g} samples, {nf_g} genera')]

    rc = plt.rc_context(PANEL_RC)
    rc.__enter__()
    fig, axes = plt.subplots(1, 2, figsize=figsize((11.5, 5.4), (12.6, 6.4)), sharey=True)
    for ax, (prob, title, sub) in zip(axes, panels):
        auc, lo, hi = boot(prob)
        for xpos, (lab, name, colour) in enumerate(
                [(0, 'Healthy\n(n=30)', NEUTRAL), (1, 'Cancer\n(n=30)', DISAGREE)]):
            vals = prob[yv == lab]
            ax.scatter(np.full(len(vals), xpos) + rng.uniform(-0.15, 0.15, len(vals)),
                       vals, s=85, alpha=0.75, color=colour,
                       edgecolor='white', linewidth=1.1, zorder=3)
            ax.plot([xpos - 0.3, xpos + 0.3], [np.median(vals)] * 2,
                    color='k', lw=3, zorder=4)
        ax.set_xticks([0, 1]); ax.set_xticklabels(['Healthy\n(n=30)', 'Cancer\n(n=30)'],
                                                  fontsize=fs(13))
        ax.set_xlim(-0.55, 1.55); ax.set_ylim(0, 1)
        ax.set_title(f'{title}\nAUC {auc:.2f}  [{lo:.2f}, {hi:.2f}]',
                     fontsize=fs(14), loc='left', pad=10)
        ax.text(0.02, 0.03, sub, transform=ax.transAxes, fontsize=fs(10.5), color='#8d97a1')
        panel_grid(ax, axis='y')
        print(f'    {title}: AUC {auc:.3f} [{lo:.2f}, {hi:.2f}]')

    axes[0].set_ylabel("Model's predicted risk score", fontsize=fs(13))
    suptitle(fig, 'The same 60 people, never seen by either model.\n'
                 'The colorectal cancer specialist separates them; the generalist barely does.',
                 fontsize=fs(18), x=0.012, ha='left', y=0.995)
    fig.tight_layout(rect=[0, 0, 1, 0.87])
    save(fig, 'fig5_heldout_validation')
    rc.__exit__(None, None, None)


# ==========================================================================
# FIGURE 6 -- the leak
# ==========================================================================

def fig_leak():
    """Two datasets score a perfect 1.000 because they share 154 controls."""
    from scipy.stats import pearsonr
    m = pd.read_csv(RESULTS / 'clf_global_vs_within.tsv', sep='\t').copy()
    SHARED = ['cdi_schubert', 'noncdi_schubert']
    leak, clean = m[m.dataset.isin(SHARED)], m[~m.dataset.isin(SHARED)]
    r_all = pearsonr(m.auc_within, m.auc_global)[0]
    r_cln = pearsonr(clean.auc_within, clean.auc_global)[0]

    fig, ax = plt.subplots(figsize=(9.2, 7.6))
    ax.plot([0.2, 1.04], [0.2, 1.04], ls='--', lw=1.4, color='grey', zorder=1)
    ax.scatter(clean.auc_within, clean.auc_global, s=80, color=NEUTRAL,
               edgecolor='white', linewidth=1, zorder=3)
    ax.scatter(leak.auc_within, leak.auc_global, s=210, color=DISAGREE,
               edgecolor='white', linewidth=1.5, zorder=4)

    # Alternate label side by rank so neighbouring points do not collide.
    order = m.sort_values('auc_within').reset_index(drop=True)
    for k, r in order.iterrows():
        is_leak = r.dataset in SHARED
        side = 1 if k % 2 == 0 else -1
        ax.annotate(r.dataset.replace('_', ' '), (r.auc_within, r.auc_global),
                    fontsize=fs(9), color=DISAGREE if is_leak else '#78838f',
                    weight='bold' if is_leak else 'normal',
                    xytext=(9 * side, 9 if side > 0 else -13),
                    textcoords='offset points',
                    ha='left' if side > 0 else 'right')

    ax.annotate('both score exactly 1.000\nthey share 154 control samples',
                xy=(leak.auc_within.min() - 0.015, 1.0), xytext=(0.33, 0.93),
                fontsize=fs(12.5), color=DISAGREE, weight='bold',
                arrowprops=dict(arrowstyle='->', color=DISAGREE, lw=1.6))

    ax.set_xlabel('AUC of a model trained on that study alone', fontsize=fs(13))
    ax.set_ylabel('AUC of the global model', fontsize=fs(13))
    ax.set_xlim(0.18, 1.13); ax.set_ylim(0.18, 1.08)
    suptitle(fig, 'A train/test leak in the published pipeline\n'
                 f'r = {r_all:.2f} as published   →   {r_cln:.2f} once removed',
                 fontsize=fs(17), x=0.012, ha='left', y=0.99)
    ax.grid(alpha=0.2)
    fig.tight_layout(rect=[0, 0, 1, 0.9])
    save(fig, 'fig6_leak')


# ==========================================================================
# FIGURE 7 -- why CRC transfers and HIV does not
# ==========================================================================

def fig_mechanism(E):
    """Left: CRC signature genera, same direction everywhere.
    Right: HIV enterotype genera, opposite directions.
    """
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
    fig, axes = plt.subplots(*figsize((2, 1), (1, 2)), figsize=figsize((9.2, 9.4), (14.4, 5.7)), sharex=True)

    # one colour per study, so each dot says which cohort it came from -- the
    # whole HIV point is that different cohorts land on opposite sides
    STUDY_COL = {'crc_baxter': '#1b7f5f', 'crc_chen': '#4c9f70',
                 'crc_wang': '#8bbf9f', 'crc_zeller': '#2a6f97',
                 'hiv_dinh': '#e8a33d', 'hiv_lozupone': '#c0392b',
                 'hiv_noguerajulian': '#6b4c9a'}
    nice = lambda d: d.replace('_', ' ')

    for ax, tab, genera, studies, title, sub in [
            (axes[0], pc, crc_g, crc,
             'COLORECTAL CANCER — transfers' if POSTER_MODE
             else 'COLORECTAL CANCER  —  transfers (AUC 0.76)',
             '' if POSTER_MODE
             else 'every genus points the same way in all four cohorts'),
            (axes[1], ph, hiv_g, hiv,
             'HIV — fails' if POSTER_MODE
             else 'HIV  —  fails (AUC below chance)',
             '' if POSTER_MODE
             else 'the same genera point opposite ways in different cohorts')]:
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
        ax.set_yticklabels(rows, fontsize=fs(13))
        ax.set_ylim(-0.6, len(rows) - 0.4)
        ax.set_xlabel('Effect size' if POSTER_MODE else
                      'Effect size   (right = higher in patients)')
        ax.set_title(f'{title}\n{sub}'.strip(), fontsize=fs(15), loc='left')
        handles = [plt.Line2D([0], [0], marker='o', ls='', mec='white', mew=1.2,
                              mfc=STUDY_COL[d], ms=fs(11), label=nice(d))
                   for d in studies]
        ax.legend(handles=handles, frameon=False, fontsize=fs(11),
                  loc='lower right', handletextpad=0.2, labelspacing=0.25)
        panel_grid(ax, axis='x')

    suptitle(fig, 'Each dot is one study.\nReal biology survives; a confounder does not.',
                 fontsize=fs(18), y=1.005, x=0.01, ha='left')
    fig.tight_layout()
    save(fig, 'fig7_crc_vs_hiv_mechanism')
    rc.__exit__(None, None, None)


def fig_global_by_disease():
    """One model for every disease, as bars diverging from the coin-flip line.

    Reads clf_global_loso.tsv, which src/rerun_all.py writes using the single
    canonical dataset list in src/config.py. Notably cdi_youngster is excluded
    there: it has only 4 control samples, so its AUC is meaningless.

    Bars rather than dots: "above or below chance" is the whole message, and a
    bar anchored at 0.5 states it without the reader decoding a position. The
    individual datasets are kept as dots on top so the spread stays visible.
    """
    g = pd.read_csv(RESULTS / 'clf_global_loso.tsv', sep='\t')
    by = (g.groupby('disease')['auc_global']
          .agg(['size', 'median']).sort_values('median'))

    FULL = {'cdi': 'C. difficile', 'crc': 'colorectal cancer', 'hiv': 'HIV',
            'ibd': 'IBD', 'ob': 'obesity', 'nash': 'fatty liver', 'liv': 'liver',
            'art': 'arthritis', 'asd': 'autism', 'par': "Parkinson's",
            't1d': 'type 1 diabetes'}

    fig, ax = plt.subplots(figsize=figsize((8.8, 5.6), (11.6, 6.4)))
    rng = np.random.default_rng(4)

    for i, (dis, r) in enumerate(by.iterrows()):
        med = r['median']
        colour = AGREE if med >= 0.70 else ACCENT if med >= 0.60 else DISAGREE
        ax.barh(i, med - 0.5, left=0.5, height=0.68, color=colour,
                alpha=0.85, zorder=2)
        vals = g[g.disease == dis]['auc_global'].values
        ax.scatter(vals, i + rng.uniform(-0.13, 0.13, len(vals)), s=fs(38),
                   color='white', edgecolor=colour, linewidth=fs(1.8), zorder=4)
        # value in a fixed right-hand column: printed at the bar end it
        # collides with the dataset dots
        ax.text(0.945, i, f'{med:.2f}', va='center', ha='right',
                fontsize=fs(13), color=colour, weight='bold', zorder=5)

    ax.axvline(0.5, color='k', lw=fs(1.8), zorder=3)
    ax.set_yticks(range(len(by)))
    ax.set_yticklabels([f"{FULL.get(d, d)}   ({int(n)})"
                        for d, n in zip(by.index, by['size'])], fontsize=fs(12))
    ax.set_xlim(0.28, 0.95)
    ax.set_ylim(-0.7, len(by) - 0.3)
    ax.set_xlabel('AUC when that dataset is held out'
                  '        (bar starts at 0.5 = chance)', fontsize=fs(12.5))
    ax.set_xticks([0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)

    # faint alternating bands, so the eye tracks each disease across the axis
    for i in range(len(by)):
        if i % 2 == 0:
            ax.axhspan(i - 0.5, i + 0.5, xmax=0.945, color='#f4f6f8', zorder=0)

    ax.text(0.505, len(by) - 0.55, 'Chance', fontsize=fs(11.5), va='center')
    suptitle(fig, 'One general model, very different results by disease',
             fontsize=fs(18), x=0.012, ha='left', y=0.985)
    panel_note(fig, 0.012, 0.915, 'each dot is a dataset;  the bar is the median',
               fontsize=fs(12.5), color='#4a5560')
    ax.grid(axis='x', alpha=0.25, zorder=1)
    fig.tight_layout()
    save(fig, 'fig8_global_by_disease')


def fig_features():
    """Top genera per model, with the DIRECTION of each effect.

    The direction turns this from "which bacteria" into a mechanism: the
    general model is built almost entirely on beneficial commensals being
    LOST, while colorectal cancer's own signature is specific bacteria being
    GAINED.
    """
    D = pd.read_csv(RESULTS / 'feat_per_disease.tsv', sep='\t', index_col=0)
    within = pd.read_csv(RESULTS / 'meta_within_disease.tsv', sep='\t')
    across = pd.read_csv(RESULTS / 'meta_across_diseases.tsv', sep='\t')
    within['short'] = within.genus.str.split('g__').str[-1]
    across['short'] = across.genus.str.split('g__').str[-1]

    cols = [c for c in ['GLOBAL', 'cdi', 'ibd', 'ob', 'crc', 'hiv'] if c in D.columns]
    tops = {c: list(D[c].dropna().sort_values(ascending=False).head(8).index) for c in cols}
    glob_top = set(tops['GLOBAL'])

    def direction(genus, col):
        src = across if col == 'GLOBAL' else within[within.disease == col]
        r = src[src.short == genus]
        return np.sign(r.pooled_g.iloc[0]) if len(r) else 0

    # shared-with-global genera first, then the disease-specific ones
    genera = [g for g in tops['GLOBAL']]
    for c in cols[1:]:
        for g in tops[c]:
            if g not in genera:
                genera.append(g)

    DOWN, UP = '#2b6ca3', '#c0392b'
    fig, ax = plt.subplots(figsize=(8.4, 0.36 * len(genera) + 3.0))

    for i, gname in enumerate(genera):
        for j, c in enumerate(cols):
            if gname in tops[c]:
                d = direction(gname, c)
                # Triangles rather than arrow glyphs: they sit centred on the
                # row, whereas mathtext arrows render slightly low.
                # blue/red is the standard depleted/enriched convention and
                # implies nothing about "good" or "bad" -- both directions
                # here are unhealthy.
                ax.scatter(j, i, s=250, zorder=3, edgecolor='white', linewidth=1.3,
                           marker='v' if d < 0 else '^',
                           color=DOWN if d < 0 else UP)

    ax.axvline(0.5, color='k', lw=1.8)
    ax.axhline(len(glob_top) - 0.5, color='#9aa4ad', lw=1, ls=':')
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, fontsize=fs(13))
    ax.set_yticks(range(len(genera)))
    ax.set_yticklabels(genera, fontsize=fs(11))
    ax.set_xlim(-0.6, len(cols) - 0.4); ax.set_ylim(-0.8, len(genera) - 0.2)
    ax.invert_yaxis()
    ax.grid(axis='y', alpha=0.18)
    for sp in ('left', 'bottom'):
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0)

    from matplotlib.lines import Line2D
    ax.legend(handles=[
        Line2D([0], [0], marker='v', color='w', markerfacecolor=DOWN, markersize=14,
               label='depleted in patients'),
        Line2D([0], [0], marker='^', color='w', markerfacecolor=UP, markersize=14,
               label='enriched in patients')],
        frameon=False, fontsize=fs(12.5), loc='upper center',
        bbox_to_anchor=(0.5, -0.03), ncol=2)

    suptitle(fig, 'Illness generally means LOSING good bacteria.\n'
                 'Colorectal cancer also means GAINING specific ones.',
                 fontsize=fs(18), x=0.012, ha='left', y=0.995)
    panel_note(fig, 0.012, 0.905, 'top 8 genera each random-forest model relies on',
             fontsize=fs(11.5), color='#78838f')
    fig.tight_layout(rect=[0, 0.045, 1, 0.885])
    save(fig, 'fig9_features')


if __name__ == '__main__':
    print('building poster figures...')
    E = load_effects()
    fig_concept(E)
    fig_shared_genera()
    # fig_hiv_inversion(E)   # redundant with fig4
    fig_disease_agreement(E)   # report only, not the poster
    fig_heldout()
    fig_leak()                 # report only, not the poster
    fig_mechanism(E)
    fig_global_by_disease()
    fig_features()
    print(f'\ndone -> {FIGDIR}')


# ==========================================================================
# FIGURE 10 -- genus x disease effect sizes, with the heterogeneity strip
# ==========================================================================

def fig_effect_heatmap(n_genera=20):
    """Change in abundance for every genus in every disease, plus its I2.

    Genera are grouped by ecological role so the dysbiosis story is visible:
    butyrate / SCFA producers (beneficial fermenters) are lost in disease,
    while oral-associated / opportunistic taxa are gained. The classification
    is indicative and uses only the two groups that are well established in the
    literature; everything else is left uncoloured.
    """
    import matplotlib.colors as mcolors
    from matplotlib.gridspec import GridSpec

    # --- functional groups, conservatively assigned ----------------------
    # SCFA / butyrate producers: the beneficial fermenters that dominate a
    # healthy adult gut. Oral / opportunistic: taxa that normally live in the
    # mouth or act as pathobionts, whose appearance in the gut tracks disease
    # (the classic colorectal-cancer signature).
    SCFA = {'Faecalibacterium', 'Roseburia', 'Butyricicoccus', 'Coprococcus',
            'Anaerostipes', 'Ruminococcus', 'Ruminococcus2', 'Oscillibacter',
            'Clostridium_IV', 'Lachnospiracea_incertae_sedis', 'Gemmiger',
            'Dorea', 'Flavonifractor', 'Subdoligranulum'}
    ORAL = {'Fusobacterium', 'Peptostreptococcus', 'Porphyromonas',
            'Parvimonas', 'Streptococcus', 'Veillonella', 'Gemella',
            'Haemophilus', 'Enterococcus'}
    GROUP_COL = {'scfa': '#1b7f5f', 'oral': '#c0392b', 'other': '#c9d2da'}
    GROUP_NAME = {'scfa': 'Butyrate / SCFA producer',
                  'oral': 'Oral / opportunistic taxon',
                  'other': 'Other commensal'}

    def group_of(g):
        return 'scfa' if g in SCFA else 'oral' if g in ORAL else 'other'

    W = pd.read_csv(RESULTS / 'meta_within_disease.tsv', sep='\t')
    W['short'] = W.genus.str.split('g__').str[-1]

    # which genera each method flags, so the overlap can be marked
    comp = pd.read_csv(RESULTS / 'method_comparison.tsv', sep='\t', index_col=0)
    counted = set(comp[comp['counting'].notna()].index)           # vote counting
    across = pd.read_csv(RESULTS / 'meta_across_diseases.tsv', sep='\t')
    across['short'] = across.genus.str.split('g__').str[-1]
    pooled_sig = set(across[across.q < 0.05].short)               # effect-size pooling
    both_methods = counted & pooled_sig

    eff = W.pivot_table(index='short', columns='disease', values='pooled_g')
    qv = W.pivot_table(index='short', columns='disease', values='q')
    i2 = W.pivot_table(index='short', columns='disease', values='I2').clip(lower=0)

    keep = eff.notna().sum(axis=1) >= eff.shape[1] - 1
    eff, qv, i2 = eff[keep], qv[keep], i2[keep]

    # pick the strongest-moving genera, then order them by group so the blocks
    # read top-to-bottom: beneficial fermenters, other commensals, oral taxa
    picked = eff.abs().mean(axis=1).sort_values().tail(n_genera).index
    grp_rank = {'scfa': 0, 'other': 1, 'oral': 2}
    rows = sorted(picked, key=lambda g: (grp_rank[group_of(g)],
                                         -np.nanmean(np.abs(eff.loc[g]))))
    eff, qv, i2 = eff.loc[rows], qv.loc[rows], i2.loc[rows]

    DIS = {'cdi': 'C. difficile', 'crc': 'colorectal\ncancer',
           'hiv': 'HIV', 'ib d': 'IBD', 'ib': 'IBD', 'ob': 'obesity'}
    DIS['ibd'] = 'IBD'
    cols = [c for c in ['cdi', 'ibd', 'crc', 'hiv', 'ob'] if c in eff.columns]
    eff, qv, i2 = eff[cols], qv[cols], i2[cols]

    fig = plt.figure(figsize=figsize((12.5, 8.0), (13.4, 8.6)))
    # extra leftmost column for the functional-group strip
    gs = GridSpec(1, 4, width_ratios=[0.30, len(cols), 1.15, 0.30],
                  wspace=0.08, figure=fig)
    axg = fig.add_subplot(gs[0])
    ax = fig.add_subplot(gs[1])
    axi = fig.add_subplot(gs[2])
    cax = fig.add_subplot(gs[3])

    lim = float(np.nanpercentile(np.abs(eff.values), 95))
    cmap = mcolors.LinearSegmentedColormap.from_list(
        'eff', ['#2166ac', '#77b0d6', '#f2f4f6', '#e08a7a', '#b2182b'])
    im = ax.imshow(np.clip(eff.values, -lim, lim), cmap=cmap,
                   vmin=-lim, vmax=lim, aspect='auto')

    for r in range(eff.shape[0]):
        for c in range(eff.shape[1]):
            if pd.notna(qv.values[r, c]) and qv.values[r, c] < 0.05:
                ax.plot(c, r, 'o', mfc='none', mec='k', mew=fs(1.4),
                        ms=fs(8), zorder=3)
            if pd.isna(eff.values[r, c]):
                ax.add_patch(plt.Rectangle((c - .5, r - .5), 1, 1,
                                           facecolor='#e9edf1', edgecolor='w'))

    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([DIS.get(c, c) for c in cols], fontsize=fs(13.5))
    ax.set_yticks([]); ax.set_yticks(np.arange(-.5, len(rows)), minor=True)
    ax.set_xticks(np.arange(-.5, len(cols)), minor=True)
    ax.grid(which='minor', color='white', lw=fs(1.6))
    ax.tick_params(which='minor', length=0)
    ax.set_title('Change in abundance, patients vs healthy',
                 fontsize=fs(13), loc='left', pad=12)

    # functional-group strip on the left, genus names live here
    gcolours = [GROUP_COL[group_of(g)] for g in rows]
    axg.imshow([[0]] * len(rows), cmap='Greys', vmin=0, vmax=1, aspect='auto')
    for r, c in enumerate(gcolours):
        axg.add_patch(plt.Rectangle((-.5, r - .5), 1, 1, facecolor=c,
                                    edgecolor='white', lw=fs(1.2)))
    axg.set_xlim(-.5, .5); axg.set_ylim(len(rows) - .5, -.5)
    axg.set_xticks([]); axg.set_yticks(range(len(rows)))
    axg.set_yticklabels([r.replace('_', ' ') for r in rows],
                        fontsize=fs(12.5), style='italic')
    # a genus flagged by BOTH vote counting and effect-size pooling is printed
    # in bold, so the reader can see the overlap the schematic summarises as 21
    for lab, name in zip(axg.get_yticklabels(), rows):
        if name in both_methods:
            lab.set_weight('bold')
    axg.set_title('Role', fontsize=fs(12.5), loc='center', pad=12)

    # heterogeneity strip -- purple, unlike the red/blue effect scale
    med_i2 = i2.median(axis=1)
    axi.imshow(med_i2.values[:, None], cmap='Purples', vmin=0, vmax=100,
               aspect='auto')
    for r, v in enumerate(med_i2.values):
        if pd.notna(v):
            axi.text(0, r, f'{v:.0f}', ha='center', va='center',
                     fontsize=fs(12), color='k' if v < 60 else 'w')
    axi.set_xticks([]); axi.set_yticks([])
    axi.set_title('Study\ndisagreement\n(I², %)', fontsize=fs(12.5),
                  loc='left', pad=12)

    cb = fig.colorbar(im, cax=cax, extend='both')
    cb.ax.tick_params(labelsize=fs(12))
    # name the two ends of the meter, in the same red / blue as the scale
    cb.ax.text(0.5, 1.06, 'raised in\npatients', transform=cb.ax.transAxes,
               ha='center', va='bottom', fontsize=fs(12), color='#b2182b',
               weight='bold', linespacing=1.0)
    cb.ax.text(0.5, -0.06, 'raised in\nhealthy', transform=cb.ax.transAxes,
               ha='center', va='top', fontsize=fs(12), color='#2166ac',
               weight='bold', linespacing=1.0)

    # legend for the functional groups plus the significance key, on one row
    # under the plot with clear space below the disease names
    from matplotlib.lines import Line2D
    handles = [plt.Rectangle((0, 0), 1, 1, color=GROUP_COL[k])
               for k in ('scfa', 'oral', 'other')]
    labels = [GROUP_NAME[k] for k in ('scfa', 'oral', 'other')]
    handles.append(Line2D([0], [0], marker='o', ls='', mfc='none', mec='k',
                          mew=fs(1.4), ms=fs(9)))
    labels.append('differs at q < 0.05')
    handles.append(Line2D([0], [0], marker='$\\mathbf{Aa}$', ls='', color='k',
                          ms=fs(13)))
    labels.append('bold name = flagged by both methods')
    ax.legend(handles, labels, frameon=False, fontsize=fs(12),
              loc='upper left', bbox_to_anchor=(0.0, -0.17), ncol=4,
              handlelength=1.1, columnspacing=1.3, handletextpad=0.5)

    for a in (ax, axi, axg):
        for sp in a.spines.values():
            sp.set_visible(False)

    suptitle(fig, 'Illness means losing fermenters and gaining oral taxa',
             fontsize=fs(17), x=0.01, ha='left', y=1.0)
    fig.tight_layout()
    save(fig, 'fig10_effect_heatmap')


# ==========================================================================
# FIGURE 11 -- the schematic: two ways to combine studies
# ==========================================================================

def fig_schematic():
    """What the project does, in one drawing.

    Drawn rather than borrowed. The comparison it makes -- vote counting on one
    branch, effect-size pooling on the other, applied to the same 28 studies --
    is specific to this project, so no published figure states it.

    The genera counts and the overlap are loaded, not hardcoded, so the drawing
    cannot drift from the analysis.
    """
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    # numbers straight from the results, so the schematic stays honest
    across = pd.read_csv(RESULTS / 'meta_across_diseases.tsv', sep='\t')
    across['short'] = across.genus.str.split('g__').str[-1]
    pooled = set(across[across.q < 0.05].short)
    s3 = pd.read_csv(ROOT / 'microbiomeHD-master(original)/final/supp-files/'
                     'file-S3.nonspecific_genera.txt', sep='\t', index_col=0)
    s3.index = [g.split('g__')[-1] for g in s3.index]
    counted = set(s3[s3['overall'].notna()].index)
    n_count, n_pool, n_both = len(counted), len(pooled), len(counted & pooled)

    fig, ax = plt.subplots(figsize=figsize((11, 5.0), (13.0, 5.4)))
    ax.set_xlim(0, 106); ax.set_ylim(0, 46)
    ax.axis('off')

    def box(cx, cy, w, h, face, edge, lines, fsz, bold_first=True):
        # The heading and the body are two text objects, each internally
        # multi-line. Positioning every line by hand needs a point-to-data
        # conversion that changes with figsize, and got it wrong first time.
        ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                    boxstyle='round,pad=0.6,rounding_size=1.4',
                                    facecolor=face, edgecolor=edge,
                                    linewidth=fs(1.8), zorder=2))
        head, body_lines = lines[0], lines[1:]
        if body_lines:
            ax.text(cx, cy + h * 0.24, head, ha='center', va='center',
                    fontsize=fs(fsz), color=edge, weight='bold', zorder=3)
            ax.text(cx, cy - h * 0.16, '\n'.join(body_lines), ha='center',
                    va='center', fontsize=fs(fsz - 1), color='#1a1a1a',
                    linespacing=1.45, zorder=3)
        else:
            ax.text(cx, cy, head, ha='center', va='center', fontsize=fs(fsz),
                    color=edge, weight='bold', zorder=3)

    def arrow(x1, y1, x2, y2, colour='#8b97a3'):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), zorder=1,
                                     arrowstyle='-|>', mutation_scale=fs(22),
                                     linewidth=fs(2.2), color=colour,
                                     shrinkA=0, shrinkB=0))

    # the shared starting point
    box(17, 23, 31, 17, '#eef2f7', NEUTRAL,
        ['28 studies', '30 case–control comparisons',
         '11 diseases', '4,026 samples'], 13)

    arrow(33.5, 28, 40, 33)
    arrow(33.5, 18, 40, 13)

    # branch 1 -- what the paper did
    box(57, 36, 33, 13, '#fbe9e7', DISAGREE,
        ['Count significant studies',
         'A genus qualifies if two diseases',
         'call it significant'], 13)
    arrow(72, 36, 78, 36, DISAGREE)
    box(90, 36, 25, 13, '#fbe9e7', DISAGREE,
        [f'{n_count} genera', '“shared response”'], 14)

    # branch 2 -- what this project did
    box(57, 10, 33, 13, '#e3f0eb', AGREE,
        ['Pool the effect sizes',
         "Hedges' g, random effects,",
         'plus I² for disagreement'], 13)
    arrow(72, 10, 78, 10, AGREE)
    box(90, 10, 25, 13, '#e3f0eb', AGREE,
        [f'{n_pool} genera', f'{n_both} shared with the {n_count}'], 14)

    ax.text(57, 23, 'Same data, two ways to combine it', ha='center',
            fontsize=fs(13.5), color='#54606c', style='italic')

    suptitle(fig, 'Counting studies, or combining them',
             fontsize=fs(18), x=0.012, ha='left', y=1.0)
    fig.tight_layout()
    save(fig, 'fig11_schematic', transparent=True)


# ==========================================================================
# FIGURE 12 -- per-dataset panel: richness, Shannon, AUC on one row axis
# ==========================================================================

def fig_dataset_panel():
    """Three measurements per dataset, sharing one row axis.

    The shared axis is the point: the reader compares diversity loss against
    classifier performance for the same study by reading straight across.
    Rows are grouped and coloured by disease, so within-disease disagreement
    is visible directly rather than summarised as an I2.
    """
    import config as C
    from scipy.stats import mannwhitneyu

    CACHE = ROOT / 'data' / 'interim'
    tables = {}
    for f in sorted(CACHE.glob('*.abun.parquet')):
        ds = f.stem.replace('.abun', '')
        tables[ds] = (pd.read_parquet(f),
                      pd.read_parquet(CACHE / f'{ds}.labels.parquet')['y'])

    use = C.training_datasets(tables)
    auc = (pd.read_csv(RESULTS / 'clf_global_loso.tsv', sep='\t')
           .set_index('dataset')['auc_global'])

    def shannon(P):
        p = P.div(P.sum(axis=1), axis=0).values
        with np.errstate(divide='ignore', invalid='ignore'):
            t = np.where(p > 0, -p * np.log(p), 0.0)
        return t.sum(axis=1)

    rows = []
    for ds in use:
        X, y = tables[ds]
        m = y.values == 1
        rich = (X > 0).sum(axis=1).values
        shan = shannon(X)
        rows.append({
            'dataset': ds, 'disease': C.disease_of(ds),
            'd_rich': rich[m].mean() - rich[~m].mean(),
            'p_rich': mannwhitneyu(rich[m], rich[~m]).pvalue,
            'd_shan': shan[m].mean() - shan[~m].mean(),
            'p_shan': mannwhitneyu(shan[m], shan[~m]).pvalue,
            'auc': auc.get(ds, np.nan)})
    D = pd.DataFrame(rows)

    ORDER = ['cdi', 'ibd', 'crc', 'hiv', 'ob', 'nash', 'liv', 'art', 'asd',
             'par', 't1d']
    # every disease needs a distinguishable hue: colorectal cancer and autism
    # were both green in the first pass and could not be told apart
    PALETTE = {'cdi': '#c0392b', 'ibd': '#e8734a', 'crc': '#1b7f5f',
               'hiv': '#e8a33d', 'ob': '#2a6f97', 'nash': '#7ca9c9',
               'liv': '#6b4c9a', 'art': '#d16ba5', 'asd': '#8c6d3f',
               'par': '#4c8c8c', 't1d': '#9aa5b1'}
    FULL = {'cdi': 'C. difficile', 'ibd': 'IBD', 'crc': 'Colorectal cancer',
            'hiv': 'HIV', 'ob': 'Obesity', 'nash': 'Fatty liver',
            'liv': 'Liver', 'art': 'Arthritis', 'asd': 'Autism',
            'par': "Parkinson's", 't1d': 'Type 1 diabetes'}
    D['ord'] = D.disease.map({d: i for i, d in enumerate(ORDER)})
    D = D.sort_values(['ord', 'dataset'], ascending=[False, False]).reset_index(drop=True)

    stars = lambda p: ('***' if p < 0.001 else '**' if p < 0.01
                       else '*' if p < 0.05 else '')

    fig, axes = plt.subplots(1, 3, figsize=figsize((12, 7), (13.0, 9.0)),
                             sharey=True,
                             gridspec_kw={'width_ratios': [1, 1, 1.05],
                                          'wspace': 0.14})
    yy = np.arange(len(D))
    colours = [PALETTE[d] for d in D.disease]

    for ax, val, pcol, label in [
            (axes[0], 'd_rich', 'p_rich', 'Genera gained / lost'),
            (axes[1], 'd_shan', 'p_shan', 'Shannon diversity change')]:
        ax.barh(yy, D[val], color=colours, height=0.72, zorder=2)
        ax.axvline(0, color='k', lw=fs(1.5), zorder=3)
        span = max(abs(D[val])) * 1.32
        ax.set_xlim(-span, span)
        for i, (v, p) in enumerate(zip(D[val], D[pcol])):
            st = stars(p)
            if st:
                ax.text(v + np.sign(v) * span * 0.03, i, st, va='center',
                        ha='left' if v > 0 else 'right', fontsize=fs(11))
        ax.set_xlabel(label, fontsize=fs(12.5))

    ax = axes[2]
    ax.barh(yy, D.auc - 0.5, left=0.5, color=colours, height=0.72, zorder=2)
    ax.axvline(0.5, color='k', lw=fs(1.5), zorder=3)
    ax.set_xlim(0.28, 0.92)
    ax.set_xlabel('AUC — general model,\ndataset held out', fontsize=fs(12.5))

    axes[0].set_yticks(yy)
    axes[0].set_yticklabels([d.replace('_', ' ') for d in D.dataset],
                            fontsize=fs(13))
    axes[0].set_ylim(-0.8, len(D) - 0.2)
    for a in axes:
        a.grid(axis='x', alpha=0.22, zorder=0)
        a.spines['left'].set_visible(False)
        a.tick_params(axis='y', length=0)
        for i in range(len(D)):
            if i % 2 == 0:
                a.axhspan(i - 0.5, i + 0.5, color='#f5f7f9', zorder=0)

    seen, handles = [], []
    for d in ORDER:
        if d in set(D.disease) and d not in seen:
            seen.append(d)
            handles.append(plt.Rectangle((0, 0), 1, 1, color=PALETTE[d]))
    axes[2].legend(handles, [FULL[d] for d in seen], frameon=False,
                   fontsize=fs(12), loc='center left',
                   bbox_to_anchor=(1.02, 0.5), title='Disease',
                   title_fontsize=fs(12.5))

    # significance key, tucked under the disease legend on the right where the
    # column is otherwise empty -- under the panels it collided with the xlabel
    axes[2].text(1.02, 0.02, '∗ q<0.05\n∗∗ q<0.01\n∗∗∗ q<0.001',
                 transform=axes[2].transAxes, fontsize=fs(11), color='#54606c',
                 va='bottom', linespacing=1.5)
    suptitle(fig, 'Diversity loss and classifier performance, per dataset',
             fontsize=fs(17), x=0.01, ha='left', y=1.0)
    fig.tight_layout()
    save(fig, 'fig12_dataset_panel')
