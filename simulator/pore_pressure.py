"""
simulator/pore_pressure.py
==========================
Pore pressure development model for undrained cyclic triaxial loading.

Uses the Seed-Martin (1966) pore pressure model, which is the standard
approach used in geotechnical earthquake engineering and DEM validation:

    u_r = u / σ'_3c = (1/π) * arcsin(2*(N/Nf)^(1/(2θ)) - 1) + 0.5

Where:
    u       = excess pore pressure [Pa]
    σ'_3c   = initial effective confining pressure [Pa]
    N       = current number of cycles
    Nf      = number of cycles to failure
    θ       = pore pressure model parameter (typically 0.7)
"""

import numpy as np
from config import CONFINING_PRESSURE


class PorePressureModel:
    """
    Computes undrained pore pressure development under cyclic loading
    using the Seed-Martin empirical pore pressure model.
    """

    THETA = 0.70        # Model parameter (from literature for granite residual soils)
    U_R_MAX = 1.0       # Maximum pore pressure ratio (liquefaction limit)

    def __init__(self, soil_model, csr: float, n_cycles_to_failure: int):
        """
        Parameters
        ----------
        soil_model       : SoilModel instance
        csr              : float — Cyclic Stress Ratio
        n_cycles_to_failure : int — estimated cycles to 5% strain failure
        """
        self.soil          = soil_model
        self.csr           = csr
        self.Nf            = max(n_cycles_to_failure, 1)
        self.sigma3_prime  = CONFINING_PRESSURE   # Pa, initial effective confining stress

        # Correction factor based on void ratio (denser → slower pore pressure build-up)
        self._density_factor = 1.0 + 0.3 * (soil_model.void_ratio - 0.85)

    def pore_pressure_ratio(self, cycle: int) -> float:
        """
        Compute pore pressure ratio u_r = u/σ'₃ at cycle N.

        Returns value in [0, 1.0].
        """
        N = max(cycle, 0)
        ratio = N / self.Nf

        # Clamp ratio to avoid arcsin domain error
        ratio = min(ratio, 0.9999)

        arg = 2.0 * (ratio ** (1.0 / (2.0 * self.THETA))) - 1.0
        arg = np.clip(arg, -0.9999, 0.9999)

        u_r = (1.0 / np.pi) * np.arcsin(arg) + 0.5

        # Apply density correction
        u_r *= self._density_factor

        # CSR amplification — higher CSR → faster pore pressure rise
        u_r *= (1.0 + 0.15 * (self.csr - 0.16) / 0.14)

        return float(np.clip(u_r, 0.0, self.U_R_MAX))

    def excess_pore_pressure(self, cycle: int) -> float:
        """
        Absolute excess pore pressure [Pa] at cycle N.
        u = u_r * σ'₃
        """
        return self.pore_pressure_ratio(cycle) * self.sigma3_prime

    def effective_confining_pressure(self, cycle: int) -> float:
        """
        Effective confining pressure after pore pressure development [Pa].
        σ'₃_eff = σ'₃ - u
        """
        return max(self.sigma3_prime - self.excess_pore_pressure(cycle), 0.0)

    @staticmethod
    def estimate_nf(soil_model, csr: float) -> int:
        """
        Estimate number of cycles to failure using empirical CSR-Nf relationship.

        Based on: log(Nf) = a - b * CSR  (fitted to granite residual soil data)
        Where coefficients differ for pre/post erosion.
        """
        if soil_model.erosion_state == "pre":
            # Pre-erosion: more resistant to cyclic loading
            a, b = 3.8, 12.0
        else:
            # Post-erosion: weaker (fine particles lost, more porous)
            a, b = 3.2, 11.0

        log_nf = a - b * csr
        nf = int(10 ** max(log_nf, 0.3))     # Minimum 2 cycles
        return max(nf, 2)
