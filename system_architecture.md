# System Architecture: Cyclic Triaxial Simulation

This document describes the high-level architecture and data flow of the Cyclic Triaxial Simulation project for Weathered Granite Residual Soil.

## 1. High-Level Overview

The system is designed as a modular research tool that bridges traditional geotechnical numerical modeling (PFC3D) with modern web-based visualization and accessibility.

```mermaid
graph TD
    User([User]) --> CLI[Command Line Interface / run.bat]
    User --> Web[Web Dashboard / React]
    
    subgraph "Backend Layer (Flask)"
        API[Flask API / app.py]
        Config[Dynamic Config / config.py]
    end

    subgraph "Simulation Engines"
        PythonEngine[Python Engine / numpy & scipy]
        PFC3DEngine[PFC3D Engine / Itasca API]
    end

    subgraph "Analysis & Visualization"
        Plotting[Matplotlib / analysis.plots]
        Reporting[ReportLab / PDF Generator]
    end

    CLI --> PythonEngine
    CLI --> PFC3DEngine
    Web --> API
    API --> PythonEngine
    API --> PFC3DEngine
    
    PythonEngine --> Plotting
    PFC3DEngine --> Plotting
    Plotting --> Reporting
    Reporting --> User
```

## 2. Component Descriptions

### 2.1 Frontend (React + Vite)
- **Role**: Provides a professional, interactive dashboard for researchers.
- **Technologies**: React, ECharts, ECharts-GL, Three.js, Lucide-React.
- **Key Features**: 
  - Dynamic 3D particle visualization.
  - Interactive 2D plots for stress-strain, pore pressure, and axial strain analysis.
  - Real-time configuration editing and simulation triggers.

### 2.2 Backend API (Flask)
- **Role**: Orchestrates simulation runs, serves results, and manages configurations.
- **Endpoints**:
  - `/api/data`: Returns aggregated simulation results and statistics.
  - `/api/particles`: Provides coordinates for 3D visualization.
  - `/api/run`: Triggers a new simulation execution.
  - `/api/config-sim`: Manages simulation parameters.

### 2.3 Simulation Engines
- **Python Engine**: A mathematical model based on the Hardin-Drnevich and Seed-Martin constitutive relationships. It provides fast, accurate results without requiring commercial licenses.
- **PFC3D Engine**: Integrates with Itasca's Particle Flow Code (PFC3D) using the `itasca` Python module. It performs true Discrete Element Method (DEM) simulations of individual particle interactions.

### 2.4 Data & Storage
- **Dynamic Configuration**: Handled by `config.py`, which supports real-time parameter reloading via `config.refresh()`. The analysis layer is designed to be "config-aware," fetching values directly from the `config` module for every run.
- **CSV Output**: Raw data for every cycle is exported to `output/results/`.
- **Plotting**: Analytical plots are generated using Matplotlib in `analysis/plots.py`. The module uses dynamic config access to ensure plots reflect the most recently loaded dataset.
- **PDF Reporting**: Comprehensive scientific reports are automatically generated using ReportLab, incorporating dynamic data and plots.

## 3. Data Flow

1. **Input**: User modifies parameters via the React UI or `config_sim.json`.
2. **Reload**: The system calls `config.refresh()`, updating the global simulation state.
3. **Execution**: The Flask backend (or CLI) triggers the selected simulation engine.
4. **Processing**: The engine calculates cyclic behavior (pre and post-erosion) using current parameters.
5. **Analysis**: The analysis modules fetch active parameters from the `config` module to generate accurate comparison plots and CSVs.
6. **Output**: The frontend fetches JSON data and dynamic plots for live viewing; the user can download the finalized PDF Report or raw CSV data.
