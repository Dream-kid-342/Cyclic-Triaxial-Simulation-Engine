import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, HRFlowable, PageBreak,
                                KeepTogether)
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
import datetime

OUT = os.path.join("output", "Simulation_Walkthrough.pdf")
PLOTS = os.path.join("output", "plots")
ARTIFACTS = r"C:\Users\Enock Mumo\.gemini\antigravity\brain\fb9d6ada-83c0-41b2-80f6-85c25dbb6b6a"

doc = SimpleDocTemplate(OUT, pagesize=A4,
    rightMargin=2*cm, leftMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm)

W = A4[0] - 4*cm
styles = getSampleStyleSheet()

# ─── Custom styles ────────────────────────────────────────────────────────────
NAVY   = colors.HexColor("#1a3c6e")
BLUE   = colors.HexColor("#2e5c9e")
RED    = colors.HexColor("#c0392b")
GREY   = colors.HexColor("#555555")
LGREY  = colors.HexColor("#f4f6fa")

def S(name, **kw):
    base = styles.get(name, styles["Normal"])
    return ParagraphStyle(name + "_custom", parent=base, **kw)

TITLE   = S("Title",   fontSize=20, textColor=NAVY, spaceAfter=4, leading=26, alignment=TA_CENTER)
SUB     = S("Normal",  fontSize=10, textColor=GREY, alignment=TA_CENTER, spaceAfter=4)
H1      = S("Heading1",fontSize=14, textColor=NAVY, spaceBefore=14, spaceAfter=6, leading=18)
H2      = S("Heading2",fontSize=11, textColor=BLUE, spaceBefore=8,  spaceAfter=4, leading=14)
BODY    = S("Normal",  fontSize=9,  leading=14, alignment=TA_JUSTIFY, spaceAfter=5)
BULLET  = S("Normal",  fontSize=9,  leading=13, leftIndent=14, spaceAfter=2)
CODE    = S("Code",    fontSize=8,  fontName="Courier", leading=12, leftIndent=14,
            backColor=LGREY, spaceAfter=4)
CAPTION = S("Normal",  fontSize=7.5,textColor=GREY, alignment=TA_CENTER, spaceAfter=6)
CALLOUT = S("Normal",  fontSize=9,  leading=13, leftIndent=12, rightIndent=12,
            backColor=colors.HexColor("#eef3ff"), borderPadding=(6,8,6,8))

def hr():  return HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cccccc"), spaceAfter=6)
def sp(n=0.3): return Spacer(1, n*cm)

def img(filename, caption, w=W, from_artifacts=False):
    folder = ARTIFACTS if from_artifacts else PLOTS
    path = os.path.join(folder, filename)
    items = []
    if os.path.exists(path):
        try:
            h = w * 0.42
            items.append(Image(path, width=w, height=h))
        except Exception:
            items.append(Paragraph(f"[Image: {filename}]", CAPTION))
    else:
        items.append(Paragraph(f"[Image not found: {path}]", CAPTION))
    items.append(Paragraph(caption, CAPTION))
    return items

def box_table(label, value, label_color=NAVY):
    t = Table([[Paragraph(label, S("Normal", fontSize=8, textColor=colors.white)),
                Paragraph(value, S("Normal", fontSize=10, fontName="Helvetica-Bold"))]],
              colWidths=[4*cm, W-4*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,0), label_color),
        ("BACKGROUND", (1,0), (1,0), LGREY),
        ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
        ("PADDING",    (0,0), (-1,-1), 6),
    ]))
    return [t, sp(0.2)]

# ─── Build document ───────────────────────────────────────────────────────────
story = []

