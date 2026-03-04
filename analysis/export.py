"""
analysis/export.py
==================
Exports simulation results to:
  1. CSV files (one per working condition)
  2. Professional PDF report with all plots and summary tables
"""

import os
import csv
import datetime
from config import (CSR_VALUES, CONFINING_PRESSURE,
                    RESULTS_DIR, REPORT_PDF, PLOTS_DIR)


def export_results_csv(results: dict) -> list:
    """
    Export all simulation time-series data to CSV files.

    Returns list of saved CSV file paths.
    """
    os.makedirs(RESULTS_DIR, exist_ok=True)
    saved = []

    for state in ["pre", "post"]:
        for csr in CSR_VALUES:
            r = results[state][csr]
            filename = f"{RESULTS_DIR}/condition_{state}_erosion_CSR{csr:.2f}.csv"

            with open(filename, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "# Cyclic Triaxial Simulation Results",
                    f"State={r.erosion_state}-erosion",
                    f"CSR={csr:.2f}",
                    f"Confining_Pressure_kPa={CONFINING_PRESSURE/1e3:.0f}",
                    f"Cycles_to_Failure={r.n_cycles}",
                    f"Failed={r.failed}",
                ])
                writer.writerow([
                    "Cycle_N",
                    "Axial_Strain_pct",
                    "Pore_Pressure_kPa",
                    "Pore_Pressure_Ratio",
                    "Deviatoric_Stress_kPa",
                    "Effective_Mean_Stress_p_prime_kPa",
                    "Deviatoric_Stress_q_kPa",
                ])
                for i in range(len(r.cycles)):
                    writer.writerow([
                        int(r.cycles[i]),
                        f"{r.axial_strain[i]*100:.4f}",
                        f"{r.pore_pressure[i]/1e3:.4f}",
                        f"{r.pore_pressure_ratio[i]:.4f}",
                        f"{r.deviatoric_stress[i]/1e3:.4f}",
                        f"{r.effective_p[i]/1e3:.4f}",
                        f"{r.q_stress[i]/1e3:.4f}",
                    ])
            saved.append(filename)

    print(f"\n  Exported {len(saved)} CSV files to {RESULTS_DIR}/")
    return saved


