"""
config.py
=========
Dynamic configuration loader for the Cyclic Triaxial Simulation.
Loads settings from config_sim.json if available, otherwise uses defaults.
"""
import os
import json

BASE = os.path.dirname(os.path.abspath(__file__))
CONFIG_SIM = os.path.join(BASE, "config_sim.json")
CONFIG_TEMPLATE = os.path.join(BASE, "config_template.json")

def deep_merge(source, destination):
    """Deep merge two dictionaries."""
    for key, value in source.items():
        if isinstance(value, dict):
            node = destination.setdefault(key, {})
            deep_merge(value, node)
        else:
            destination[key] = value
    return destination

def load_sim_config():
    defaults = {
        "test_parameters": {
            "confining_pressure": 200e3,
            "csr_values": [0.16, 0.20, 0.25, 0.30],
            "erosion_pressure": 300e3,
            "failure_strain": 0.05,
            "max_cycles": 2000
        },
        "specimen_geometry": {
            "height": 0.10,
            "diameter": 0.050
        },
        "pre_erosion": {
            "name": "Weathered Granite (Original)",
            "void_ratio": 0.85, "specific_gravity": 2.65, "friction_angle_deg": 32.0,
            "cohesion": 8e3, "G_max": 55e6, "gamma_ref": 0.0002, "poisson_ratio": 0.30,
            "psd": {"d10": 0.002, "d30": 0.010, "d50": 0.050, "d60": 0.090, "fine_fraction": 0.35},
            "B_skempton": 0.97
        },
        "post_erosion": {
            "name": "Weathered Granite (Post-Erosion)",
            "void_ratio": 1.05, "specific_gravity": 2.65, "friction_angle_deg": 29.0,
            "cohesion": 4e3, "G_max": 42e6, "gamma_ref": 0.0003, "poisson_ratio": 0.32,
            "psd": {"d10": 0.010, "d30": 0.030, "d50": 0.080, "d60": 0.130, "fine_fraction": 0.17},
            "eroded_fine_fraction": 0.18, "B_skempton": 0.95
        }
    }
    
    config_dict = defaults.copy()
    
    # Priority 1: User Dynamic Config
    load_path = None
    if os.path.exists(CONFIG_SIM):
        load_path = CONFIG_SIM
    elif os.path.exists(CONFIG_TEMPLATE):
        load_path = CONFIG_TEMPLATE
        
    if load_path:
        try:
            with open(load_path, "r") as f:
                user_data = json.load(f)
                deep_merge(user_data, config_dict)
        except: pass

    return config_dict

# Load/Reload variables
def refresh():
    global CONFINING_PRESSURE, CSR_VALUES, EROSION_PRESSURE, FAILURE_STRAIN, MAX_CYCLES
    global SPECIMEN_HEIGHT, SPECIMEN_DIAMETER, PRE_EROSION, POST_EROSION, _C
    
    _C = load_sim_config()
    CONFINING_PRESSURE = _C["test_parameters"]["confining_pressure"]
    CSR_VALUES         = _C["test_parameters"]["csr_values"]
    EROSION_PRESSURE   = _C["test_parameters"]["erosion_pressure"]
    FAILURE_STRAIN     = _C["test_parameters"]["failure_strain"]
    MAX_CYCLES         = _C["test_parameters"]["max_cycles"]
    SPECIMEN_HEIGHT    = _C["specimen_geometry"]["height"]
    SPECIMEN_DIAMETER  = _C["specimen_geometry"]["diameter"]
    PRE_EROSION        = _C["pre_erosion"]
    POST_EROSION       = _C["post_erosion"]

# Initial load
refresh()


# ---------------------------------------------------------------------------
# PLOTTING SETTINGS (Static for now)
# ---------------------------------------------------------------------------
PLOT_DPI = 150
PLOT_STYLE = "seaborn-v0_8-whitegrid"
COLORS = {
    "pre_erosion": "#1a3c6e",     # Dark blue
    "post_erosion": "#c0392b",    # Dark red
    "grid": "#cccccc",
}

# ---------------------------------------------------------------------------
# OUTPUT PATHS
# ---------------------------------------------------------------------------
OUTPUT_DIR = "output"
RESULTS_DIR = f"{OUTPUT_DIR}/results"
PLOTS_DIR   = f"{OUTPUT_DIR}/plots"
REPORT_PDF  = f"{OUTPUT_DIR}/Cyclic_Triaxial_Report.pdf"

# ---------------------------------------------------------------------------
# PFC3D SETTINGS
# ---------------------------------------------------------------------------
PFC3D_FISH_SCRIPTS_DIR = "pfc3d/fish_scripts"
PFC3D_EXEC_NAMES = ["pfc3d.exe", "pfc6.exe", "pfc3d_6.0.exe", "pfc3d9_console.exe", "pfc3d9_gui.exe"]