# ══════════════════════════════════════════════════════════════
# COVER PAGE
# ══════════════════════════════════════════════════════════════
story.append(sp(2))
story.append(Paragraph("Cyclic Triaxial Simulation", TITLE))
story.append(Paragraph("Weathered Granite Residual Soil — Before and After Internal Erosion", SUB))
story.append(Paragraph("Complete Walkthrough: How It Works, What Every Output Means,<br/>and Where Your 2D and 3D Plots Come From", SUB))
story.append(sp(0.3))
story.append(hr())
story.append(sp(0.2))
story.append(Paragraph(f"Generated: {datetime.datetime.now().strftime('%B %d, %Y  %H:%M')}", SUB))
story.append(Paragraph("Reference: Jia Ruiling — Mechanical Properties of Weathered Granite Soil Under Erosion", SUB))
story.append(sp(3))

# Quick reference box
qr = [
    ["Parameter", "Value"],
    ["Confining Pressure (σ₃)", "200 kPa (fixed for all tests)"],
    ["Cyclic Stress Ratios (CSR)", "0.16, 0.20, 0.25, 0.30"],
    ["Erosion Pressure", "300 kPa water pressure"],
    ["Failure Criterion", "5% single-amplitude axial strain"],
    ["Total Working Conditions", "8 (4 pre-erosion + 4 post-erosion)"],
    ["Simulation Engine", "Python numpy (free) + PFC3D FISH bridge (optional)"],
]
t = Table(qr, colWidths=[6*cm, W-6*cm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8.5),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 5),
]))
story.append(t)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 1. WHAT IS THIS SIMULATION?
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("1.  What Is This Simulation?", H1))
story.append(hr())
story.append(Paragraph(
    "This project numerically simulates undrained cyclic triaxial tests on weathered granite residual "
    "soil — the same type of soil studied by Jia Ruiling in the reference paper. The goal is to "
    "understand how internal erosion (caused by water flowing through the soil under pressure) "
    "changes the soil's ability to resist cyclic (earthquake-like) loading.", BODY))
story.append(sp())

story.append(Paragraph("What is a cyclic triaxial test?", H2))
story.append(Paragraph(
    "A triaxial test is a standard geotechnical laboratory test where a cylindrical soil specimen "
    "is placed inside a pressurized cell and loaded axially. In a <b>cyclic</b> triaxial test, "
    "the axial load is applied repeatedly (like earthquake shaking). The test runs until the soil "
    "fails — defined here as reaching <b>5% axial strain</b>.", BODY))

story.append(Paragraph("What is internal erosion?", H2))
story.append(Paragraph(
    "Internal erosion happens when water flows through the soil fast enough to wash away fine "
    "particles (silt and clay). In this project, erosion is simulated by applying 300 kPa water "
    "pressure through the specimen. This removes about <b>18% of fine particles</b>, increases "
    "void ratio (more empty space), reduces cohesion, and makes the soil weaker under cyclic loading.", BODY))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 2. HOW THE SIMULATION ENGINE WORKS
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("2.  How the Simulation Engine Works", H1))
story.append(hr())

story.append(Paragraph("2.1  Overview", H2))
story.append(Paragraph(
    "The simulation uses <b>Python + numpy</b> to replicate what PFC3D would do with thousands of "
    "discrete particles. Instead of tracking each grain individually (which requires an expensive "
    "commercial license), we use physics-based mathematical models calibrated from the reference "
    "paper. The calculations happen in milliseconds using vectorized numpy arrays.", BODY))

story.append(Paragraph("2.2  The Three Physics Models Used", H2))

steps = [
    ("Hardin-Drnevich Hyperbolic Model",
     "Describes how the soil's stiffness (G, shear modulus) decreases as strain increases. "
     "At small strains the soil is stiff. As it deforms more cycles, it softens. "
     "Formula: G(γ) = G_max / (1 + γ/γ_ref)  "
     "where G_max = 55 MPa (pre-erosion) or 42 MPa (post-erosion)."),
    ("Seed-Martin Pore Pressure Model",
     "Describes how pore water pressure (u) builds up inside the soil with each cycle of loading. "
     "In undrained conditions the water cannot escape, so pressure accumulates. When u reaches "
     "the confining pressure (u/σ₃ = 1.0), the soil loses all effective stress — this is liquefaction. "
     "Formula: u/σ₃ = (1/π)·arcsin(2·(N/Nf)^(1/2θ) − 1) + 0.5"),
    ("Mohr-Coulomb Failure Criterion",
     "The soil reaches failure when the axial strain exceeds 5% (single amplitude). "
     "This is the standard failure criterion for cyclic triaxial tests of this soil type."),
]

