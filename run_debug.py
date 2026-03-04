import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "sim_result.txt")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

def L(msg):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("=== SIMULATION START ===\n")

L("Python: " + sys.version)

try:
    import numpy as np
    L("numpy OK: " + np.__version__)
    import matplotlib
    matplotlib.use("Agg")
    L("matplotlib OK")
    import reportlab
    L("reportlab OK")
    import config
    L("config OK")
    from simulator.cyclic_triaxial import run_all_conditions
    L("Imports OK. Running all 8 conditions...")
    results = run_all_conditions(verbose=False)
    L("Simulation complete.")
    for state in ["pre", "post"]:
        for csr in config.CSR_VALUES:
            r = results[state][csr]
            L("  " + state + " CSR=" + str(csr) + ": Nf=" + str(r.n_cycles) + " failed=" + str(r.failed))
    from analysis.plots import generate_all_plots
    plots = generate_all_plots(results)
    L("Plots generated: " + str(len(plots)))
    from analysis.export import export_results_csv, generate_pdf_report
    export_results_csv(results)
    L("CSVs exported")
    pdf = generate_pdf_report(results, plots)
    L("PDF: " + str(pdf))
    L("=== ALL DONE ===")
except Exception as e:
    L("ERROR: " + str(e))
    for line in traceback.format_exc().split("\n"):
        L(line)
