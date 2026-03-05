# Cyclic Triaxial Simulation of Weathered Granite Soil

A comprehensive numerical simulation tool for analyzing the dynamic behavior of weathered granite residual soil under cyclic loading and internal erosion conditions.

## 🚀 Overview

This project provides a sophisticated platform for geotechnical engineers and researchers to simulate cyclic triaxial tests. It explores the impact of internal erosion (seepage) on the dynamic strength, pore pressure, and axial strain development of granite-derived soils.

### Key Features
- **Dual Simulation Engines**: 
  - **Python (NumPy/SciPy)**: Fast mathematical modeling based on Hardin-Drnevich constitutive relationships.
  - **Itasca PFC3D 6.0**: Advanced Discrete Element Method (DEM) particle interaction modeling.
- **Modern Web Dashboard**: Interactive React-based UI for real-time visualization and parameter control.
- **3D Particle Visualization**: High-performance rendering of specimen particle structures using ECharts-GL.
- **Automated Reporting**: Generates scientific PDF reports with comparison plots (Stress-Strain, PSD, Pore Pressure, etc.).
- **Dynamic Dataset Management**: Seamlessly load, edit, and export custom simulation datasets through the web interface with real-time analysis updates.

## 🏗️ Project Structure

```text
├── simulation/
│   ├── app.py              # Flask Backend API
│   ├── main.py             # CLI Entry point (Core Logic)
│   ├── config.py           # Global parameters & Soil properties
│   ├── run.bat             # Windows Launcher script
│   ├── setup.sh            # Universal installation script
│   ├── system_architecture.md # Technical architecture docs
│   ├── simulator/          # Internal Python simulation engine
│   ├── pfc3d/              # PFC3D bridge and FISH scripts
│   ├── analysis/           # Plotting and PDF generation modules
│   ├── output/             # Simulation results (CSVs, Plots, PDFs)
│   └── frontend/           # React Dashboard Source
```

## 🛠️ Installation

### Prerequisites
- **Python 3.9+**
- **Node.js 18+**
- (Optional) **PFC3D 6.0** for DEM modeling.

### Quick Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd simulation
   ```

2. **Run the setup script**:
   ```bash
   # On Linux/macOS or Git Bash
   chmod +x setup.sh
   ./setup.sh
   ```

## 🚀 Running the Project

### Option 1: Web Interface (Recommended)
Launch both the Flask API and React Dashboard simultaneously:
```bash
./run.bat
# Select [2] for Web Interface
```
- **Backend API**: http://localhost:5000
- **Frontend Dashboard**: http://localhost:5173

### Option 2: CLI Simulation
Run the simulation directly from the terminal:
```bash
python main.py --python   # Run using Python engine
python main.py --pfc3d    # Run using PFC3D (requires license)
```

## 📄 Documentation

- [System Architecture](system_architecture.md): Detailed explanation of the technical design.
- [Presentation Prompt](presentation_prompt.txt): A guide for presenting this project.

## 🤝 Acknowledgments
Based on research by **Jia Ruiling** regarding the dynamic behavior of weathered granite under internal erosion.