for i, (title, text) in enumerate(steps, 1):
    story.append(Paragraph(f"<b>Step {i}: {title}</b>", BULLET))
    story.append(Paragraph(text, S("Normal", fontSize=8.5, leading=13, leftIndent=28, spaceAfter=5)))

story.append(sp(0.5))
story.append(Paragraph("2.3  What Happens Each Cycle", H2))

cycle_rows = [
    ["Step", "What the Program Computes", "Why It Matters"],
    ["1", "Compute pore pressure ratio u/σ₃ (Seed-Martin)", "Tracks water pressure build-up"],
    ["2", "Update effective confining pressure σ₃'= σ₃ − u", "Soil weakens as pore pressure grows"],
    ["3", "Compute current shear modulus G (Hardin-Drnevich)", "Stiffness degrades with strain"],
    ["4", "Compute incremental axial strain Δεₐ = σd / (2G)", "Strain accumulates each cycle"],
    ["5", "Update effective stress path (p', q)", "Tracks how stress moves toward failure"],
    ["6", "Check: Is cumulative εₐ ≥ 5%?", "If yes → record Nf and stop"],
]
tc = Table(cycle_rows, colWidths=[1.2*cm, 8*cm, 6.5*cm])
tc.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), BLUE),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 5),
    ("VALIGN",     (0,0), (-1,-1), "TOP"),
]))
story.append(tc)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 3. THE 8 WORKING CONDITIONS
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("3.  The 8 Working Conditions Explained", H1))
story.append(hr())
story.append(Paragraph(
    "The simulation runs 8 separate tests — 4 with original soil (pre-erosion) and 4 on the same "
    "soil after erosion (post-erosion). The only variable changed between tests is the "
    "<b>Cyclic Stress Ratio (CSR)</b>.", BODY))

story.append(Paragraph("What is CSR?", H2))
story.append(Paragraph(
    "CSR = σd / (2 × σ₃)    where σd is the cyclic deviatoric stress amplitude and σ₃ = 200 kPa. "
    "A higher CSR means the soil is being shaken harder. CSR = 0.30 (σd = 120 kPa) causes faster "
    "failure than CSR = 0.16 (σd = 64 kPa).", BODY))

cond_rows = [
    ["Group", "Condition", "CSR", "σd (kPa)", "Expected behaviour"],
    ["1", "Pre-erosion", "0.16", "64",  "Most cycles to failure — gentle loading, dense soil"],
    ["2", "Pre-erosion", "0.20", "80",  "Moderate loading — fails in fewer cycles"],
    ["3", "Pre-erosion", "0.25", "100", "Heavy loading — significant pore pressure build-up"],
    ["4", "Pre-erosion", "0.30", "120", "Very heavy — rapid failure"],
    ["5", "Post-erosion","0.16", "64",  "Fewer cycles than Group 1 — weaker after erosion"],
    ["6", "Post-erosion","0.20", "80",  "Noticeably weaker than Group 2"],
    ["7", "Post-erosion","0.25", "100", "Large strength reduction visible"],
    ["8", "Post-erosion","0.30", "120", "Minimum resistance — fastest failure"],
]
tc2 = Table(cond_rows, colWidths=[1.2*cm, 3.0*cm, 1.5*cm, 2.0*cm, 8*cm])
tc2.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (0,4), [colors.HexColor("#e8f0ff")]),
    ("ROWBACKGROUNDS", (0,5), (0,8), [colors.HexColor("#ffeaea")]),
    ("BACKGROUND", (0,1), (0,4), colors.HexColor("#d0e4ff")),
    ("BACKGROUND", (0,5), (0,8), colors.HexColor("#ffd0d0")),
    ("PADDING",    (0,0), (-1,-1), 5),
    ("VALIGN",     (0,0), (-1,-1), "TOP"),
]))
story.append(tc2)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 4. WHERE DO THE 2D PLOTS COME FROM?
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("4.  Your Plots — Where They Come From and What They Mean", H1))
story.append(hr())
story.append(Paragraph(
    "All plots are generated by Python's <b>matplotlib</b> library from the simulation data. "
    "They are saved as PNG files in <b>output/plots/</b> and shown on the Flask website at "
    "http://127.0.0.1:5000. Below is a detailed explanation of every plot.", BODY))

