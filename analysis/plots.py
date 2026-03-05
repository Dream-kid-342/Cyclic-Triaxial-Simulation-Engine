"""
analysis/plots.py
=================
Generates all 5 required output plots for the cyclic triaxial simulation.

Required outputs (per project specification):
  1. Pore Pressure Variation Graphs  (u/σ₃ vs N)
  2. Axial Strain Development        (εₐ% vs N)
  3. Stress-Strain Curves            (q vs εₐ% for each CSR)
  4. Effective Stress Paths          (p' vs q)
  5. Dynamic Strength Comparison     (CSR vs Nf — before & after erosion)
  Bonus: Particle Size Distribution Curves (from CT scan erosion data)
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")   # Non-interactive backend for file saving
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import config


# ───────────────────────────── STYLE CONSTANTS ────────────────────────────────
PRE_COLOR  = "#1a3c6e"   # Dark navy blue  — pre-erosion
POST_COLOR = "#c0392b"   # Deep red        — post-erosion
CSR_COLORS = ["#2196F3", "#FF9800", "#4CAF50", "#9C27B0"]   # Per CSR value
LINEWIDTH  = 1.8
ALPHA      = 0.85

def _setup_style():
    plt.rcParams.update({
        "font.family":       "DejaVu Sans",
        "font.size":         10,
        "axes.titlesize":    11,
        "axes.labelsize":    10,
        "axes.linewidth":    1.2,
        "axes.grid":         True,
        "grid.alpha":        0.3,
        "grid.linestyle":    "--",
        "legend.fontsize":   9,
        "figure.dpi":        config.PLOT_DPI,
        "savefig.bbox":      "tight",
        "savefig.dpi":       config.PLOT_DPI,
    })

def _label(csr): return f"CSR = {csr:.2f}"
def _kPa(pa):    return pa / 1e3


# ==============================================================================
# 1. PORE PRESSURE VARIATION  (u/σ₃ vs Cycles)
# ==============================================================================
def plot_pore_pressure(results: dict, save: bool = True) -> str:
    """
    Two-panel chart: pre-erosion (left) vs post-erosion (right)
    showing pore pressure ratio vs. number of cycles for all 4 CSR values.
    """
    _setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    fig.suptitle("Pore Pressure Ratio Development under Cyclic Loading\n"
                 "(Confining Pressure = 200 kPa | Undrained Conditions)",
                 fontsize=12, fontweight="bold", y=1.02)

    for ax, state, title_color in zip(axes, ["pre", "post"], [PRE_COLOR, POST_COLOR]):
        state_label = "Pre-Erosion" if state == "pre" else "Post-Erosion (300 kPa)"
        ax.set_title(state_label, color=title_color, fontweight="bold")

        for i, csr in enumerate(config.CSR_VALUES):
            r = results[state][csr]
            ax.plot(r.cycles, r.pore_pressure_ratio,
                    color=CSR_COLORS[i], lw=LINEWIDTH, alpha=ALPHA,
                    label=_label(csr))

        ax.axhline(y=1.0, color="red", lw=1.5, ls="--", alpha=0.7,
                   label="Liquefaction (u/σ₃=1.0)")
        ax.set_xlabel("Number of Loading Cycles  N")
        ax.set_ylabel("Pore Pressure Ratio  u/σ'₃")
        ax.set_ylim(0, 1.1)
        ax.legend(loc="upper left")
        ax.tick_params(direction="in")

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "01_pore_pressure.png")
    if save:
        plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# 2. AXIAL STRAIN DEVELOPMENT  (εₐ% vs Cycles)
# ==============================================================================
def plot_axial_strain(results: dict, save: bool = True) -> str:
    _setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    fig.suptitle("Axial Strain Development under Cyclic Loading\n"
                 "(Failure Criterion: 5% Single-Amplitude Axial Strain)",
                 fontsize=12, fontweight="bold", y=1.02)

    for ax, state, title_color in zip(axes, ["pre", "post"], [PRE_COLOR, POST_COLOR]):
        state_label = "Pre-Erosion" if state == "pre" else "Post-Erosion (300 kPa)"
        ax.set_title(state_label, color=title_color, fontweight="bold")

        for i, csr in enumerate(config.CSR_VALUES):
            r = results[state][csr]
            ax.plot(r.cycles, r.axial_strain * 100,
                    color=CSR_COLORS[i], lw=LINEWIDTH, alpha=ALPHA,
                    label=_label(csr))

        ax.axhline(y=5.0, color="red", lw=1.5, ls="--", alpha=0.7, label="Failure (5%)")
        ax.set_xlabel("Number of Loading Cycles  N")
        ax.set_ylabel("Axial Strain  εₐ (%)")
        ax.legend(loc="upper left")
        ax.tick_params(direction="in")

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "02_axial_strain.png")
    if save: plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# 3. STRESS-STRAIN CURVES  (Deviatoric Stress vs εₐ%)
# ==============================================================================
def plot_stress_strain(results: dict, save: bool = True) -> str:
    _setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    fig.suptitle("Stress-Strain Curves for Each CSR (200 kPa Confining Pressure)",
                 fontsize=12, fontweight="bold", y=1.02)

    for ax, state, title_color in zip(axes, ["pre", "post"], [PRE_COLOR, POST_COLOR]):
        state_label = "Pre-Erosion" if state == "pre" else "Post-Erosion"
        ax.set_title(state_label, color=title_color, fontweight="bold")

        for i, csr in enumerate(config.CSR_VALUES):
            r = results[state][csr]
            strain_pct = r.axial_strain * 100
            stress_kpa = _kPa(r.deviatoric_stress)
            ax.plot(strain_pct, stress_kpa,
                    color=CSR_COLORS[i], lw=LINEWIDTH, alpha=ALPHA,
                    label=_label(csr))

        ax.axvline(x=5.0, color="red", lw=1.2, ls="--", alpha=0.6, label="Failure (5%)")
        ax.set_xlabel("Axial Strain  εₐ (%)")
        ax.set_ylabel("Deviatoric Stress  q  (kPa)")
        ax.legend(loc="upper right")
        ax.tick_params(direction="in")

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "03_stress_strain.png")
    if save: plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# 4. EFFECTIVE STRESS PATHS  (p' vs q)
# ==============================================================================
def plot_effective_stress_path(results: dict, save: bool = True) -> str:
    _setup_style()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle("Effective Stress Paths (p'–q Diagram)\n"
                 "Showing Stress Path Migration Due to Pore Pressure Build-up",
                 fontsize=12, fontweight="bold", y=1.02)

    # Mohr-Coulomb failure line in p'-q space: q = M*p'  where M = 6sinφ/(3-sinφ)
    from config import PRE_EROSION, POST_EROSION

    for ax, state, title_color, params in zip(
            axes, ["pre", "post"], [PRE_COLOR, POST_COLOR],
            [PRE_EROSION, POST_EROSION]):

        state_label = "Pre-Erosion" if state == "pre" else "Post-Erosion"
        ax.set_title(state_label, color=title_color, fontweight="bold")

        phi_rad = np.radians(params["friction_angle_deg"])
        M = 6 * np.sin(phi_rad) / (3 - np.sin(phi_rad))

        p_range = np.linspace(0, _kPa(config.CONFINING_PRESSURE) * 1.5, 100)
        ax.plot(p_range, M * p_range, "r--", lw=1.5, alpha=0.7, label="Failure line (M-C)")

        # Mark initial stress state
        p0 = _kPa(config.CONFINING_PRESSURE)
        ax.scatter([p0], [0], s=80, color="black", zorder=5, label="Initial state")

        for i, csr in enumerate(config.CSR_VALUES):
            r = results[state][csr]
            p_kpa = _kPa(r.effective_p)
            q_kpa = _kPa(r.q_stress)
            ax.plot(p_kpa, q_kpa, color=CSR_COLORS[i], lw=LINEWIDTH,
                    alpha=ALPHA, label=_label(csr))
            # Mark end point
            ax.scatter([p_kpa[-1]], [q_kpa[-1]], s=50,
                       color=CSR_COLORS[i], zorder=5, marker="x")

        ax.set_xlabel("Mean Effective Stress  p'  (kPa)")
        ax.set_ylabel("Deviatoric Stress  q  (kPa)")
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
        ax.legend(loc="upper left", fontsize=8)
        ax.tick_params(direction="in")

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "04_effective_stress_path.png")
    if save: plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# 5. DYNAMIC STRENGTH COMPARISON  (CSR vs Nf)
# ==============================================================================
def plot_dynamic_strength(results: dict, save: bool = True) -> str:
    _setup_style()
    fig, ax = plt.subplots(figsize=(9, 6))

    nf_pre  = [results["pre"][csr].n_cycles  for csr in config.CSR_VALUES]
    nf_post = [results["post"][csr].n_cycles for csr in config.CSR_VALUES]

    ax.semilogy(config.CSR_VALUES, nf_pre,  "o-", color=PRE_COLOR,  lw=LINEWIDTH+0.5,
                markersize=8, label="Pre-Erosion")
    ax.semilogy(config.CSR_VALUES, nf_post, "s-", color=POST_COLOR, lw=LINEWIDTH+0.5,
                markersize=8, label="Post-Erosion (300 kPa)")

    # Shade the area between curves to highlight strength reduction
    ax.fill_between(config.CSR_VALUES, nf_pre, nf_post,
                    alpha=0.12, color="gray", label="Erosion effect")

    # Annotate the reduction at each CSR
    for csr, np_, npo in zip(config.CSR_VALUES, nf_pre, nf_post):
        reduction = (1 - npo / np_) * 100 if np_ > 0 else 0
        ax.annotate(f"−{reduction:.0f}%", xy=(csr, npo),
                    xytext=(csr + 0.003, npo * 1.4),
                    fontsize=8, color=POST_COLOR, ha="left")

    ax.set_xlabel("Cyclic Stress Ratio  (CSR = σd / 2σ₃)")
    ax.set_ylabel("Cycles to Failure  Nf  (log scale)")
    ax.set_title("Dynamic Strength Comparison: Before vs After Erosion\n"
                 "(Confining Pressure = 200 kPa | Failure = 5% Axial Strain)",
                 fontweight="bold")
    ax.legend()
    ax.tick_params(direction="in")
    ax.set_xlim(0.14, 0.32)

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "05_dynamic_strength.png")
    if save: plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# BONUS: PARTICLE SIZE DISTRIBUTION CURVES
# ==============================================================================
def plot_psd_curves(save: bool = True) -> str:
    from simulator.erosion import ErosionProcessor
    _setup_style()
    ep = ErosionProcessor()

    fig, ax = plt.subplots(figsize=(9, 6))

    d_pre,  p_pre  = ep.generate_psd_curve("pre")
    d_post, p_post = ep.generate_psd_curve("post")

    ax.semilogx(d_pre,  p_pre,  color=PRE_COLOR,  lw=LINEWIDTH+0.5,
                label="Pre-Erosion (original)", solid_capstyle="round")
    ax.semilogx(d_post, p_post, color=POST_COLOR, lw=LINEWIDTH+0.5,
                ls="--", label="Post-Erosion (300 kPa — fines removed)")

    ax.axvline(x=0.075, color="gray", ls=":", lw=1.2, alpha=0.7, label="0.075 mm (fine boundary)")
    ax.fill_betweenx([0, 100], 0.001, 0.075, alpha=0.07, color="blue", label="Fine particles region")

    ax.set_xlabel("Particle Diameter  d  (mm)")
    ax.set_ylabel("Percent Finer  (%)")
    ax.set_title("Particle Size Distribution — Before and After Erosion\n"
                 "(18% Fine Particles Removed by 300 kPa Water Pressure)",
                 fontweight="bold")
    ax.set_xlim(0.001, 5)
    ax.set_ylim(0, 100)
    ax.legend()
    ax.tick_params(direction="in")

    plt.tight_layout()
    path = os.path.join(config.PLOTS_DIR, "00_particle_size_distribution.png")
    if save: plt.savefig(path)
    plt.close()
    return path


# ==============================================================================
# GENERATE ALL PLOTS
# ==============================================================================
def generate_all_plots(results: dict) -> list:
    """Generate and save all required plots. Returns list of saved file paths."""
    os.makedirs(config.PLOTS_DIR, exist_ok=True)
    saved = []

    print("\n  Generating plots...")
    saved.append(plot_psd_curves())
    print("    [1/6] Particle Size Distribution  [done]")
    saved.append(plot_pore_pressure(results))
    print("    [2/6] Pore Pressure Development   [done]")
    saved.append(plot_axial_strain(results))
    print("    [3/6] Axial Strain Development    [done]")
    saved.append(plot_stress_strain(results))
    print("    [4/6] Stress-Strain Curves        [done]")
    saved.append(plot_effective_stress_path(results))
    print("    [5/6] Effective Stress Paths      [done]")
    saved.append(plot_dynamic_strength(results))
    print("    [6/6] Dynamic Strength Comparison [done]")

    return saved

