"""Build the A0 landscape poster.

    python build_poster.py

Three wide columns, in the style of the KAUST Academy / NTDP poster series:
header band with the funder logos, filled section bars, a bold takeaway above
each block of figures, and small captions beneath.

Figures are placed two-up inside a column. A single figure at a third of A0
would be about 14.5 in wide, which leaves no room for text.

Reads figures from ../figures and logos from assets/.
Writes metagenomics_poster.pptx here and reports spare room per column.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIGS = ROOT / 'figures'
ASSETS = HERE / 'assets'
LOGOS = ASSETS / 'tool_logos'
CACHE = ASSETS / '.cache'
CACHE.mkdir(exist_ok=True)
OUT = HERE / 'metagenomics_poster.pptx'

# --- canvas ---------------------------------------------------------------
W, H = 46.81, 33.11                  # A0 landscape

NAVY = RGBColor(0x14, 0x3C, 0x6A)    # KAUST navy, from Poster_Template.pptx
TITLE_BLUE = RGBColor(0x2E, 0x62, 0x99)   # lighter blue for the title band
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x50, 0x5B, 0x66)
AGREE = RGBColor(0x1B, 0x7F, 0x5F)
DISAGREE = RGBColor(0xC0, 0x39, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# Each numbered section gets its own accent for the bar and a pale tint of the
# same hue behind its content, so the eye can group a section at a glance.
SECTION = {
    1: (RGBColor(0x2A, 0x6F, 0x97), RGBColor(0xEC, 0xF2, 0xF6)),   # teal-blue
    2: (RGBColor(0x5B, 0x4B, 0x8A), RGBColor(0xF0, 0xEE, 0xF6)),   # violet
    3: (RGBColor(0xB0, 0x4A, 0x3E), RGBColor(0xF8, 0xEE, 0xEC)),   # brick
    4: (RGBColor(0x1B, 0x7F, 0x5F), RGBColor(0xEA, 0xF3, 0xEF)),   # green
    5: (RGBColor(0xB5, 0x7A, 0x1E), RGBColor(0xF8, 0xF2, 0xE6)),   # amber
    6: (RGBColor(0x3A, 0x6B, 0x8C), RGBColor(0xEC, 0xF1, 0xF5)),   # steel
}

FONT = 'Calibri'

# --- grid -----------------------------------------------------------------
MARGIN, GUTTER = 0.85, 0.70
COL_W = (W - 2 * MARGIN - 2 * GUTTER) / 3          # 14.57 in
COLS = [MARGIN + i * (COL_W + GUTTER) for i in range(3)]
SUB_GAP = 0.55
SUB_W = (COL_W - SUB_GAP) / 2                      # 7.01 in

HEAD_TOP, HEAD_H = 0.40, 5.05
CONTENT_TOP, CONTENT_BOT = 5.90, 32.55

SZ_TITLE = 56
SZ_AUTHOR = 28
SZ_BAR = 46
SZ_TAKE = 28
SZ_BODY = 26
SZ_STAGE = 24
SZ_CAPTION = 23
SZ_REF = 22

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
slide = prs.slides.add_slide(prs.slide_layouts[6])
col_end = {}


# --------------------------------------------------------------------------
# primitives
# --------------------------------------------------------------------------
def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.12
    return sh


def textbox(x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            spacing=1.0, space_after=8):
    """paras: list of paragraphs; each a list of (text, size, bold, colour) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        for text, size, bold, colour in runs:
            r = p.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.name = FONT
            r.font.color.rgb = colour
    return tb


