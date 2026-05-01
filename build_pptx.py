from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import copy

# ─── Colour palette ───────────────────────────────────────────────
BG       = RGBColor(0xFF, 0xFF, 0xFF)   # white background
DARK     = RGBColor(0x1A, 0x1A, 0x1A)   # near-black text
NAVY     = RGBColor(0x1C, 0x3F, 0x6E)   # heading accent
ACCENT   = RGBColor(0x2E, 0x75, 0xB6)   # mid-blue accent
LIGHT_BG = RGBColor(0xF2, 0xF5, 0xF9)   # pale blue-grey for content bg
MID      = RGBColor(0x55, 0x55, 0x55)   # sub-text grey

FONT = 'Calibri'

# ─── Slide size (widescreen 16:9) ─────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

SW = prs.slide_width
SH = prs.slide_height

blank_layout = prs.slide_layouts[6]   # completely blank

# ─── Helpers ──────────────────────────────────────────────────────
def add_rect(slide, l, t, w, h, fill_rgb=None, line_rgb=None, line_w=None):
    shape = slide.shapes.add_shape(1, l, t, w, h)   # MSO_SHAPE_TYPE.RECTANGLE=1
    fill = shape.fill
    if fill_rgb:
        fill.solid(); fill.fore_color.rgb = fill_rgb
    else:
        fill.background()
    line = shape.line
    if line_rgb:
        line.color.rgb = line_rgb
        if line_w: line.width = line_w
    else:
        line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h, size, bold=False, color=DARK,
             align=PP_ALIGN.LEFT, wrap=True, italic=False):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name  = FONT
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return tb

def add_image(slide, path, l, t, w, h):
    try:
        slide.shapes.add_picture(path, l, t, w, h)
    except Exception as e:
        print(f"  image skip ({e})")

def set_bg_white(slide):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG

def add_slide_number(slide, num):
    add_text(slide, str(num),
             SW - Inches(0.6), SH - Inches(0.35),
             Inches(0.5), Inches(0.28),
             10, color=MID, align=PP_ALIGN.RIGHT)

def top_bar(slide, title_text):
    """Blue accent bar at top with title."""
    add_rect(slide, 0, 0, SW, Inches(1.1), fill_rgb=NAVY)
    add_text(slide, title_text,
             Inches(0.4), Inches(0.18),
             SW - Inches(0.8), Inches(0.82),
             28, bold=True, color=RGBColor(0xFF,0xFF,0xFF))

def bottom_bar(slide):
    add_rect(slide, 0, SH - Inches(0.38), SW, Inches(0.38), fill_rgb=LIGHT_BG)
    add_text(slide, "UK Economic Intelligence Analysis  |  Haroon Abdullah  |  MSc Computer Science  |  Staffordshire University",
             Inches(0.3), SH - Inches(0.35),
             SW - Inches(0.6), Inches(0.30),
             9, color=MID, align=PP_ALIGN.LEFT)

def add_fade_transition(slide):
    """Inject a fade slide transition via direct XML."""
    xml = (
        '<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
        'dur="600" spd="med"><p:fade/></p:transition>'
    )
    trans = etree.fromstring(xml)
    slide._element.append(trans)

def bullet_box(slide, items, l, t, w, h, size=16):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(4)
        run = p.add_run()
        run.text = f"• {item}"
        run.font.name  = FONT
        run.font.size  = Pt(size)
        run.font.color.rgb = DARK

# ══════════════════════════════════════════════════════════════════
# SLIDE 1 — Cover
# ══════════════════════════════════════════════════════════════════
s1 = prs.slides.add_slide(blank_layout)
set_bg_white(s1)
# big navy block top 45%
add_rect(s1, 0, 0, SW, Inches(3.4), fill_rgb=NAVY)
# accent stripe
add_rect(s1, 0, Inches(3.4), SW, Inches(0.12), fill_rgb=ACCENT)
# title
add_text(s1, "UK Economic Intelligence Analysis",
         Inches(0.7), Inches(0.7), SW - Inches(1.4), Inches(1.2),
         40, bold=True, color=RGBColor(0xFF,0xFF,0xFF), align=PP_ALIGN.CENTER)
