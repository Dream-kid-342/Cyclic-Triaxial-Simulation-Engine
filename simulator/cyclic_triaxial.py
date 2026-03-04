"""
simulator/cyclic_triaxial.py
============================
Vectorized cyclic triaxial simulation engine (fast numpy implementation).

Produces all 5 required output arrays per working condition.
"""

import numpy as np
from dataclasses import dataclass, field
from config import CONFINING_PRESSURE, FAILURE_STRAIN, MAX_CYCLES, CSR_VALUES


@dataclass
class CyclicTestResult:
    erosion_state:       str
    csr:                 float
    confining_press:     float
    n_cycles:            int
    failed:              bool
    cycles:              np.ndarray
    axial_strain:        np.ndarray
    pore_pressure:       np.ndarray
    pore_pressure_ratio: np.ndarray
    deviatoric_stress:   np.ndarray
    effective_p:         np.ndarray
    q_stress:            np.ndarray

    def to_dict(self):
        return {
            "erosion_state":         self.erosion_state,
            "csr":                   self.csr,
            "confining_press_kPa":   self.confining_press / 1e3,
            "n_cycles_to_failure":   self.n_cycles,
            "failed":                self.failed,
            "cycles":                self.cycles.tolist(),
            "axial_strain_pct":      (self.axial_strain * 100).tolist(),
            "pore_pressure_kPa":     (self.pore_pressure / 1e3).tolist(),
            "pore_pressure_ratio":   self.pore_pressure_ratio.tolist(),
            "deviatoric_stress_kPa": (self.deviatoric_stress / 1e3).tolist(),
            "effective_p_kPa":       (self.effective_p / 1e3).tolist(),
            "q_stress_kPa":          (self.q_stress / 1e3).tolist(),
        }


def _estimate_nf(erosion_state: str, csr: float) -> int:
    """Estimate cycles to failure from empirical CSR–Nf relationship."""
    a, b = (3.8, 12.0) if erosion_state == "pre" else (3.2, 11.0)
    return max(int(10 ** max(a - b * csr, 0.3)), 2)


def run_single(erosion_state: str, csr: float) -> CyclicTestResult:
    """
    Vectorized simulation of one cyclic triaxial test.
    All cycles computed at once using numpy — runs in milliseconds.
    """
    from config import PRE_EROSION, POST_EROSION
    params = PRE_EROSION if erosion_state == "pre" else POST_EROSION

    sigma3   = CONFINING_PRESSURE       # Pa
    sigma_d  = 2.0 * csr * sigma3      # Cyclic deviatoric stress amplitude
    G_max    = params["G_max"]
    gamma_r  = params["gamma_ref"]
    e0       = params["void_ratio"]
    B        = params["B_skempton"]
    phi_deg  = params["friction_angle_deg"]

    Nf_est = _estimate_nf(erosion_state, csr)
    N_max  = min(Nf_est * 3, MAX_CYCLES)    # simulate up to 3× estimated Nf

    # ── Cycle index array ───────────────────────────────────────────
    N = np.arange(1, N_max + 1, dtype=float)

    # ── Seed-Martin pore pressure ratio ─────────────────────────────
    theta    = 0.70
    ratio    = np.clip(N / Nf_est, 0, 0.9999)
    arg      = np.clip(2.0 * (ratio ** (1 / (2 * theta))) - 1.0, -0.9999, 0.9999)
    u_r      = np.clip((1.0 / np.pi) * np.arcsin(arg) + 0.5, 0.0, 1.0)
    u_r     *= (1.0 + 0.3 * (e0 - 0.85))          # void ratio correction
    u_r     *= (1.0 + 0.15 * (csr - 0.16) / 0.14) # CSR correction
    u_r      = np.clip(u_r, 0.0, 1.0)

    u        = u_r * sigma3                        # excess pore pressure [Pa]
    sig3_eff = np.maximum(sigma3 - u, 1.0)         # effective confining pressure

    # ── Hardin-Drnevich shear modulus degradation ────────────────────
    # Cumulative shear strain grows with each cycle
    # Simple progressive model: gamma ≈ epsilon_a * 1.5
    # We compute epsilon_a iteratively but vectorized via cumsum
    G_base   = G_max / (1.0 + sigma_d / (2.0 * G_max * gamma_r))
    softening = np.maximum(1.0 - u_r * 0.85, 0.05)
    G_eff    = G_base * softening

    delta    = sigma_d / (2.0 * np.maximum(G_eff, 1e3))
    ratchet  = 1.0 + 0.08 * np.log(N + 1)
    epsilon_increments = delta * ratchet
    epsilon_cumulative = np.cumsum(epsilon_increments)

    # ── Effective stress path ────────────────────────────────────────
    sigma1_eff = sig3_eff + sigma_d
    p_prime    = (sigma1_eff + 2.0 * sig3_eff) / 3.0
    q          = sigma1_eff - sig3_eff

    # ── Find failure point (first N where epsilon >= 5%) ─────────────
    fail_idx = np.argmax(epsilon_cumulative >= FAILURE_STRAIN)
    if epsilon_cumulative[fail_idx] >= FAILURE_STRAIN:
        failed  = True
        n_fail  = int(N[fail_idx])
        sl      = fail_idx + 1   # slice up to failure
    else:
        failed  = False
        n_fail  = N_max
        sl      = N_max

    return CyclicTestResult(
        erosion_state       = erosion_state,
        csr                 = csr,
        confining_press     = sigma3,
        n_cycles            = n_fail,
        failed              = failed,
        cycles              = N[:sl].astype(int),
        axial_strain        = epsilon_cumulative[:sl],
        pore_pressure       = u[:sl],
        pore_pressure_ratio = u_r[:sl],
        deviatoric_stress   = np.full(sl, sigma_d),
        effective_p         = p_prime[:sl],
        q_stress            = q[:sl],
    )


def run_all_conditions(verbose: bool = False) -> dict:
    """Run all 8 working conditions (4 pre + 4 post erosion)."""
    results = {"pre": {}, "post": {}}

    for state in ["pre", "post"]:
        label = "Pre-Erosion" if state == "pre" else "Post-Erosion (300 kPa)"
        # Use simple ASCII to prevent cp1252 encoding crashes on Windows CMD
        print("\n" + "=" * 55)
        print("  " + label)
        print("=" * 55)

        for csr in CSR_VALUES:
            r = run_single(state, csr)
            results[state][csr] = r
            status = ("FAILED at cycle " + str(r.n_cycles)) if r.failed \
                     else ("No failure in " + str(r.n_cycles) + " cycles")
            max_strain = r.axial_strain[-1] * 100
            print("  CSR={:.2f}: {}  (max ea={:.2f}%)".format(csr, status, max_strain))

    return results

