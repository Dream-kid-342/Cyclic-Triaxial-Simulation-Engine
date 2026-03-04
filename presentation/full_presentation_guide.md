# Professional Presentation Guide: Cyclic Triaxial Simulation Platform

This guide provides a comprehensive technical breakdown of every component in the system. Use this as your "Expert Script" when presenting the project.

---

## 1. Project Mission & Context
"This platform is designed to solve a critical engineering challenge: **How does internal erosion change the dynamic stability of weathered granite soil?** In regions prone to seepage and earthquakes, understanding the strength reduction caused by particle washout is vital for infrastructure safety."

---

## 2. Technical Graph Breakdown (The 'Science')

Highlight these specific plots during your presentation to demonstrate the project's analytical depth:

### A. Particle Size Distribution (PSD)
*   **What it is**: A comparison of soil grain sizes before and after erosion.
*   **Key Insight**: Point out the **Fines Content**. In our simulation, the pre-erosion state has ~35% fines. After 300 kPa water pressure, this drops to ~17%. This shift changes the soil from a "stable matrix" to a "loosened structure," significantly increasing the **Void Ratio**.

### B. Pore Pressure Development ($u / \sigma'_3$ vs. $N$)
*   **What it is**: Tracks the buildup of water pressure inside the soil pores as it is "shaken" by cyclic loading.
*   **Key Insight**: Watch the red line (Post-Erosion). It climbs much faster than the blue line. This represents **Liquefaction Potential**—eroded soil loses its ability to dissipate pressure, leading to faster failure.

### C. Axial Strain Development ($\epsilon_a$ vs. $Cycles$)
*   **What it is**: Measures how much the specimen "squishes" or deforms over time.
*   **Key Insight**: Our **Failure Criterion** is set at **5% Single-Amplitude Strain**. The graph shows that for the same Load (CSR), the eroded soil reached 5% strain in far fewer cycles (e.g., failed at 15 cycles instead of 80).

### D. Stress-Strain Hysteresis ($q$ vs. $\epsilon_a$)
*   **What it is**: The loops show the energy absorbed and released by the soil.
*   **Key Insight**: Wide, migrating loops indicate **Softening**. After erosion, the loops degrade faster, signifying a rapid loss of stiffness.

### E. Effective Stress Path ($p'-q$ Diagram)
*   **What it is**: A high-level view of the stress "state."
*   **Key Insight**: You can see the stress path migrating toward the **Failure Envelope**. The eroded specimens hit this envelope significantly earlier, proving the reduction in effective confining strength.

---

## 3. The 3D Particle Visualization (The 'Digital Twin')

### Micro-Scale Representation
*   **The Model**: The 3D view is a virtual specimen composed of individual discrete particles (represented as 3D dots/spheres).
*   **The Technology**: It is rendered using **ECharts-GL**, allowing for high-performance interaction. 
*   **Significance**: While the graphs show *macro* behavior (average stress/strain), the 3D view reminds the audience that soil is a *particulate* material. It visualizes the internal structure (voids and contacts) that actually changes during internal erosion.

---

## 4. The Data & System Architecture (The 'Engine')

### Direct Execution vs. API
*   **CLI Mode**: Direct interaction with the **Python Engine** or **Itasca PFC3D**.
*   **Web Dashboard**: A modern React frontend that talks to a **Flask JSON API**.

### Data Management Layer
*   **JSON Config**: `config_sim.json` acts as the "Source of Truth." Changing a value in the web UI updates this JSON, which then updates the physics engine.
*   **The Database (CSV Repository)**: The system doesn't just show pictures; it generates a massive dataset. Every cycle and every stress point is logged to `output/results/` as high-precision CSV files.
*   **Caching & Performance**: The Flask backend uses a `cache_lock` mechanism to ensure that simulation data is processed once and served instantly to the React frontend for a smooth user experience.

---

## 5. Summary 'Power Statement'
"By integrating constituent soil mechanics with high-fidelity DEM modeling and a modern data dashboard, this system provides a **Full-Stack Engineering Solution**. We move from raw particle physics to automated scientific reporting in a matter of seconds, providing instant visibility into soil failure mechanisms that would otherwise take months to test in a lab."
