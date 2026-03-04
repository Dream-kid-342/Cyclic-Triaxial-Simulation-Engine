"""
simulator/soil_model.py
=======================
Soil model parameters for weathered granite residual soil.
Loads pre-erosion or post-erosion properties from config.py.
"""

import numpy as np
from config import PRE_EROSION, POST_EROSION, CONFINING_PRESSURE


class SoilModel:
    """
    Represents the soil specimen properties for either
    pre-erosion or post-erosion conditions.
    """

    def __init__(self, erosion_state: str = "pre"):
        """
        Parameters
        ----------
        erosion_state : str
            'pre'  — original reshaped granite soil (before erosion)
            'post' — after 300 kPa water pressure erosion
        """
        if erosion_state.lower() == "pre":
            params = PRE_EROSION
        elif erosion_state.lower() == "post":
            params = POST_EROSION
        else:
            raise ValueError("erosion_state must be 'pre' or 'post'")

        self.erosion_state    = erosion_state
        self.name             = params["name"]
        self.void_ratio       = params["void_ratio"]
        self.Gs               = params["specific_gravity"]
        self.phi_deg          = params["friction_angle_deg"]
        self.phi_rad          = np.radians(self.phi_deg)
        self.cohesion         = params["cohesion"]                   # Pa
        self.G_max            = params["G_max"]                      # Pa
        self.gamma_ref        = params["gamma_ref"]                  # dimensionless
        self.nu               = params["poisson_ratio"]
        self.B_skempton       = params["B_skempton"]
        self.psd              = params["psd"]
        self.confining_press  = CONFINING_PRESSURE                   # Pa

    # ------------------------------------------------------------------
    # Derived quantities
    # ------------------------------------------------------------------
    @property
    def density(self) -> float:
        """Bulk density [kg/m³] assuming Sr=1 (saturated)."""
        return self.Gs * 1000 * (1 + self.void_ratio) / (1 + self.void_ratio * self.Gs)

    @property
    def E_max(self) -> float:
        """Small-strain Young's modulus [Pa]."""
        return 2 * self.G_max * (1 + self.nu)

    @property
    def K0(self) -> float:
        """Coefficient of earth pressure at rest."""
        return 1 - np.sin(self.phi_rad)

    def shear_modulus(self, gamma: float) -> float:
        """
        Hardin-Drnevich hyperbolic shear modulus degradation.
        G(γ) = G_max / (1 + γ/γ_ref)

        Parameters
        ----------
        gamma : float
            Current shear strain amplitude
        """
        return self.G_max / (1.0 + abs(gamma) / self.gamma_ref)

    def damping_ratio(self, gamma: float) -> float:
        """
        Damping ratio using Masing rules with Hardin-Drnevich model.
        D ≈ D_max * [1 - G/G_max]
        (D_max ≈ 0.28 for typical granite residual soils)
        """
        D_max = 0.28
        G = self.shear_modulus(gamma)
        return D_max * (1.0 - G / self.G_max)

    def failure_deviatoric_stress(self) -> float:
        """
        Mohr-Coulomb failure deviatoric stress at confining pressure σ₃.
        q_f = 2c·cos(φ) + 2σ₃·sin(φ)
        """
        s3 = self.confining_press
        return (2 * self.cohesion * np.cos(self.phi_rad) +
                2 * s3 * np.sin(self.phi_rad))

    def cyclic_deviatoric_stress(self, csr: float) -> float:
        """
        Cyclic deviatoric stress amplitude from CSR.
        CSR = σd / (2 * σ₃)  →  σd = 2 * CSR * σ₃
        """
        return 2.0 * csr * self.confining_press

    def __repr__(self):
        return (f"SoilModel({self.name}, e₀={self.void_ratio}, "
                f"φ={self.phi_deg}°, G_max={self.G_max/1e6:.1f}MPa)")