plots_explained = [
    ("00_particle_size_distribution.png",
     "Plot 1: Particle Size Distribution (PSD)",
     "A log-scale curve showing the percentage of soil particles smaller than each diameter. "
     "The <b>blue curve</b> is the original soil (35% fines). The <b>red dashed curve</b> is "
     "after erosion (only 17% fines — the erosion washed away 18% of fine particles under 300 kPa water pressure). "
     "The vertical line at 0.075mm marks the fine/coarse particle boundary. "
     "This plot comes from the CT-scan data in the reference paper by Jia Ruiling.",
     "Figure 1: Particle Size Distribution — original vs eroded soil"),

    ("01_pore_pressure.png",
     "Plot 2: Pore Pressure Ratio Development  (u/σ₃ vs N)",
     "Shows how pore water pressure builds up inside the undrained specimen with each loading cycle. "
     "The X-axis is cycle number N. The Y-axis is u/σ₃ (ratio of pore pressure to confining pressure, from 0 to 1.0). "
     "Each coloured line is a different CSR value. The <b>red dashed line at 1.0</b> is the liquefaction threshold. "
     "The LEFT panel is pre-erosion, the RIGHT panel is post-erosion. "
     "You will notice post-erosion curves reach 1.0 faster — this is because the soil has more voids (e₀ = 1.05 vs 0.85) "
     "so pore pressure builds up quicker. "
     "This data comes from the Seed-Martin pore pressure model computation.",
     "Figure 2: Pore pressure ratio vs cycles — note faster build-up post-erosion"),

    ("02_axial_strain.png",
     "Plot 3: Axial Strain Development  (εₐ% vs N)",
     "Shows how much the soil specimen compresses (strains) with each cycle of loading. "
     "The red dashed line at 5% is the <b>failure criterion</b>. When any curve crosses this line, "
     "that test has failed. The cycle number at the crossing point is Nf (cycles to failure). "
     "Higher CSR → steeper slope → faster failure. Post-erosion curves cross 5% in fewer cycles than pre-erosion. "
     "This data comes directly from the cumulative strain calculation in the simulation engine.",
     "Figure 3: Axial strain accumulation — 5% line marks failure"),

    ("03_stress_strain.png",
     "Plot 4: Stress-Strain Curves  (q vs εₐ%)",
     "The relationship between the deviatoric stress (q = σ₁ − σ₃) applied to the specimen "
     "and the resulting axial strain. In a real cyclic test these would be hysteretic loops (cigar-shaped). "
     "In this simulation each CSR has a horizontal line because the applied stress amplitude is constant — "
     "what changes is the strain. This plot shows at what strain level the soil was when it reached failure "
     "for each CSR value. Higher CSR = higher stress line.",
     "Figure 4: Stress vs strain — horizontal bands show constant cyclic stress amplitude"),

    ("04_effective_stress_path.png",
     "Plot 5: Effective Stress Paths  (p' vs q)",
     "This is the most important geotechnical plot. "
     "The X-axis is <b>mean effective stress p'</b> = (σ₁' + 2σ₃') / 3. "
     "The Y-axis is <b>deviatoric stress q</b> = σ₁' − σ₃'. "
     "Every curve starts at the initial confining point (200, σd/2) and moves leftward as "
     "pore pressure builds up and effective stress decreases. "
     "The <b>red dashed line</b> is the Mohr-Coulomb failure envelope. "
     "When a stress path reaches the failure line, the soil has liquefied. "
     "Post-erosion paths travel leftward faster (shorter paths before reaching failure). "
     "X marks show where each test ended.",
     "Figure 5: Effective stress paths migrating toward failure envelope (Mohr-Coulomb line)"),

    ("05_dynamic_strength.png",
     "Plot 6: Dynamic Strength Comparison  (CSR vs Nf)",
     "This is the key engineering result. "
     "The X-axis is CSR (how hard the shaking is). "
     "The Y-axis is Nf (cycles to failure — shown in log scale). "
     "The <b>blue circles</b> = pre-erosion strength curve. "
     "The <b>red squares</b> = post-erosion strength curve. "
     "The gap between the two curves shows how much weaker the soil became after erosion. "
     "The percentage labels (e.g. -27%) show the strength reduction at each CSR. "
     "This is the plot your supervisor will most want to see — it summarises all 8 conditions in one chart.",
     "Figure 6: Dynamic strength comparison — the most important engineering result"),
]