def _height(paras, w, spacing, space_after):
    """Estimate rendered height. python-pptx does not lay text out, so every
    block is measured here or it silently overlaps the one below.
    Calibri averages ~0.50 em per character; a line box is ~1.22 x the size."""
    total = 0.0
    for runs in paras:
        text = ''.join(t for t, *_ in runs)
        size = max(s for _, s, *_ in runs)
        cpl = max(1, int(w * 72 / (size * 0.50)))
        total += (max(1, -(-len(text) // cpl)) * size * 1.22 * spacing / 72.0
                  + space_after / 72.0)
    return total


def asset(path):
    """Normalise a logo to RGBA PNG. Palette-mode PNGs render their
    transparency as black in PowerPoint, and python-pptx cannot read SVG."""
    path = Path(path)
    out = CACHE / (path.stem + '.png')
    if out.exists():
        return str(out)
    if path.suffix.lower() == '.svg':
        import cairosvg
        cairosvg.svg2png(url=str(path), write_to=str(out), output_width=1400)
    else:
        Image.open(path).convert('RGBA').save(out)
    return str(out)


def image(path, x, y, w=None, h=None):
    im = Image.open(path)
    a = im.size[0] / im.size[1]
    if w is None:
        w = h * a
    if h is None:
        h = w / a
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    return w, h


# --------------------------------------------------------------------------
# poster elements
# --------------------------------------------------------------------------
# --- per-section colour + a pale background panel behind each -------------
# The panels must sit *behind* the content, but their height is only known
# once the content is laid out. So we record each section's span while
# building, then draw the panels last and push them to the back of the
# z-order.
_bg_panels = []
_open_section = {'rec': None}
CUR = {'accent': NAVY}


def send_to_back(shape):
    sp = shape._element
    tree = sp.getparent()
    tree.remove(sp)
    tree.insert(2, sp)            # just after the two required group-prop nodes


def close_section(y_end):
    r = _open_section['rec']
    if r is not None:
        r['y1'] = y_end
        _bg_panels.append(dict(r))
        _open_section['rec'] = None


def draw_section_panels():
    for pnl in _bg_panels:
        sh = rect(pnl['x'] - 0.28, pnl['y0'] - 0.10,
                  pnl['w'] + 0.56, pnl['y1'] - pnl['y0'] + 0.35,
                  pnl['tint'], MSO_SHAPE.ROUNDED_RECTANGLE)
        send_to_back(sh)


def section(x, y, w, text, num=None, h=1.36):
    accent, tint = SECTION.get(num, (NAVY, RGBColor(0xEE, 0xF2, 0xF7)))
    CUR['accent'] = accent
    close_section(y - 0.20)                     # finish the previous section
    _open_section['rec'] = {'x': x, 'w': w, 'y0': y, 'tint': tint}
    rect(x, y, w, h, accent)
    textbox(x + 0.40, y, w - 0.8, h, [[(text, SZ_BAR, True, WHITE)]],
            anchor=MSO_ANCHOR.MIDDLE)
    return y + h + 0.26


def body(x, y, w, lines, size=SZ_BODY, spacing=1.06, space_after=12):
    paras = []
    for ln in lines:
        if isinstance(ln, str):
            paras.append([(ln, size, False, INK)])
        elif len(ln) == 2:
            paras.append([(ln[0], size, ln[1], INK)])
        else:
            paras.append([(ln[0], size, ln[1], ln[2])])
    h = _height(paras, w, spacing, space_after)
    textbox(x, y, w, h + 0.25, paras, spacing=spacing, space_after=space_after)
    return y + h + 0.10


def takeaway(x, y, w, text):
    paras = [[('▸  ', SZ_TAKE, True, CUR['accent']), (text, SZ_TAKE, True, INK)]]
    h = _height(paras, w, 1.04, 0)
    textbox(x, y, w, h + 0.2, paras, spacing=1.04, space_after=0)
    return y + h + 0.22


def findings_block(x, y, w, header, items, limits):
    """A visually distinct summary panel: tint fill, navy border, header bar.

    Deliberately unlike the plain section bars -- it is the take-home, and the
    reader should see at a glance that it is different from the numbered flow.
    """
    from pptx.enum.text import MSO_ANCHOR as _A
    # measure first so the panel is exactly tall enough
    HEAD_H = 1.25
    inner_w = w - 1.0
    paras = []
    for title, txt in items:
        paras.append([(title + '  ', 25, True, AGREE), (txt, 25, False, INK)])
    for txt in limits:
        paras.append([('Limitations.  ', 23, True, DISAGREE),
                      (txt, 23, False, MUTED)])
    body_h = _height(paras, inner_w, 1.06, 9)
    total = HEAD_H + body_h + 0.75

    rect(x, y, w, total, RGBColor(0xEE, 0xF2, 0xF7), MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(x, y, w, HEAD_H, NAVY, MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(x, y + HEAD_H - 0.4, w, 0.4, NAVY)          # square off the header base
    textbox(x + 0.5, y, w - 1.0, HEAD_H, [[(header, 40, True, WHITE)]],
            anchor=_A.MIDDLE)
    textbox(x + 0.5, y + HEAD_H + 0.30, inner_w, body_h + 0.4, paras,
            spacing=1.06, space_after=9)
    return y + total


def figure(x, y, w, name, label, caption):
    """One figure at full column width, with its caption underneath.

    Full width matters: a figure drawn at 10 in and printed at 7 in shrinks its
    own labels to about 8 pt. Printed at 14.6 in they land above 20 pt.
    """
    im = Image.open(FIGS / name)
    h = w * im.size[1] / im.size[0]
    slide.shapes.add_picture(str(FIGS / name), Inches(x), Inches(y),
                             Inches(w), Inches(h))
    y += h + 0.16
    paras = [[(label + '  ', SZ_CAPTION, True, MUTED),
              (caption, SZ_CAPTION, False, MUTED)]]
    ch = _height(paras, w, 1.04, 0)
    textbox(x, y, w, ch + 0.2, paras, spacing=1.04, space_after=0)
    return y + ch + 0.42


# ==========================================================================
# header
# ==========================================================================
rect(0.5, HEAD_TOP, W - 1.0, HEAD_H, TITLE_BLUE)

PANEL_W, PANEL_H = 8.3, 3.55
PANEL_Y = HEAD_TOP + (HEAD_H - PANEL_H) / 2
rect(1.05, PANEL_Y, PANEL_W, PANEL_H, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE)
rect(W - 1.05 - PANEL_W, PANEL_Y, PANEL_W, PANEL_H, WHITE,
     MSO_SHAPE.ROUNDED_RECTANGLE)


def logo_row(paths, px, pw, py, ph, max_h, gap=0.35):
    sizes = []
    for p in paths:
        im = Image.open(p)
        sizes.append((p, max_h * im.size[0] / im.size[1], max_h))
    total = sum(s[1] for s in sizes) + gap * (len(sizes) - 1)
    if total > pw - 0.7:
        k = (pw - 0.7) / total
        sizes = [(p, w_ * k, h_ * k) for p, w_, h_ in sizes]
        total = sum(s[1] for s in sizes) + gap * (len(sizes) - 1)
    cx = px + (pw - total) / 2
    for p, w_, h_ in sizes:
        image(p, cx, py + (ph - h_) / 2, w_, h_)
        cx += w_ + gap


logo_row([asset(ASSETS / 'KAUST_Academy_logo_Full_Color_text_right.png'),
          asset(ASSETS / 'KAUST_Logo.svg.png')],
         1.05, PANEL_W, PANEL_Y, PANEL_H, max_h=1.62)
logo_row([asset(ASSETS / 'Saudi_Ministry_of_Education_Logo.svg'),
          asset(ASSETS / 'image_Alagilfoundationlogoupdated.png'),
          asset(ASSETS / 'rzm-invest-logo.png')],
         W - 1.05 - PANEL_W, PANEL_W, PANEL_Y, PANEL_H, max_h=1.70, gap=0.28)

TX = 1.05 + PANEL_W + 0.6
TW = W - 2 * TX
textbox(TX, HEAD_TOP + 0.45, TW, 2.9,
        [[('Counting Studies Versus Combining Them: Effect-Size Meta-Analysis '
           'and Cross-Study Classification of 28 Case–Control Gut Microbiome '
           'Studies', SZ_TITLE, True, WHITE)]],
        align=PP_ALIGN.CENTER, spacing=0.96)
textbox(TX, HEAD_TOP + 3.55, TW, 1.2,
        [[('Raiyan Subedar', SZ_AUTHOR, True, WHITE)],
         [('Mentored by: [mentor name]   ·   KAUST Academy Bioinformatics '
           'Programme', SZ_AUTHOR - 3, False, WHITE)]],
        align=PP_ALIGN.CENTER, spacing=1.0, space_after=2)


# ==========================================================================
# COLUMN 1 — introduction, methods, references
# ==========================================================================
x, y = COLS[0], CONTENT_TOP
y = section(x, y, COL_W, '1.  Introduction', num=1)
y = body(x, y, COL_W, [
    'Do some gut bacteria shift in every illness — a shared signature of '
    'ill health?',
    'Duvallet et al. (2017) reported 51 such genera, found by counting how '
    'many studies reached statistical significance. Significance depends on '
    'sample size, and says nothing about how large the difference was or '
    'whether the studies agreed.',
    ('Aims', True, NAVY),
    '1.  Reproduce the original result exactly.',
    '2.  Re-analyse by the size of the difference (effect size), not the '
    'count of significant hits.',
    '3.  Test generalisation to cohorts never seen in training.',
])

y = figure(x, y, COL_W, 'fig11_schematic.png', 'Figure 1.',
           'The same 28 studies, combined two ways. Counting significant '
           'studies discards how large each difference was and whether the '
           'studies agreed with one another.')

y += 0.10
y = section(x, y, COL_W, '2.  Methods', num=2)

STAGES = [
    ('python-seeklogo.png', RGBColor(0xE4, 0xEC, 0xF4), NAVY,
     'MicrobiomeHD', '28 studies of 16S rRNA sequences, collapsed to genus'),
    ('pandas-seeklogo.png', RGBColor(0xEC, 0xE6, 0xF3), RGBColor(0x5B, 0x3E, 0x7A),
     'Normalisation', 'Relative abundance, then centred log-ratio'),
    ('scipy-seeklogo.png', RGBColor(0xE0, 0xEE, 0xE9), AGREE,
     'Reproduction', 'Kruskal–Wallis, Benjamini–Hochberg FDR'),
    ('statsmodels-logo-v2.svg', RGBColor(0xFD, 0xEE, 0xE0), RGBColor(0xA8, 0x5D, 0x14),
     'Meta-analysis', "Hedges' g, random-effects pooling, I²"),
    ('scikit-learn-seeklogo.png', RGBColor(0xFA, 0xE5, 0xE3), DISAGREE,
     'Classification', 'Random forest, leave-one-dataset-out'),
]

STAGE_H, ARROW_H = 1.58, 0.28
for i, (logo, tint, accent, label, detail) in enumerate(STAGES):
    rect(x, y, COL_W, STAGE_H, tint, MSO_SHAPE.ROUNDED_RECTANGLE)
    # Fit the logo in a fixed box: these range from 1:1 (python) to 3.4:1
    # (pandas), so constraining height alone lets the wide ones run under
    # the stage label.
    lp = asset(LOGOS / logo)
    la = Image.open(lp).size[0] / Image.open(lp).size[1]
    lh = min(STAGE_H - 0.42, 1.9 / la)
    image(lp, x + 0.40 + (1.9 - lh * la) / 2, y + (STAGE_H - lh) / 2, lh * la, lh)
    textbox(x + 2.75, y, COL_W - 3.2, STAGE_H,
            [[(label, SZ_STAGE, True, accent)],
             [(detail, SZ_STAGE - 4, False, INK)]],
            anchor=MSO_ANCHOR.MIDDLE, spacing=1.04, space_after=3)
    y += STAGE_H
    if i < len(STAGES) - 1:
        a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                   Inches(x + COL_W / 2 - 0.30), Inches(y + 0.04),
                                   Inches(0.60), Inches(ARROW_H - 0.08))
        a.fill.solid()
        a.fill.fore_color.rgb = RGBColor(0xA9, 0xB7, 0xC5)
        a.line.fill.background()
        a.shadow.inherit = False
        y += ARROW_H

close_section(y)
col_end[1] = y




# ==========================================================================
# COLUMN 2 — the statistics half
# ==========================================================================
x, y = COLS[1], CONTENT_TOP
y = section(x, y, COL_W, '3.  Counting hides disagreement', num=3)
y = takeaway(x, y, COL_W,
             'Illness means losing beneficial fermenters and gaining oral taxa — '
             'but mostly in one disease, and the studies disagree.')
y = figure(x, y, COL_W, 'fig10_effect_heatmap.png', 'Figure 2.',
           'Change in abundance per genus per disease, grouped by ecological '
           'role. Butyrate producers (green) are depleted; oral / opportunistic '
           'taxa (red) enriched. The purple strip is study disagreement — '
           'median I² 84% across the paper’s genera, 68% elsewhere.')

y += 0.10
y = section(x, y, COL_W, '4.  Is there a shared signal?', num=4)
y = takeaway(x, y, COL_W,
             'Studies of the same disease disagree — even on whether diversity rises or falls.')
y = figure(x, y, COL_W, 'fig12_dataset_panel.png', 'Figure 3.',
           'Each row is one dataset. Left: genera gained or lost by patients. '
           'Middle: change in Shannon diversity. Right: AUC when that dataset '
           'is held out. Note hiv_lozupone and hiv_noguerajulian: same '
           'disease, opposite directions, both p < 0.001.')
y += 0.40
REF_H = 3.30
rect(x, y, COL_W, REF_H, RGBColor(0xEE, 0xF2, 0xF7), MSO_SHAPE.ROUNDED_RECTANGLE)
textbox(x + 0.5, y + 0.32, COL_W - 4.6, REF_H - 0.64, [
    [('References & code', 26, True, NAVY)],
    [('Duvallet et al. Nat Commun 2017;8:1784   ·   Noguera-Julian et al. '
      'EBioMedicine 2016;5:135   ·   Hedges. J Educ Stat 1981;6:107   ·   '
      'Higgins & Thompson. Stat Med 2002;21:1539', 20, False, INK)],
    [('Acknowledgement.  ', 20, True, NAVY),
     ('KAUST Academy, the Ministry of Education, the Alagil Foundation and '
      'RZM Investment.', 20, False, INK)],
], spacing=1.06, space_after=6)
close_section(y)
col_end[2] = y + REF_H


# ==========================================================================
# COLUMN 3 — the models half, then conclusions
# ==========================================================================
x, y = COLS[2], CONTENT_TOP

y = findings_block(x, y, COL_W, 'Key findings', [
    ('Illness depletes fermenters, enriches oral taxa.',
     'butyrate producers fall and oral / opportunistic taxa rise — most '
     'strongly in C. difficile infection.'),
    ('Colorectal cancer has a real, transferable signature.',
     'oral anaerobes raised in all four cohorts; detected in 60 unseen '
     'patients (AUC 0.76).'),
    ('The HIV “signature” is a lifestyle confounder.',
     'the Prevotella–Bacteroides enterotype tracks risk group, not the virus.'),
    ('A shared signature is real only if the studies agree —',
     'counting significant results cannot tell you that.'),
], [
    'One processing pipeline throughout; transfer across labs untested. '
    'Only 5 of 11 diseases had enough cohorts to pool.',
])

y += 0.20
y = section(x, y, COL_W, '5.  Tested on people nobody has used', num=5)
y = takeaway(x, y, COL_W,
             'A disease-specific model transfers to an unseen cohort.')
y = figure(x, y, COL_W, 'fig5_heldout_validation.png', 'Figure 4.',
           'Sixty people from a cohort absent from the original paper, unseen '
           'by both models. Specialist AUC 0.763 [0.63, 0.88]; the general '
           'model manages 0.653.')

y += 0.14
y = section(x, y, COL_W, '6.  Why it transfers, and why it fails', num=6)
y = takeaway(x, y, COL_W,
             'Real biology survives technical variation. A confounder does not.')
y = figure(x, y, COL_W, 'fig7_crc_vs_hiv_mechanism.png', 'Figure 5.',
           'Per-study effect sizes. Colorectal cancer genera agree across four '
           'cohorts despite different 16S regions and kits; HIV genera reverse '
           'between cohorts.')
close_section(y)
col_end[3] = y




# ==========================================================================
for c in sorted(col_end):
    over = col_end[c] - CONTENT_BOT
    print(f'  column {c}: ends {col_end[c]:5.2f} / {CONTENT_BOT}   '
          + (f'OVERFLOWS by {over:.2f} in' if over > 0 else f'{-over:.2f} in spare'))

draw_section_panels()
prs.save(str(OUT))
print(f'wrote {OUT.name}  ({W} x {H} in, columns {COL_W:.2f} in)')
