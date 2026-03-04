import sys, os, traceback
sys.path.insert(0, os.path.dirname(__file__))

log_path = os.path.join(os.path.dirname(__file__), "output", "debug_log.txt")
os.makedirs(os.path.dirname(log_path), exist_ok=True)

with open(log_path, "w") as log:
    def L(msg):
        log.write(str(msg) + "\n")
        log.flush()

    L("=== DEBUG TEST START ===")
    try:
        import numpy as np
        L("numpy OK: " + np.__version__)
    except Exception as e:
        L("numpy FAILED: " + str(e))

    try:
        import scipy
        L("scipy OK: " + scipy.__version__)
    except Exception as e:
        L("scipy FAILED: " + str(e))

    try:
        import matplotlib
        matplotlib.use("Agg")
        L("matplotlib OK: " + matplotlib.__version__)
    except Exception as e:
        L("matplotlib FAILED: " + str(e))

    try:
        import reportlab
        L("reportlab OK")
    except Exception as e:
        L("reportlab FAILED: " + str(e))

    try:
        import config
        L("config OK — CSR_VALUES: " + str(config.CSR_VALUES))
    except Exception as e:
        L("config FAILED: " + str(e))
        traceback.print_exc(file=log)

    try:
        from simulator.soil_model import SoilModel
        sm = SoilModel("pre")
        L("SoilModel OK: " + repr(sm))
    except Exception as e:
        L("SoilModel FAILED: " + str(e))
        traceback.print_exc(file=log)

    try:
        from simulator.cyclic_triaxial import run_single
        r = run_single("pre", 0.20)
        L(f"run_single OK: Nf={r.n_cycles}, failed={r.failed}, max_strain={r.axial_strain[-1]*100:.2f}%")
    except Exception as e:
        L("run_single FAILED: " + str(e))
        traceback.print_exc(file=log)

    try:
        from simulator.cyclic_triaxial import run_all_conditions
        results = run_all_conditions(verbose=False)
        L("run_all_conditions OK")
        for state in ["pre", "post"]:
            for csr in [0.16, 0.20, 0.25, 0.30]:
                r = results[state][csr]
                L(f"  {state} CSR={csr:.2f}: Nf={r.n_cycles} failed={r.failed}")
    except Exception as e:
        L("run_all_conditions FAILED: " + str(e))
        traceback.print_exc(file=log)

    try:
        from analysis.plots import generate_all_plots
        plot_paths = generate_all_plots(results)
        L(f"Plots OK: {len(plot_paths)} generated")
        for p in plot_paths:
            L("  " + p)
    except Exception as e:
        L("Plots FAILED: " + str(e))
        traceback.print_exc(file=log)

    try:
        from analysis.export import export_results_csv, generate_pdf_report
        export_results_csv(results)
        L("CSV export OK")
        pdf = generate_pdf_report(results, plot_paths)
        L("PDF report OK: " + str(pdf))
    except Exception as e:
        L("Export FAILED: " + str(e))
        traceback.print_exc(file=log)

    L("=== DEBUG TEST COMPLETE ===")