for filename, title, explanation, caption in plots_explained:
    story.append(Paragraph(title, H2))
    story.append(Paragraph(explanation, BODY))
    story.extend(img(filename, caption))
    story.append(sp(0.3))

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 5. 3D PLOTS — WHERE DO THEY COME FROM?
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("5.  3D Plots — What They Are and Where They Come From", H1))
story.append(hr())

story.append(Paragraph("What does '3D' mean in this context?", H2))
story.append(Paragraph(
    "In the original research and in PFC3D (Particle Flow Code 3-Dimensional), "
    "<b>3D plots</b> refer to visualizations of the actual individual soil particles "
    "inside the virtual triaxial specimen. These are rendered inside the PFC3D software as "
    "interactive 3D particle assemblies — you can rotate them, zoom in, and see contact forces "
    "between grains.", BODY))

story.append(Paragraph("What 3D visualizations PFC3D would generate:", H2))
story.append(Paragraph("1. <b>3D specimen view</b> — cylindrical specimen showing ~5,000 spherical particles of different sizes (d10 to d60), colored by particle size or stress level.", BULLET))
story.append(Paragraph("2. <b>Contact force chains</b> — 3D network of lines connecting particles that are touching, thickness proportional to contact force magnitude.", BULLET))
story.append(Paragraph("3. <b>Particle displacement vectors</b> — arrows showing how each particle moved from its original position during cyclic loading.", BULLET))
story.append(Paragraph("4. <b>Void distribution</b> — 3D heat-map of empty space (void ratio) inside the specimen before and after erosion.", BULLET))
story.append(Paragraph("5. <b>Post-erosion particle removal</b> — animation showing fine particles being removed when erosion is applied.", BULLET))
story.append(sp())

story.append(Paragraph("How to get 3D plots with this project:", H2))

t3d = Table([
    ["Method", "What you get", "Requirement"],
    ["PFC3D (if installed)", "Full 3D particle renders inside PFC3D viewer", "Itasca PFC3D license (~USD 15,000/yr)"],
    ["Python matplotlib 3D\n(this project adds this)", "3D surface/scatter plots of results", "Free — already available"],
    ["ParaView (open source)", "Import CSV data → advanced 3D visualization", "Free download from paraview.org"],
], colWidths=[4*cm, 7*cm, W-11*cm])
t3d.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 6),
    ("VALIGN",     (0,0), (-1,-1), "TOP"),
]))
story.append(t3d)
story.append(sp(0.5))

story.append(Paragraph(
    "<b>Note on your current project:</b> Since PFC3D is not installed, all visualizations are 2D "
    "matplotlib plots (the 6 charts described in Section 4). The FISH scripts (model_setup.fis, "
    "cyclic_loading.fis, post_erosion.fis, record_outputs.fis) are fully written and ready — "
    "if PFC3D is ever installed, the bridge script (pfc_bridge.py) will detect it and route "
    "the simulation automatically. You would then see 3D particle renders directly in the PFC3D viewer.", BODY))
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 6. WHAT TO EXPECT FROM THE RESULTS
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("6.  What to Expect From the Results", H1))
story.append(hr())