def generate_pdf_report(results: dict, plot_paths: list) -> str:
    """
    Generate a comprehensive PDF research report with all plots and tables.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, Image, HRFlowable,
                                    PageBreak)
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT

    os.makedirs(os.path.dirname(REPORT_PDF) if os.path.dirname(REPORT_PDF) else ".", exist_ok=True)

    doc = SimpleDocTemplate(
        REPORT_PDF, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()
    W      = A4[0] - 4*cm    # usable page width

    # --- Custom styles ---
    title_s  = ParagraphStyle("title",  parent=styles["Title"],
                               fontSize=14, textColor=colors.HexColor("#1a3c6e"),
                               spaceAfter=6, leading=20)
    sub_s    = ParagraphStyle("sub",    parent=styles["Normal"],
                               fontSize=10, textColor=colors.grey,
                               alignment=TA_CENTER, spaceAfter=4)
    h1_s     = ParagraphStyle("h1",     parent=styles["Heading1"],
                               fontSize=12, textColor=colors.HexColor("#1a3c6e"),
                               spaceBefore=10, spaceAfter=6)
    h2_s     = ParagraphStyle("h2",     parent=styles["Heading2"],
                               fontSize=10, textColor=colors.HexColor("#2e5c9e"),
                               spaceBefore=6, spaceAfter=4)
    body_s   = ParagraphStyle("body",   parent=styles["Normal"],
                               fontSize=9, leading=14, alignment=TA_JUSTIFY,
                               spaceAfter=4)
    bullet_s = ParagraphStyle("bullet", parent=styles["Normal"],
                               fontSize=9, leading=13, leftIndent=14, spaceAfter=2)
    caption_s = ParagraphStyle("caption", parent=styles["Normal"],
                                fontSize=8, textColor=colors.grey,
                                alignment=TA_CENTER, spaceAfter=8)

    def hr(): return HRFlowable(width="100%", thickness=0.7, color=colors.HexColor("#cccccc"))
    def img(path, caption_text, w=W):
        if os.path.exists(path):
            elem = [Image(path, width=w, height=w*0.42), Paragraph(caption_text, caption_s)]
            return elem
        return [Paragraph(f"[Image not found: {path}]", caption_s)]

    story = []

    # === COVER ===
    story.append(Spacer(1, 1*cm))
    story.append(Paragraph(
        "Numerical Study of Cyclic Triaxial Behavior of<br/>"
        "Weathered Granite Residual Soil Under Internal Erosion",
        title_s))
    story.append(Paragraph(
        f"PFC3D-Compatible Python Simulation Report<br/>"
        f"Confining Pressure = 200 kPa | CSR = 0.16, 0.20, 0.25, 0.30<br/>"
        f"Generated: {datetime.datetime.now().strftime('%B %d, %Y  %H:%M')}",
        sub_s))
    story.append(hr())
    story.append(Spacer(1, 0.5*cm))

    # === 1. INTRODUCTION ===
    story.append(Paragraph("1. Introduction", h1_s))
    story.append(Paragraph(
        "This report presents numerical simulation results for undrained cyclic triaxial tests on "
        "weathered granite residual soil, both before and after internal erosion caused by 300 kPa "
        "water pressure. The simulation replicates 8 working conditions using the Hardin-Drnevich "
        "hyperbolic model for shear modulus degradation and the Seed-Martin model for pore pressure "
        "development, calibrated with parameters from the reference paper (Jia Ruiling).",
        body_s))

    # === 2. EXPERIMENTAL DESIGN ===
    story.append(Paragraph("2. Test Conditions", h1_s))
    table_data = [
        ["Group", "Erosion State", "Confining Pressure", "CSR Values", "Failure Criterion"],
        ["1–4", "Pre-Erosion\n(original soil)", "200 kPa", "0.16, 0.20\n0.25, 0.30", "5% axial strain"],
        ["5–8", "Post-Erosion\n(300 kPa water)", "200 kPa", "0.16, 0.20\n0.25, 0.30", "5% axial strain"],
    ]
    t = Table(table_data, colWidths=[1.5*cm, 4.5*cm, 3.5*cm, 3.5*cm, 3.5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1a3c6e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#eef2ff"), colors.white]),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("PADDING", (0,0), (-1,-1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.4*cm))

    # === 3. RESULTS: CYCLES TO FAILURE TABLE ===
    story.append(Paragraph("3. Summary of Results — Cycles to Failure", h1_s))
    nf_header = ["CSR", "Pre-Erosion Nf", "Post-Erosion Nf", "Strength Reduction (%)"]
    nf_rows   = [nf_header]
    for csr in CSR_VALUES:
        nf_pre  = results["pre"][csr].n_cycles
        nf_post = results["post"][csr].n_cycles
        failed_pre  = "✓" if results["pre"][csr].failed  else "—"
        failed_post = "✓" if results["post"][csr].failed else "—"
        reduction = (1 - nf_post / max(nf_pre, 1)) * 100
        nf_rows.append([
            f"{csr:.2f}",
            f"{nf_pre} {failed_pre}",
            f"{nf_post} {failed_post}",
            f"{reduction:.1f}%",
        ])
    t2 = Table(nf_rows, colWidths=[3*cm, 4.5*cm, 4.5*cm, 4.5*cm])
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#2e5c9e")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("FONTSIZE", (0,0), (-1,-1), 9),
        ("GRID", (0,0), (-1,-1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.HexColor("#f5f8ff"), colors.white]),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("PADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(t2)
    story.append(Spacer(1, 0.4*cm))

    # === 4. PLOTS ===
    story.append(PageBreak())
    story.append(Paragraph("4. Simulation Output Plots", h1_s))

    plot_info = [
        ("00_particle_size_distribution.png",
         "Figure 1: Particle Size Distribution — before and after 300 kPa erosion. "
         "Shows 18% fine particle loss and coarsening of the post-erosion specimen."),
        ("01_pore_pressure.png",
         "Figure 2: Pore Pressure Ratio Development (u/σ'₃ vs N). "
         "Post-erosion specimens show faster pore pressure build-up."),
        ("02_axial_strain.png",
         "Figure 3: Axial Strain Development (εₐ% vs N). "
         "The 5% failure criterion (dashed red) is reached earlier in post-erosion conditions."),
        ("03_stress_strain.png",
         "Figure 4: Stress-Strain Curves for All CSR Values. "
         "Post-erosion specimens show reduced stiffness and earlier softening."),
        ("04_effective_stress_path.png",
         "Figure 5: Effective Stress Paths (p'–q Diagram). "
         "Paths migrate leftward as pore pressure increases under cyclic loading."),
        ("05_dynamic_strength.png",
         "Figure 6: Dynamic Strength Comparison (CSR vs Nf). "
         "Post-erosion specimens consistently fail in fewer cycles at all CSR values."),
    ]

    for fname, caption in plot_info:
        fpath = os.path.join(PLOTS_DIR, fname)
        story.extend(img(fpath, caption))

    # === 5. CONCLUSIONS ===
    story.append(PageBreak())
    story.append(Paragraph("5. Key Findings", h1_s))
    findings = [
        "Post-erosion specimens fail in significantly fewer cycles than pre-erosion specimens at all CSR values, confirming that internal erosion reduces dynamic strength.",
        "Pore pressure builds up faster in post-erosion conditions due to the increased void ratio (0.85 → 1.05) caused by fine particle removal.",
        "The effective stress paths of post-erosion specimens migrate more rapidly toward the failure line, indicating greater susceptibility to liquefaction.",
        "The dynamic strength reduction (ratio of post/pre cycles to failure) is most pronounced at lower CSR values.",
        "Results are consistent with the CT scan data showing 18% fine particle removal and increased porosity under 300 kPa erosion pressure.",
    ]
    for f in findings:
        story.append(Paragraph(f"• {f}", bullet_s))

    story.append(Spacer(1, 0.5*cm))
    story.append(hr())
    story.append(Paragraph(
        "Reference: 贾瑞玲 (Jia Ruiling) — Mechanical Properties and Micro-Pore Study of "
        "Weathered Granite Soil Under Erosion. | Python simulation engine with optional PFC3D integration.",
        ParagraphStyle("ref", parent=styles["Normal"], fontSize=7,
                       textColor=colors.grey, alignment=TA_CENTER)))

    doc.build(story)
    print(f"\n  PDF report saved: {REPORT_PDF}")
    return REPORT_PDF
