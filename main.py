"""
main.py
=======
Entry point for the Cyclic Triaxial Simulation of
Weathered Granite Residual Soil (Before and After Erosion).

Software: Python (free) with optional PFC3D 6.0 integration

Usage:
    python main.py                  # Run all 8 conditions (auto-detect engine)
    python main.py --python         # Force Python engine (numpy/scipy)
    python main.py --pfc3d          # Force PFC3D engine (requires license)
    python main.py --verbose        # Show detailed cycle-by-cycle output
    python main.py --test           # Quick sanity test (1 condition)
    python main.py --info           # Show engine/parameter info only
"""

import os
import sys
import time
import argparse

# Ensure import paths work from project root
sys.path.insert(0, os.path.dirname(__file__))


def print_banner():
    print("""
==================================================================
     CYCLIC TRIAXIAL SIMULATION OF WEATHERED GRANITE SOIL         
          Dynamic Behavior Under Internal Erosion                 
==================================================================
  Erosion States : Pre-erosion + Post-erosion (300 kPa water)     
  CSR Values     : 0.16,  0.20,  0.25,  0.30                      
  Confining Pr.  : 200 kPa  (constant, all groups)                
  Failure Crit.  : 5% Single-Amplitude Axial Strain               
  Ref. Paper     : Jia Ruiling -- Weathered Granite DEM   
==================================================================
""")


def parse_args():
    parser = argparse.ArgumentParser(
        description="PFC3D-Compatible Cyclic Triaxial Simulation (Python)")
    parser.add_argument("--python",  action="store_true",
                        help="Force Python simulation engine")
    parser.add_argument("--pfc3d",   action="store_true",
                        help="Force PFC3D engine (requires Itasca installation)")
    parser.add_argument("--verbose", action="store_true",
                        help="Print detailed cycle-by-cycle output")
    parser.add_argument("--test",    action="store_true",
                        help="Quick test: run 1 condition only")
    parser.add_argument("--info",    action="store_true",
                        help="Show engine and parameter info, then exit")
    parser.add_argument("--no-pdf",  action="store_true",
                        help="Skip PDF report generation")
    return parser.parse_args()


def check_dependencies() -> bool:
    """Check that all required Python packages are installed."""
    required = {
        "numpy":      "numpy",
        "scipy":      "scipy",
        "matplotlib": "matplotlib",
        "pandas":     "pandas",
        "reportlab":  "reportlab",
    }
    missing = []
    for pkg, import_name in required.items():
        try:
            __import__(import_name)
        except ImportError:
            missing.append(pkg)

    if missing:
        print(f"\n  ❌ Missing packages: {', '.join(missing)}")
        print(f"  Run: pip install {' '.join(missing)}\n")
        return False
    return True


def main():
    print_banner()
    args = parse_args()

    # --- Dependency check ---
    if not check_dependencies():
        print("  Install missing packages and try again.")
        sys.exit(1)

    # --- Ensure output dirs exist ---
    from config import RESULTS_DIR, PLOTS_DIR, OUTPUT_DIR
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(PLOTS_DIR,   exist_ok=True)

    # --- Detect PFC3D ---
    from pfc3d.pfc_bridge import PFC3DBridge
    bridge = PFC3DBridge()

    print(f"  Engine status: {bridge.status_message()}")

    if args.info:
        from config import (CSR_VALUES, CONFINING_PRESSURE, FAILURE_STRAIN,
                            EROSION_PRESSURE, PRE_EROSION, POST_EROSION)
        print(f"""
  ── Simulation Parameters ───────────────────────────────
  Confining Pressure : {CONFINING_PRESSURE/1e3:.0f} kPa
  CSR Values         : {CSR_VALUES}
  Erosion Pressure   : {EROSION_PRESSURE/1e3:.0f} kPa
  Failure Criterion  : {FAILURE_STRAIN*100:.0f}% axial strain

  Pre-Erosion Soil:
    Void ratio     : {PRE_EROSION['void_ratio']}
    Friction angle : {PRE_EROSION['friction_angle_deg']}°
    G_max          : {PRE_EROSION['G_max']/1e6:.0f} MPa

  Post-Erosion Soil (after 300kPa water):
    Void ratio     : {POST_EROSION['void_ratio']}
    Friction angle : {POST_EROSION['friction_angle_deg']}°
    G_max          : {POST_EROSION['G_max']/1e6:.0f} MPa
    Fines removed  : {POST_EROSION['eroded_fine_fraction']*100:.0f}%
  ──────────────────────────────────────────────────────
""")
        return

    # --- Erosion Summary ---
    from simulator.erosion import ErosionProcessor
    ep = ErosionProcessor()
    print(ep.summary())

    # --- Quick test mode ---
    if args.test:
        print("  Running quick test (pre-erosion, CSR=0.20)...")
        from simulator.soil_model import SoilModel
        from simulator.cyclic_triaxial import CyclicTriaxialSimulator
        soil = SoilModel("pre")
        sim  = CyclicTriaxialSimulator(soil, 0.20, verbose=True)
        r    = sim.run()
        print(f"\n  Test complete: Nf={r.n_cycles}, "
              f"max_strain={r.axial_strain[-1]*100:.2f}%, failed={r.failed}")
        return

    # --- Run Simulations ---
    start = time.time()

    if args.pfc3d and not bridge.is_available:
        print("\n  ❌ PFC3D not found. Use --python flag instead.\n")
        sys.exit(1)

    if args.python:
        from simulator.cyclic_triaxial import run_all_conditions
        results = run_all_conditions(verbose=args.verbose)
    elif args.pfc3d:
        results = bridge._run_via_itasca_api(args.verbose)
    else:
        # Auto-detect
        results = bridge.run_all(verbose=args.verbose)

    elapsed = time.time() - start
    print(f"\n  All 8 conditions simulated in {elapsed:.1f}s")

    # --- Export CSV ---
    from analysis.export import export_results_csv
    export_results_csv(results)

    # --- Generate Plots ---
    from analysis.plots import generate_all_plots
    plot_paths = generate_all_plots(results)

    # --- Generate PDF Report ---
    if not args.no_pdf:
        from analysis.export import generate_pdf_report
        pdf_path = generate_pdf_report(results, plot_paths)
        print(f"\n  ✓ PDF Report: {os.path.abspath(pdf_path)}")
    else:
        pdf_path = None

    # --- Final Summary Table ---
    from config import CSR_VALUES
    print(f"""
  ── Results Summary ─────────────────────────────────────
  {'CSR':<8} {'Pre-Erosion Nf':>16} {'Post-Erosion Nf':>16} {'Reduction':>12}
  {'─'*52}""")
    for csr in CSR_VALUES:
        nf_pre  = results["pre"][csr].n_cycles
        nf_post = results["post"][csr].n_cycles
        failed_p = "✓" if results["pre"][csr].failed  else "—"
        failed_q = "✓" if results["post"][csr].failed else "—"
        reduction = (1 - nf_post/max(nf_pre,1)) * 100
        print(f"  {csr:<8.2f} {nf_pre:>12} {failed_p:<4} {nf_post:>12} {failed_q:<4} {reduction:>8.1f}%")
    print(f"""  {'─'*52}
  ✓  = Reached 5% failure strain
  ──────────────────────────────────────────────────────
  Plots saved  : {os.path.abspath(PLOTS_DIR)}
  CSVs saved   : {os.path.abspath(RESULTS_DIR)}""")
    if pdf_path:
        print(f"  PDF report   : {os.path.abspath(pdf_path)}")
    print()


if __name__ == "__main__":
    main()