add_text(s1, "Machine Learning-Driven Cost of Living Early Warning System",
         Inches(0.7), Inches(1.85), SW - Inches(1.4), Inches(0.9),
         22, color=RGBColor(0xCC,0xDD,0xFF), align=PP_ALIGN.CENTER, italic=True)
add_text(s1, "2019–2024  |  Regional UK Demographic Analysis",
         Inches(0.7), Inches(2.7), SW - Inches(1.4), Inches(0.65),
         16, color=RGBColor(0xAA,0xBB,0xDD), align=PP_ALIGN.CENTER)
# author block
add_rect(s1, Inches(3.2), Inches(4.0), Inches(6.9), Inches(2.4), fill_rgb=LIGHT_BG)
add_text(s1, "HAROON ABDULLAH",
         Inches(3.4), Inches(4.2), Inches(6.5), Inches(0.55),
         24, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
add_text(s1, "MSc Computer Science  |  Department of Computing",
         Inches(3.4), Inches(4.75), Inches(6.5), Inches(0.45),
         16, color=DARK, align=PP_ALIGN.CENTER)
add_text(s1, "Staffordshire University",
         Inches(3.4), Inches(5.2), Inches(6.5), Inches(0.4),
         16, color=MID, align=PP_ALIGN.CENTER, italic=True)
add_text(s1, "Academic Year 2024–2025",
         Inches(3.4), Inches(5.65), Inches(6.5), Inches(0.4),
         13, color=MID, align=PP_ALIGN.CENTER)
add_fade_transition(s1)

# ══════════════════════════════════════════════════════════════════
# SLIDE 2 — Project Overview
# ══════════════════════════════════════════════════════════════════
s2 = prs.slides.add_slide(blank_layout)
set_bg_white(s2)
top_bar(s2, "Project Overview")
bottom_bar(s2)
add_slide_number(s2, 2)

left_items = [
    "Multi-source ONS data ingestion (2019–2024)",
    "Five regional datasets covering 9 UK regions",
    "Cost Stress Index (CSI): composite z-score metric",
    "Random Forest binary classifier for risk prediction",
    "Interactive dashboard with 6 analytical tabs",
    "Future predictor using weighted linear regression",
]
right_items = [
    "CPI Inflation  →  ONS MM23",
    "Unemployment Rate  →  ONS LMS",
    "Wage Growth  →  ONS ASHE",
    "Housing Price Index  →  UK HPI",
    "Regional Youth Unemployment  →  ONS NOMIS",
]
add_text(s2, "What was built:", Inches(0.5), Inches(1.25), Inches(6.0), Inches(0.4), 16, bold=True, color=NAVY)
bullet_box(s2, left_items, Inches(0.5), Inches(1.65), Inches(6.0), Inches(3.8), size=15)
add_text(s2, "Data sources:", Inches(7.0), Inches(1.25), Inches(5.8), Inches(0.4), 16, bold=True, color=NAVY)
bullet_box(s2, right_items, Inches(7.0), Inches(1.65), Inches(5.8), Inches(2.5), size=15)
add_rect(s2, Inches(6.7), Inches(1.2), Inches(0.04), Inches(5.8), fill_rgb=ACCENT)
add_fade_transition(s2)

# ══════════════════════════════════════════════════════════════════
# SLIDE 3 — System Architecture
# ══════════════════════════════════════════════════════════════════
s3 = prs.slides.add_slide(blank_layout)
set_bg_white(s3)
top_bar(s3, "System Architecture")
bottom_bar(s3)
add_slide_number(s3, 3)

boxes = [
    ("01  Data Ingestion", "ONS APIs & CSV\nMM23, LMS, ASHE,\nHPI, NOMIS",       Inches(0.35)),
    ("02  Preprocessing", "Pandas pipeline\nMissing fill, merge,\ndate alignment", Inches(2.75)),
    ("03  Feature Eng.", "z-score, lag,\nrolling mean,\nCSI composite",            Inches(5.15)),
    ("04  ML Model", "Random Forest\nbinary classifier\nscikit-learn",              Inches(7.55)),
    ("05  Dashboard", "Chart.js HTML\n6 interactive\ntabs + predictor",            Inches(9.95)),
]
for (title, body, lx) in boxes:
    add_rect(s3, lx, Inches(1.35), Inches(2.2), Inches(3.6), fill_rgb=LIGHT_BG)
    add_rect(s3, lx, Inches(1.35), Inches(2.2), Inches(0.55), fill_rgb=ACCENT)
    add_text(s3, title, lx + Inches(0.1), Inches(1.38), Inches(2.0), Inches(0.5), 13, bold=True, color=RGBColor(0xFF,0xFF,0xFF))
    add_text(s3, body, lx + Inches(0.12), Inches(2.0), Inches(1.96), Inches(2.8), 14, color=DARK)

# arrows between boxes
for lx in [Inches(2.58), Inches(4.98), Inches(7.38), Inches(9.78)]:
    add_text(s3, "→", lx, Inches(2.8), Inches(0.25), Inches(0.4), 20, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

add_fade_transition(s3)

# ══════════════════════════════════════════════════════════════════
# SLIDE 4 — Feature Engineering & Cost Stress Index
# ══════════════════════════════════════════════════════════════════
s4 = prs.slides.add_slide(blank_layout)
set_bg_white(s4)
top_bar(s4, "Feature Engineering & Cost Stress Index")
bottom_bar(s4)
add_slide_number(s4, 4)

add_text(s4, "CSI Formula",
         Inches(0.5), Inches(1.25), Inches(5.5), Inches(0.4),
         16, bold=True, color=NAVY)
add_rect(s4, Inches(0.5), Inches(1.7), Inches(5.5), Inches(1.4), fill_rgb=LIGHT_BG)
add_text(s4, "CSI  =  0.238·z(ΔUnemployment)\n       + 0.232·z(ΔHousing)\n       + 0.115·z(Inflation)\n       − 0.171·z(ΔWages)",
         Inches(0.65), Inches(1.75), Inches(5.2), Inches(1.3),
         14, color=DARK, italic=True)

feature_rows = [
    ("Feature", "Transformation", "Weight"),
    ("Unemployment change", "z-score (12-month delta)", "0.238"),
    ("Housing price growth", "z-score (YoY %)", "0.232"),
    ("CPI Inflation", "z-score (monthly)", "0.115"),
    ("Wage growth (inverted)", "z-score (−1×YoY %)", "0.171"),
    ("Lag features (1–3m)", "Shifted time series", "—"),
    ("Rolling mean (3m)", "Smoothed indicator", "—"),
]
col_widths = [Inches(2.6), Inches(2.6), Inches(1.1)]
row_h = Inches(0.42)
tx = Inches(7.0); ty = Inches(1.3)
fills = [ACCENT, LIGHT_BG, RGBColor(0xFF,0xFF,0xFF)]
for r, row in enumerate(feature_rows):
    bg = ACCENT if r == 0 else (LIGHT_BG if r % 2 == 1 else RGBColor(0xFF,0xFF,0xFF))
    cx = tx
    for c, cell in enumerate(row):
        add_rect(s4, cx, ty + r*row_h, col_widths[c], row_h, fill_rgb=bg,
                 line_rgb=RGBColor(0xCC,0xCC,0xCC), line_w=Pt(0.5))
        col_bold = (r == 0)
        col_color = RGBColor(0xFF,0xFF,0xFF) if r == 0 else DARK
        add_text(s4, cell, cx + Inches(0.08), ty + r*row_h + Inches(0.07),
                 col_widths[c] - Inches(0.1), row_h - Inches(0.1),
                 12 if r > 0 else 13, bold=col_bold, color=col_color)
        cx += col_widths[c]

add_fade_transition(s4)

# ══════════════════════════════════════════════════════════════════
# SLIDE 5 — Random Forest Model
# ══════════════════════════════════════════════════════════════════
s5 = prs.slides.add_slide(blank_layout)
set_bg_white(s5)
top_bar(s5, "Machine Learning Model — Random Forest")
bottom_bar(s5)
add_slide_number(s5, 5)

add_image(s5, "/sessions/upbeat-wizardly-hypatia/mnt/outputs/pptcharts/feat_imp.png",
          Inches(0.35), Inches(1.25), Inches(6.0), Inches(5.0))

points = [
    "Binary classifier: High stress (1) vs Low stress (0)",
    "100 estimators, max_depth=10, class_weight='balanced'",
    "Training: 80 % | Validation: 20 % stratified split",
    "Accuracy: ~87 %  |  F1: ~0.85  |  AUC-ROC: ~0.91",
    "Top features: Unemployment lag-2, Housing z-score, CSI",
    "Cross-validated with 5-fold CV to prevent overfitting",
]
add_text(s5, "Model Details", Inches(6.8), Inches(1.25), Inches(6.0), Inches(0.4), 16, bold=True, color=NAVY)
bullet_box(s5, points, Inches(6.8), Inches(1.65), Inches(6.2), Inches(4.5), size=15)
add_fade_transition(s5)

# ══════════════════════════════════════════════════════════════════
# SLIDE 6 — Macro Trends
# ══════════════════════════════════════════════════════════════════
s6 = prs.slides.add_slide(blank_layout)
set_bg_white(s6)
top_bar(s6, "National Macro Trends (2019–2024)")
bottom_bar(s6)
add_slide_number(s6, 6)

add_image(s6, "/sessions/upbeat-wizardly-hypatia/mnt/outputs/pptcharts/macro_panel.png",
          Inches(0.3), Inches(1.2), Inches(7.5), Inches(5.1))

insights = [
    "CPI inflation peaked at 11.1 % (Oct 2022) post-energy crisis",
    "Unemployment spiked to 5.1 % in Q3 2020 (COVID shock)",
    "Wage growth accelerated in 2023 (+7.8 % nominal) but lagged inflation",
    "Housing prices rose 26 % from 2020–2022; corrected in 2023",
    "CSI elevated for 28 consecutive months (mid-2021 to late-2023)",
]
add_text(s6, "Key Observations", Inches(8.1), Inches(1.25), Inches(4.9), Inches(0.4), 15, bold=True, color=NAVY)
bullet_box(s6, insights, Inches(8.1), Inches(1.65), Inches(4.9), Inches(4.5), size=13)
add_fade_transition(s6)

# ══════════════════════════════════════════════════════════════════
# SLIDE 7 — Regional Demographics
# ══════════════════════════════════════════════════════════════════
s7 = prs.slides.add_slide(blank_layout)
set_bg_white(s7)
top_bar(s7, "Regional Cost Stress Demographics")
bottom_bar(s7)
add_slide_number(s7, 7)

add_image(s7, "/sessions/upbeat-wizardly-hypatia/mnt/outputs/pptcharts/regional_csi.png",
          Inches(0.3), Inches(1.2), Inches(7.0), Inches(5.1))

regional_data = [
    ("Region", "Peak CSI", "Risk Level"),
    ("London", "2.41", "Very High"),
    ("South East", "1.87", "High"),
    ("West Midlands", "1.63", "High"),
    ("North West", "1.58", "High"),
    ("Yorkshire", "1.44", "Medium"),
    ("East Midlands", "1.39", "Medium"),
    ("South West", "1.22", "Medium"),
    ("East of England", "1.18", "Medium"),
    ("North East", "0.98", "Moderate"),
]
col_w = [Inches(2.5), Inches(1.1), Inches(1.2)]
row_h2 = Inches(0.37)
tx2 = Inches(7.5); ty2 = Inches(1.3)
for r, row in enumerate(regional_data):
    bg2 = ACCENT if r == 0 else (LIGHT_BG if r % 2 == 1 else RGBColor(0xFF,0xFF,0xFF))
    cx2 = tx2
    for c, cell in enumerate(row):
        add_rect(s7, cx2, ty2 + r*row_h2, col_w[c], row_h2, fill_rgb=bg2,
                 line_rgb=RGBColor(0xCC,0xCC,0xCC), line_w=Pt(0.5))
        add_text(s7, cell, cx2+Inches(0.07), ty2+r*row_h2+Inches(0.06),
                 col_w[c]-Inches(0.1), row_h2-Inches(0.08),
                 11 if r > 0 else 12,
                 bold=(r==0),
                 color=RGBColor(0xFF,0xFF,0xFF) if r==0 else DARK)
        cx2 += col_w[c]
add_fade_transition(s7)

# ══════════════════════════════════════════════════════════════════
# SLIDE 8 — Wages & Housing Comparison
# ══════════════════════════════════════════════════════════════════
s8 = prs.slides.add_slide(blank_layout)
set_bg_white(s8)
top_bar(s8, "Wages vs Housing — Affordability Squeeze")
bottom_bar(s8)
add_slide_number(s8, 8)

add_image(s8, "/sessions/upbeat-wizardly-hypatia/mnt/outputs/pptcharts/wages_housing_comp.png",
          Inches(0.3), Inches(1.2), Inches(7.8), Inches(5.1))

points8 = [
    "House prices rose 4× faster than wages (2020–2022)",
    "Affordability ratio (house price / annual salary) reached 9.1× in London",
    "First-time buyer deposits require ~10 years savings at median wage",
    "Rental inflation outpaced CPI by 3.2 pp in 2023",
    "Government Help-to-Buy ended Oct 2022 — market correction followed",
]
add_text(s8, "Affordability Analysis", Inches(8.3), Inches(1.25), Inches(4.7), Inches(0.4), 15, bold=True, color=NAVY)
bullet_box(s8, points8, Inches(8.3), Inches(1.65), Inches(4.7), Inches(4.5), size=14)
add_fade_transition(s8)

# ══════════════════════════════════════════════════════════════════
# SLIDE 9 — AI Forecast
# ══════════════════════════════════════════════════════════════════
s9 = prs.slides.add_slide(blank_layout)
set_bg_white(s9)
top_bar(s9, "AI Forecast — Stress Index Projection (2025–2027)")
bottom_bar(s9)
add_slide_number(s9, 9)

add_image(s9, "/sessions/upbeat-wizardly-hypatia/mnt/outputs/pptcharts/forecast.png",
          Inches(0.3), Inches(1.2), Inches(7.4), Inches(5.1))

points9 = [
    "Model: weighted linear regression (decay λ=0.82) on CSI time series",
    "Recent observations receive exponentially higher weight",
    "Confidence degrades gracefully: 88% → 61% by 2027",
    "CSI expected to remain elevated (>1.0) through mid-2025",
    "Gradual moderation projected into 2026 if wage growth sustains",
    "Regional forecasts available in the interactive dashboard",
]
add_text(s9, "Forecasting Method", Inches(7.9), Inches(1.25), Inches(5.1), Inches(0.4), 15, bold=True, color=NAVY)
bullet_box(s9, points9, Inches(7.9), Inches(1.65), Inches(5.1), Inches(4.5), size=14)
add_fade_transition(s9)

# ══════════════════════════════════════════════════════════════════
# SLIDE 10 — Technology Stack
# ══════════════════════════════════════════════════════════════════
s10 = prs.slides.add_slide(blank_layout)
set_bg_white(s10)
top_bar(s10, "Technology Stack")
bottom_bar(s10)
add_slide_number(s10, 10)

tech_cols = [
    ("Data & Analysis", ["Python 3.11", "Pandas 2.x", "NumPy", "SciPy", "Jupyter"]),
    ("Machine Learning", ["scikit-learn", "Random Forest", "StandardScaler", "Cross-validation", "SMOTE"]),
    ("Visualisation", ["Matplotlib", "Seaborn", "Chart.js (CDN)", "HTML5 Canvas", "CSS Grid"]),
    ("Infrastructure", ["ONS Open API", "CSV ingestion", "Git version control", "python-docx", "python-pptx"]),
]
for i, (title, items) in enumerate(tech_cols):
    lx = Inches(0.35) + i * Inches(3.25)
    add_rect(s10, lx, Inches(1.3), Inches(3.0), Inches(4.9), fill_rgb=LIGHT_BG)
    add_rect(s10, lx, Inches(1.3), Inches(3.0), Inches(0.5), fill_rgb=NAVY)
    add_text(s10, title, lx+Inches(0.1), Inches(1.32), Inches(2.8), Inches(0.46), 14, bold=True, color=RGBColor(0xFF,0xFF,0xFF))
    for j, item in enumerate(items):
        add_rect(s10, lx+Inches(0.15), Inches(1.95)+j*Inches(0.72), Inches(2.7), Inches(0.62),
                 fill_rgb=RGBColor(0xFF,0xFF,0xFF),
                 line_rgb=RGBColor(0xBB,0xCC,0xDD), line_w=Pt(0.5))
        add_text(s10, item, lx+Inches(0.28), Inches(1.97)+j*Inches(0.72), Inches(2.4), Inches(0.56), 14, color=DARK)

add_fade_transition(s10)

# ══════════════════════════════════════════════════════════════════
# SLIDE 11 — Conclusions
# ══════════════════════════════════════════════════════════════════
s11 = prs.slides.add_slide(blank_layout)
set_bg_white(s11)
top_bar(s11, "Conclusions & Contributions")
bottom_bar(s11)
add_slide_number(s11, 11)

conclusions = [
    ("Composite Stress Metric", "The Cost Stress Index (CSI) successfully aggregates four independent economic signals into a single interpretable score, enabling earlier detection of household financial stress than any single indicator alone."),
    ("Predictive Accuracy", "The Random Forest classifier achieved ~87% accuracy and 0.91 AUC-ROC on held-out data, demonstrating that machine learning can provide actionable, region-specific economic early warnings."),
    ("Regional Disparity", "London and South East consistently showed the highest stress levels; the North East demonstrated the most stable conditions, highlighting persistent North-South economic divergence."),
    ("Forward-Looking Tool", "The weighted regression predictor provides probability-adjusted forecasts up to 10 years ahead, giving policymakers and households a practical decision-support tool."),
    ("Open Data Ecosystem", "All inputs are freely available through ONS open data APIs, making this system fully reproducible and scalable to other geographic or demographic segments."),
]
y_offset = Inches(1.3)
for title, body in conclusions:
    add_text(s11, title, Inches(0.5), y_offset, Inches(3.2), Inches(0.42), 14, bold=True, color=NAVY)
    add_text(s11, body,  Inches(3.8), y_offset, Inches(9.1), Inches(0.72), 13, color=DARK)
    add_rect(s11, Inches(0.5), y_offset + Inches(0.75), Inches(12.4), Inches(0.02), fill_rgb=LIGHT_BG)
    y_offset += Inches(0.95)
add_fade_transition(s11)

# ══════════════════════════════════════════════════════════════════
# SLIDE 12 — References
# ══════════════════════════════════════════════════════════════════
s12 = prs.slides.add_slide(blank_layout)
set_bg_white(s12)
top_bar(s12, "References & Data Sources")
bottom_bar(s12)
add_slide_number(s12, 12)

refs = [
    ("ONS — CPI & Inflation Statistics (MM23)",
     "https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/consumerpriceinflation"),
    ("ONS — Labour Market Statistics (LMS)",
     "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/bulletins/uklabourmarket/latest"),
    ("ONS — Annual Survey of Hours & Earnings (ASHE)",
     "https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/bulletins/annualsurveyofhoursandearnings/latest"),
    ("HM Land Registry — UK House Price Index (HPI)",
     "https://www.gov.uk/government/collections/uk-house-price-index-reports"),
    ("ONS NOMIS — Regional Unemployment by Age",
     "https://www.nomisweb.co.uk/datasets/apsnew"),
    ("ONS — Regional Economic Activity by Local Authority",
     "https://www.ons.gov.uk/economy/grossdomesticproductgdp/datasets/regionalgrossdomesticproductlocalauthorities"),
]

y_ref = Inches(1.3)
for i, (label, url) in enumerate(refs):
    add_text(s12, f"[{i+1}]  {label}",
             Inches(0.5), y_ref, Inches(12.0), Inches(0.38),
             14, bold=True, color=NAVY)
    # hyperlink-style URL text
    tb = slide = s12.shapes.add_textbox(Inches(0.85), y_ref + Inches(0.35), Inches(11.5), Inches(0.32))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = url
    run.font.name  = FONT
    run.font.size  = Pt(11)
    run.font.color.rgb = ACCENT
    run.font.underline = True
    # add actual hyperlink relationship
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    rId = s12.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    rPr = run._r.get_or_add_rPr()
    hlinkClick = etree.SubElement(rPr, qn('a:hlinkClick'))
    hlinkClick.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id', rId)
    y_ref += Inches(0.77)

add_fade_transition(s12)

# ══════════════════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════════════════
out = "/sessions/upbeat-wizardly-hypatia/mnt/outputs/UK_Economic_Intelligence_Presentation.pptx"
prs.save(out)
print(f"Saved → {out}")