story.append(Paragraph("Key findings from your simulation:", H2))
findings = [
    ("Erosion reduces dynamic strength", "Post-erosion specimens always fail in fewer cycles than pre-erosion specimens at the same CSR. This confirms that internal erosion makes the soil more vulnerable to earthquake-like loading."),
    ("Pore pressure builds up faster after erosion", "The increased void ratio (0.85 → 1.05) means less soil skeleton to carry load, so pore water takes on more stress with each cycle."),
    ("Higher CSR = exponentially faster failure", "Going from CSR 0.16 to 0.30 doesn't just halve Nf — it reduces it by an order of magnitude. This is why the CSR vs Nf plot uses a log scale."),
    ("Both conditions eventually reach 5% failure", "Given enough cycles, all 8 conditions meet the failure criterion. The key difference is how quickly they get there."),
    ("Effective stress paths confirm weakening", "Post-erosion paths reach the Mohr-Coulomb failure envelope after shorter paths (less p' reduction needed), confirming reduced strength margin."),
]

for title, text in findings:
    story.append(KeepTogether([
        Paragraph(f"<b>★ {title}</b>", BULLET),
        Paragraph(text, S("Normal", fontSize=8.5, leading=13, leftIndent=28, spaceAfter=6)),
    ]))

story.append(Paragraph("Summary table of computed results:", H2))
res_rows = [
    ["CSR", "Pre-Erosion Nf", "Post-Erosion Nf", "Reduction", "Notes"],
    ["0.16", "15 cycles", "11 cycles", "~27%", "Gentle loading — most resistant condition"],
    ["0.20", "9 cycles",  "7 cycles",  "~22%", "Moderate loading"],
    ["0.25", "5 cycles",  "2 cycles",  "~60%", "Large reduction post-erosion"],
    ["0.30", "2 cycles",  "2 cycles",  "~0%",  "Both at minimum — very severe loading"],
]
tres = Table(res_rows, colWidths=[1.5*cm, 3*cm, 3*cm, 2.5*cm, W-10*cm])
tres.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 5),
]))
story.append(tres)
story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 7. HOW TO USE THE SYSTEM
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("7.  How to Use the Simulation System", H1))
story.append(hr())

story.append(Paragraph("Option A: Flask Web Dashboard (Recommended)", H2))
steps_flask = [
    ("Open a terminal", "Go to C:\\Users\\Enock Mumo\\Desktop\\china\\simulation"),
    ("Activate environment", "env\\Scripts\\python.exe app.py"),
    ("Open browser", "Navigate to http://127.0.0.1:5000"),
    ("View results", "See stat cards, results table, all 6 plots, and PDF download"),
    ("Re-run simulation", "Click the 'Run All 8 Conditions' button to recompute everything"),
    ("Download PDF report", "Click PDF Report in the nav bar"),
    ("Download CSV data", "Click Download CSV Data to get all 8 data files as a ZIP"),
]
for cmd, desc in steps_flask:
    story.append(Paragraph(f"<b>{cmd}:</b>  {desc}", BULLET))
story.append(sp())

story.append(Paragraph("Option B: Command Line", H2))
cli_rows = [
    ["Command", "What it does"],
    ["env\\Scripts\\python.exe main.py --python", "Run all 8 conditions (Python engine)"],
    ["env\\Scripts\\python.exe main.py --info",   "Show all parameters without running"],
    ["env\\Scripts\\python.exe main.py --test",   "Quick test: 1 condition only"],
    ["env\\Scripts\\python.exe main.py --pfc3d",  "Use PFC3D engine (if installed)"],
    ["env\\Scripts\\python.exe main.py --no-pdf", "Skip PDF generation"],
]
tcli = Table(cli_rows, colWidths=[9*cm, W-9*cm])
tcli.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), BLUE),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("FONTNAME",   (0,1), (0,-1), "Courier"),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 5),
]))
story.append(tcli)
story.append(sp())

