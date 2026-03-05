"""
app.py — Flask web interface for the Cyclic Triaxial Simulation
Serve at http://127.0.0.1:5000
"""
import os
import sys
import json
import zipfile
import threading
import logging

# Force UTF-8 output on Windows (prevents cp1252 UnicodeEncodeError)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.chdir(BASE)


# Set matplotlib backend BEFORE importing plots
import matplotlib
matplotlib.use("Agg")

from flask import Flask, render_template, send_file, jsonify, abort, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

PLOTS_DIR   = os.path.join(BASE, "output", "plots")
RESULTS_DIR = os.path.join(BASE, "output", "results")
REPORT_PDF  = os.path.join(BASE, "output", "Cyclic_Triaxial_Report.pdf")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
PLOT_META = [
    ("00_particle_size_distribution.png",
     "Particle Size Distribution",
     "Before and after 300 kPa erosion — 18% fine particles removed"),
    ("01_pore_pressure.png",
     "Pore Pressure Development",
     "u/σ'₃ vs N — pre and post erosion for all CSR values"),
    ("02_axial_strain.png",
     "Axial Strain Development",
     "εₐ% vs cycles — post-erosion fails faster at all CSR values"),
    ("03_stress_strain.png",
     "Stress-Strain Curves",
     "Deviatoric stress vs axial strain for all CSR values"),
    ("04_effective_stress_path.png",
     "Effective Stress Paths",
     "p'–q diagram — stress paths migrate toward failure under cyclic loading"),
    ("05_dynamic_strength.png",
     "Dynamic Strength Comparison",
     "CSR vs Nf — erosion significantly reduces cyclic strength"),
]

def get_results():
    """Run simulation in-memory and return results dict."""
    from config import CSR_VALUES
    from simulator.cyclic_triaxial import run_all_conditions
    return run_all_conditions(verbose=False), CSR_VALUES

def build_table_rows(results, csr_values):
    rows = []
    for csr in csr_values:
        r_pre  = results["pre"][csr]
        r_post = results["post"][csr]
        reduction = round((1 - r_post.n_cycles / max(r_pre.n_cycles, 1)) * 100, 1)
        rows.append({
            "csr":       f"{csr:.2f}",
            "sigma_d":   f"{2 * csr * 200:.1f}",
            "nf_pre":    r_pre.n_cycles,
            "nf_post":   r_post.n_cycles,
            "reduction": reduction,
            "failed_pre":  r_pre.failed,
            "failed_post": r_post.failed,
        })
    return rows

def build_stats(results, csr_values):
    total_conditions = len(csr_values) * 2
    failed_count = sum(
        1 for s in ["pre", "post"] for csr in csr_values
        if results[s][csr].failed
    )
    min_nf = min(results[s][csr].n_cycles for s in ["pre","post"] for csr in csr_values)
    max_nf = max(results[s][csr].n_cycles for s in ["pre","post"] for csr in csr_values)
    avg_reduction = round(sum(
        (1 - results["post"][csr].n_cycles / max(results["pre"][csr].n_cycles, 1)) * 100
        for csr in csr_values
    ) / len(csr_values), 1)

    return [
        {"value": "8",              "label": "Working Conditions"},
        {"value": "200 kPa",        "label": "Confining Pressure"},
        {"value": "300 kPa",        "label": "Erosion Pressure"},
        {"value": str(failed_count), "label": f"Conditions Reached 5% Failure"},
        {"value": str(min_nf),       "label": "Min Cycles to Failure"},
        {"value": str(max_nf),       "label": "Max Cycles to Failure"},
        {"value": f"{avg_reduction}%", "label": "Avg Strength Reduction (Post vs Pre)"},
    ]

# Cache results on first load
_results_cache = None
_cache_lock    = threading.Lock()

def get_cached_results():
    global _results_cache
    with _cache_lock:
        if _results_cache is None:
            _results_cache = get_results()
    return _results_cache

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    try:
        results, csr_values = get_cached_results()

        from config import PRE_EROSION, POST_EROSION

        pre_props = {
            "Void Ratio":      str(PRE_EROSION["void_ratio"]),
            "Friction Angle":  f"{PRE_EROSION['friction_angle_deg']} deg",
            "Cohesion":        f"{PRE_EROSION['cohesion']/1e3:.0f} kPa",
            "G_max":           f"{PRE_EROSION['G_max']/1e6:.0f} MPa",
            "Fine Content":    f"{PRE_EROSION['psd']['fine_fraction']*100:.0f}%",
        }
        post_props = {
            "Void Ratio":      str(POST_EROSION["void_ratio"]),
            "Friction Angle":  f"{POST_EROSION['friction_angle_deg']} deg",
            "Cohesion":        f"{POST_EROSION['cohesion']/1e3:.0f} kPa",
            "G_max":           f"{POST_EROSION['G_max']/1e6:.0f} MPa",
            "Fine Content":    f"{POST_EROSION['psd']['fine_fraction']*100:.0f}% (-18% eroded)",
        }

        plots = [
            {"filename": fn, "title": title, "desc": desc}
            for fn, title, desc in PLOT_META
            if os.path.exists(os.path.join(PLOTS_DIR, fn))
        ]

        from simulator.mini_dem_mpl import generate_3d_dem_image
        filename = generate_3d_dem_image()
        image_url = f"/plots/{filename}"

        return render_template(
            "index.html",
            stats       = build_stats(results, csr_values),
            table_rows  = build_table_rows(results, csr_values),
            pre_props   = pre_props,
            post_props  = post_props,
            plots       = plots,
            image_url   = image_url,
        )
    except Exception as exc:
        import traceback
        tb = traceback.format_exc()
        with open(os.path.join(BASE, "output", "flask_error.txt"), "w") as f:
            f.write(tb)
        return (
            "<html><body style='background:#111;color:#f87;font-family:monospace;padding:30px'>"
            f"<h2>Server Error</h2><pre>{tb}</pre></body></html>"
        ), 500


