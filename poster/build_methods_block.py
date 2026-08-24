"""Standalone Methods pipeline + glossary, as a separate PowerPoint.

    python build_methods_block.py   ->  methods_pipeline.pptx

The two blocks are built at the poster's column width (14.57 in) using the
poster's colours and fonts, so they can be copy-pasted straight into
metagenomics_poster.pptx at the right scale. This file does NOT touch the
poster itself.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'assets'
LOGOS = ASSETS / 'tool_logos'
CACHE = ASSETS / '.cache'
CACHE.mkdir(exist_ok=True)
OUT = HERE / 'methods_pipeline.pptx'

# --- poster palette (kept in sync with build_poster.py) -------------------
NAVY = RGBColor(0x14, 0x3C, 0x6A)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x50, 0x5B, 0x66)
VIOLET = RGBColor(0x5B, 0x4B, 0x8A)          # section 2 accent
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = 'Calibri'

COL_W = 14.57                                # a poster column
BAR = 46                                     # section-bar text size
STEP_TITLE = 27
STEP_BODY = 22
GLOSS_HEAD = 27
GLOSS = 21

prs = Presentation()
prs.slide_width = Inches(16.5)
prs.slide_height = Inches(30)
slide = prs.slides.add_slide(prs.slide_layouts[6])


# --------------------------------------------------------------------------
def rect(x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, line_w=1.0):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = 0.10
    return sh


def circle(x, y, d, fill, text):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y),
                                Inches(d), Inches(d))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.fill.background(); sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Emu(0)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(24); r.font.bold = True; r.font.name = FONT
    r.font.color.rgb = WHITE
    return sh


def textbox(x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
            spacing=1.04, space_after=6):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Emu(0)
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        p.space_after = Pt(space_after)
        for text, size, bold, colour in runs:
            r = p.add_run(); r.text = text
            r.font.size = Pt(size); r.font.bold = bold
            r.font.name = FONT; r.font.color.rgb = colour
    return tb


def asset(path):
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


def logo(path, x, y, box):
    """Fit a logo inside a square box, centred."""
    lp = asset(path)
    im = Image.open(lp); a = im.size[0] / im.size[1]
    if a >= 1:
        w = box; h = box / a
    else:
        h = box; w = box * a
    slide.shapes.add_picture(lp, Inches(x + (box - w) / 2),
                             Inches(y + (box - h) / 2), Inches(w), Inches(h))


def arrow(cx, y, h=0.55):
    a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(cx - 0.34),
                               Inches(y), Inches(0.68), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = RGBColor(0xA9, 0xB7, 0xC5)
    a.line.fill.background(); a.shadow.inherit = False


# ==========================================================================
# METHODS PIPELINE
# ==========================================================================
X0 = 0.8
y = 0.6

# section bar (matches the poster's section 2)
rect(X0, y, COL_W, 1.36, VIOLET)
textbox(X0 + 0.40, y, COL_W - 0.8, 1.36, [[('2.  Methods', BAR, True, WHITE)]],
        anchor=MSO_ANCHOR.MIDDLE)
y += 1.36 + 0.28

STEPS = [
    ('1', 'Data acquisition', RGBColor(0xE4, 0xEC, 0xF4), NAVY,
     ['python-seeklogo.png'],
     [[('MicrobiomeHD — 28 studies of 16S rRNA sequences, collapsed to '
        'genus. ', STEP_BODY, False, INK)],
      [('4,026 samples across 11 diseases.', STEP_BODY, True, NAVY)]]),
    ('2', 'Preprocessing', RGBColor(0xEC, 0xE6, 0xF3), VIOLET,
     ['pandas-seeklogo.png'],
     [[('Relative abundance, then centred log-ratio (CLR) so genera can be '
        'compared fairly.', STEP_BODY, False, INK)]]),
    ('3', 'Statistical analysis', RGBColor(0xE0, 0xEE, 0xE9),
     RGBColor(0x1B, 0x7F, 0x5F),
     ['scipy-seeklogo.png', 'statsmodels-logo-v2.svg'],
     [[('Reproduce ', STEP_BODY, True, INK),
       ('(Kruskal–Wallis, Benjamini–Hochberg FDR)  and  ',
        STEP_BODY, False, INK),
       ('pool ', STEP_BODY, True, INK),
       ('(Hedges’ g, random-effects, I²)', STEP_BODY, False, INK)],
      [('— to capture effect size and how much the studies disagree.',
        STEP_BODY, False, MUTED)]]),
    ('4', 'Machine learning', RGBColor(0xFA, 0xE5, 0xE3),
     RGBColor(0xC0, 0x39, 0x2B),
     ['scikit-learn-seeklogo.png'],
     [[('Random forest, leave-one-dataset-out — predict ', STEP_BODY, False, INK),
       ('sick vs. healthy', STEP_BODY, True, RGBColor(0xC0, 0x39, 0x2B)),
       (' from the microbiome, then test on a study never seen in training.',
        STEP_BODY, False, INK)]]),
]

STEP_H = 1.7
LOGO_BOX = 1.05
for i, (num, title, tint, accent, logos, body) in enumerate(STEPS):
    rect(X0, y, COL_W, STEP_H, tint, MSO_SHAPE.ROUNDED_RECTANGLE)
    circle(X0 + 0.40, y + (STEP_H - 0.85) / 2, 0.85, accent, num)
    # fixed-width logo zone so every step's title starts at the same x,
    # regardless of how many tool logos the step uses
    ZONE_X, ZONE_W = X0 + 1.5, 2.7
    box_i = min(LOGO_BOX, (ZONE_W - 0.25 * (len(logos) - 1)) / len(logos))
    total = box_i * len(logos) + 0.25 * (len(logos) - 1)
    lx = ZONE_X + (ZONE_W - total) / 2
    for lg in logos:
        logo(LOGOS / lg, lx, y + (STEP_H - box_i) / 2, box_i)
        lx += box_i + 0.25
    tx = ZONE_X + ZONE_W + 0.30
    textbox(tx, y, X0 + COL_W - tx - 0.4, STEP_H,
            [[(title, STEP_TITLE, True, accent)]] + body,
            anchor=MSO_ANCHOR.MIDDLE, spacing=1.05, space_after=6)
    y += STEP_H
    if i < len(STEPS) - 1:
        arrow(X0 + COL_W / 2, y + 0.03, 0.36)
        y += 0.36 + 0.06

# ==========================================================================
# GLOSSARY BOX
# ==========================================================================
y += 0.5
GLOSS_TERMS = [
    ('Hedges’ g', 'how big a difference is, in standard deviations '
     '(0.2 small · 0.5 moderate · 0.8 large).'),
    ('Random-effects pooling', 'combines studies while allowing each to have '
     'a slightly different true value.'),
    ('I²', 'the share of the variation between studies that is real '
     'disagreement, not chance (0% = agree · >75% = strongly disagree).'),
    ('CLR (centred log-ratio)', 'rescales percentages so one genus rising '
     'does not force the others to fall.'),
    ('q-value (FDR)', 'of everything called significant, the fraction expected '
     'to be a false positive (q < 0.05 = ~5%).'),
    ('AUC', 'the chance a patient scores higher than a healthy person '
     '(0.5 = coin flip · 1.0 = perfect).'),
]
def gloss_col(terms):
    return [[(t + '  —  ', GLOSS, True, NAVY), (d, GLOSS, False, INK)]
            for t, d in terms]

def est_h(paras, w):
    total = 0.0
    for runs in paras:
        text = ''.join(t for t, *_ in runs)
        size = max(s for _, s, *_ in runs)
        cpl = max(1, int(w * 72 / (size * 0.50)))
        total += max(1, -(-len(text) // cpl)) * size * 1.22 * 1.06 / 72 + 7 / 72
    return total

# two columns of three terms each
left_terms, right_terms = GLOSS_TERMS[:3], GLOSS_TERMS[3:]
col_w = (COL_W - 1.0 - 0.6) / 2
lh = max(est_h(gloss_col(left_terms), col_w), est_h(gloss_col(right_terms), col_w))
gh = 0.95 + lh + 0.4
rect(X0, y, COL_W, gh, RGBColor(0xEE, 0xF2, 0xF7), MSO_SHAPE.ROUNDED_RECTANGLE)
textbox(X0 + 0.5, y + 0.30, COL_W - 1.0, 0.7,
        [[('In plain words', GLOSS_HEAD, True, NAVY)]])
textbox(X0 + 0.5, y + 0.95, col_w, lh + 0.3, gloss_col(left_terms),
        spacing=1.06, space_after=7)
textbox(X0 + 0.5 + col_w + 0.6, y + 0.95, col_w, lh + 0.3,
        gloss_col(right_terms), spacing=1.06, space_after=7)
y += gh

prs.save(str(OUT))
print(f'wrote {OUT.name}   (pipeline + glossary, content width {COL_W} in, '
      f'used height {y:.1f} in)')