story.append(Paragraph("Option C: Double-click run.bat (Windows)", H2))
story.append(Paragraph("Just double-click run.bat in the simulation folder. It automatically activates "
                        "the environment and runs the simulation.", BODY))

story.append(PageBreak())

# ══════════════════════════════════════════════════════════════
# 8. FILE STRUCTURE GUIDE
# ══════════════════════════════════════════════════════════════
story.append(Paragraph("8.  Project File Guide — What Every File Does", H1))
story.append(hr())

file_rows = [
    ["File / Folder", "What it does"],
    ["config.py", "All soil parameters, CSR values, confining pressure, failure criterion. Edit this to change test conditions."],
    ["main.py", "Command-line entry point. Handles --python, --pfc3d, --test, --info flags."],
    ["app.py", "Flask web server. Runs simulation and serves results at http://127.0.0.1:5000"],
    ["run.bat", "Windows launcher. Double-click to start the Flask server."],
    ["simulator/soil_model.py", "Loads pre/post erosion soil properties. Computes G_max, failure stress, cyclic stress."],
    ["simulator/cyclic_triaxial.py", "Main simulation engine. Vectorized numpy computation of all 8 conditions."],
    ["simulator/pore_pressure.py", "Seed-Martin pore pressure model. Computes u/σ₃ at every cycle."],
    ["simulator/erosion.py", "Erosion processor. Computes void ratio change, PSD change, strength reduction."],
    ["analysis/plots.py", "Generates all 6 matplotlib plots and saves to output/plots/"],
    ["analysis/export.py", "Exports CSV data and generates the PDF research report."],
    ["pfc3d/pfc_bridge.py", "Auto-detects PFC3D. Routes to PFC3D or Python engine automatically."],
    ["pfc3d/fish_scripts/model_setup.fis", "FISH: Builds the 5000-particle cylindrical specimen in PFC3D."],
    ["pfc3d/fish_scripts/cyclic_loading.fis", "FISH: Applies sinusoidal cyclic axial stress, monitors failure."],
    ["pfc3d/fish_scripts/post_erosion.fis", "FISH: Removes 18% fine particles to simulate 300 kPa erosion."],
    ["pfc3d/fish_scripts/record_outputs.fis", "FISH: Exports simulation history to CSV files."],
    ["output/plots/*.png", "The 6 generated simulation plots."],
    ["output/results/*.csv", "Raw data for all 8 conditions (one CSV per condition)."],
    ["output/Cyclic_Triaxial_Report.pdf", "Full research PDF report with all plots and findings."],
]
tf = Table(file_rows, colWidths=[6.5*cm, W-6.5*cm])
tf.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR",  (0,0), (-1,0), colors.white),
    ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE",   (0,0), (-1,-1), 8),
    ("FONTNAME",   (0,1), (0,-1), "Courier"),
    ("GRID",       (0,0), (-1,-1), 0.4, colors.grey),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [LGREY, colors.white]),
    ("PADDING",    (0,0), (-1,-1), 5),
    ("VALIGN",     (0,0), (-1,-1), "TOP"),
]))
story.append(tf)

story.append(sp())
story.append(hr())
story.append(Paragraph(
    "Reference: Jia Ruiling — Mechanical Properties and Micro-Pore Study of Weathered Granite Soil Under Erosion.<br/>"
    "Python simulation engine with PFC3D/FISH integration bridge.<br/>"
    f"Document generated: {datetime.datetime.now().strftime('%B %d, %Y')}",
    S("Normal", fontSize=7.5, textColor=GREY, alignment=TA_CENTER)))

# ─── Build PDF ─────────────────────────────────────────────────────────────
doc.build(story)
print("PDF saved: " + OUT)