@app.route("/api/data")
def api_data():
    """JSON Endpoint for the React Dashboard"""
    try:
        results, csr_values = get_cached_results()
        from config import PRE_EROSION, POST_EROSION

        pre_props = {
            "Void Ratio":      str(PRE_EROSION["void_ratio"]),
            "Friction Angle":  f"{PRE_EROSION['friction_angle_deg']} deg",
            "Cohesion":        f"{PRE_EROSION['cohesion']/1e3:.0f} kPa",
            "G_max":           f"{PRE_EROSION['G_max']/1e6:.0f} MPa",
            "Fine Content":    f"{PRE_EROSION['psd']['fine_fraction']*100:.0f}%",
        }
        post_props = {
            "Void Ratio":      str(POST_EROSION["void_ratio"]),
            "Friction Angle":  f"{POST_EROSION['friction_angle_deg']} deg",
            "Cohesion":        f"{POST_EROSION['cohesion']/1e3:.0f} kPa",
            "G_max":           f"{POST_EROSION['G_max']/1e6:.0f} MPa",
            "Fine Content":    f"{POST_EROSION['psd']['fine_fraction']*100:.0f}% (-18% eroded)",
        }

        plots = [
            {"filename": fn, "title": title, "desc": desc}
            for fn, title, desc in PLOT_META
        ]

        from simulator.mini_dem_mpl import generate_3d_dem_image
        filename = generate_3d_dem_image()
        image_url = f"/plots/{filename}"

        return jsonify({
            "success": True,
            "stats": build_stats(results, csr_values),
            "table_rows": build_table_rows(results, csr_values),
            "pre_props": pre_props,
            "post_props": post_props,
            "plots": plots,
            "image_url": image_url
        })
    except Exception as e:
        import traceback
        return jsonify({"success": False, "error": str(e), "trace": traceback.format_exc()}), 500



@app.route("/api/config-template")
def api_config_template():
    """Read the immutable original simulation template."""
    template_path = os.path.join(BASE, "config_template.json")
    try:
        if os.path.exists(template_path):
            with open(template_path, "r") as f:
                return jsonify({"success": True, "config": json.load(f)})
        return jsonify({"success": False, "error": "Template not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/config-sim", methods=["GET", "POST", "DELETE"])
def api_config_sim():
    """Read, Update, or Reset the global simulation parameters."""
    file_path = os.path.join(BASE, "config_sim.json")
    template_path = os.path.join(BASE, "config_template.json")
    
    if request.method == "GET":
        from config import load_sim_config
        cfg = load_sim_config()
        # Check if we are using the template fallback
        is_template = not os.path.exists(file_path)
        return jsonify({"success": True, "config": cfg, "is_template": is_template})

    if request.method == "DELETE":
        # Reset to template
        try:
            if os.path.exists(template_path):
                import shutil
                shutil.copy(template_path, file_path)
                import config
                config.refresh()

                return jsonify({"success": True, "message": "Reset to original template"})
            return jsonify({"success": False, "error": "Template not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    if request.method == "POST":
        try:
            new_config = request.json
            with open(file_path, "w") as f:
                json.dump(new_config, f, indent=4)
            import config
            config.refresh()

            return jsonify({"success": True, "message": "Simulation parameters updated"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    
    # GET
    try:
        from config import load_sim_config
        return jsonify({"success": True, "config": load_sim_config()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/config-3d", methods=["GET", "POST"])
def api_config_3d():
    """Read or Update the global 3D visualization configuration file."""
    config_path = os.path.join(BASE, "config_3d.json")
    if request.method == "POST":
        try:
            new_config = request.json
            with open(config_path, "w") as f:
                json.dump(new_config, f, indent=4)
            return jsonify({"success": True, "message": "Config updated"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    
    # GET
    try:
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                config = json.load(f)
        else:
            # Fallback defaults
            config = {
                "height": 1.0, "radius": 0.35, "num_particles": 140,
                "particle_radius": 0.03, "colors": {"start": "#4575b4", "end": "#d73027"}
            }
        return jsonify({"success": True, "config": config})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/particles")
def api_particles():
    """Returns raw particle positions for ECharts 3D visualization, supporting overrides."""
    from simulator.mini_dem_mpl import get_particle_positions
    try:
        # Load from choice: config_3d.json -> config_sim.json -> template
        config_path = os.path.join(BASE, "config_3d.json")
        sim_path = os.path.join(BASE, "config_sim.json")
        
        config = {"height": 1.0, "radius": 0.35, "num_particles": 140, "particle_radius": 0.03}
        
        # Try specific 3D config first
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                config.update(json.load(f))
        elif os.path.exists(sim_path):
            # Fallback to specimen geometry in sim config
            with open(sim_path, "r") as f:
                s_cfg = json.load(f)
                config["height"] = s_cfg.get("specimen_geometry", {}).get("height", 0.1) * 10.0 # Scale to mm
                config["radius"] = s_cfg.get("specimen_geometry", {}).get("diameter", 0.05) * 5.0 # Scale to mm

        # 2. Apply query overrides
        height = request.args.get("height", config.get("height", 1.0), type=float)
        radius = request.args.get("radius", config.get("radius", 0.35), type=float)
        num_p  = request.args.get("num_particles", config.get("num_particles", 140), type=int)
        p_rad  = request.args.get("particle_radius", config.get("particle_radius", 0.03), type=float)

        data = get_particle_positions(height=height, radius=radius, num_particles=num_p, particle_radius=p_rad)
        return jsonify({
            "success": True, 
            "particles": data if data else [],
            "config_used": {"height": height, "radius": radius, "num": num_p}
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e), "particles": []}), 500


@app.route("/api/generate-3d")
def api_generate_3d():
    """Generates a 3D plot with specific elevation and azimuth."""
    from flask import request
    elev = request.args.get("elev", 20, type=int)
    azim = request.args.get("azim", 45, type=int)
    
    from simulator.mini_dem_mpl import generate_3d_dem_image
    filename = generate_3d_dem_image(elev=elev, azim=azim)
    return jsonify({
        "success": True,
        "image_url": f"/plots/{filename}"
    })


@app.route("/plots/<path:filename>")
def serve_plot(filename):
    path = os.path.join(PLOTS_DIR, filename)
    if not os.path.exists(path):
        abort(404)
    return send_file(path, mimetype="image/png")


@app.route("/report")
def download_report():
    if not os.path.exists(REPORT_PDF):
        abort(404, description="PDF not generated yet. Run the simulation first.")
    return send_file(REPORT_PDF, as_attachment=False,
                     download_name="Cyclic_Triaxial_Report.pdf",
                     mimetype="application/pdf")


@app.route("/walkthrough")
def download_walkthrough():
    wt = os.path.join(BASE, "output", "Simulation_Walkthrough.pdf")
    if not os.path.exists(wt):
        abort(404, description="Walkthrough PDF not found.")
    return send_file(wt, as_attachment=True,
                     download_name="Simulation_Walkthrough.pdf",
                     mimetype="application/pdf")



@app.route("/csv")
def download_csv():
    """Bundle all CSVs into a ZIP and download."""
    import io
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in os.listdir(RESULTS_DIR):
            if f.endswith(".csv"):
                zf.write(os.path.join(RESULTS_DIR, f), f)
    buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name="simulation_results.zip",
                     mimetype="application/zip")


@app.route("/run", methods=["POST"])
def run_simulation():
    """Re-run the simulation and regenerate outputs."""
    global _results_cache
    try:
        # Reload configuration before running
        import config
        config.refresh()

        from simulator.cyclic_triaxial import run_all_conditions
        from analysis.plots import generate_all_plots
        from analysis.export import export_results_csv, generate_pdf_report

        os.makedirs(os.path.join(BASE, "output", "results"), exist_ok=True)
        os.makedirs(os.path.join(BASE, "output", "plots"),   exist_ok=True)

        results   = run_all_conditions(verbose=False)
        plots     = generate_all_plots(results)
        export_results_csv(results)
        generate_pdf_report(results, plots)

        with _cache_lock:
            _results_cache = (results, config.CSR_VALUES)


        return jsonify({"success": True, "message": "Simulation complete"})
    except Exception as e:
        import traceback
        return jsonify({"success": False, "error": str(e),
                        "trace": traceback.format_exc()}), 500
@app.route("/api/run-pfc3d", methods=["POST"])
def run_pfc3d():
    """Trigger the PFC3D bridge execution."""
    try:
        from pfc3d.pfc_bridge import PFC3DBridge
        bridge = PFC3DBridge()
        if not bridge.is_available:
            return jsonify({"success": False, "error": "PFC3D not found on this system."}), 404
        
        # Run in a separate thread to avoid blocking Flask
        def run_it():
            bridge.run_all(verbose=True)
            
        threading.Thread(target=run_it).start()
        return jsonify({"success": True, "message": "PFC3D Pipeline Started. Check the software window."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":

    print("\n" + "="*60)
    print("  Cyclic Triaxial Simulation -- Web Interface")
    print("  Open in your browser: http://127.0.0.1:5000")
    print("="*60 + "\n")
    app.run(debug=True, host="127.0.0.1", port=5000, use_reloader=True)
