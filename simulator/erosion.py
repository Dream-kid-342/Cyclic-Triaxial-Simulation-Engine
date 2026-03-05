"""
simulator/erosion.py
====================
Post-erosion adjustment module.

Simulates the effect of 300 kPa water pressure washing fine particles
from the weathered granite residual soil specimen. Uses CT scan data
from the reference paper to estimate:
  1. Fraction of fine particles removed
  2. Increase in void ratio
  3. Updated particle size distribution (PSD)
"""

import numpy as np
import config


class ErosionProcessor:
    """
    Processes soil specimen parameters to account for
    internal erosion caused by 300 kPa water pressure.
    """

    @property
    def ERODED_FINE_FRACTION(self):
         return config.POST_EROSION["eroded_fine_fraction"]

    def __init__(self):
        # We don't copy params anymore, we pull from config directly
        pass

    @property
    def pre_params(self): return config.PRE_EROSION

    @property
    def post_params(self): return config.POST_EROSION


    def void_ratio_change(self) -> dict:
        """
        Compute the void ratio change due to fine particle removal.
        ΔGe = (Gs_fines * eroded_fraction) / (1 + e0)

        Returns
        -------
        dict with pre-erosion, post-erosion void ratios and change
        """
        e0   = self.pre_params["void_ratio"]
        e1   = self.post_params["void_ratio"]
        delta_e = e1 - e0
        return {
            "pre_erosion_void_ratio":  e0,
            "post_erosion_void_ratio": e1,
            "delta_e": delta_e,
            "eroded_fine_fraction": self.ERODED_FINE_FRACTION,
            "porosity_pre":  e0 / (1 + e0),
            "porosity_post": e1 / (1 + e1),
        }

    def psd_comparison(self) -> dict:
        """
        Return comparison of particle size distribution parameters
        before and after erosion.
        """
        pre_psd  = self.pre_params["psd"]
        post_psd = self.post_params["psd"]
        return {
            "pre_erosion": {
                "d10": pre_psd["d10"],
                "d30": pre_psd["d30"],
                "d50": pre_psd["d50"],
                "d60": pre_psd["d60"],
                "fine_fraction": pre_psd["fine_fraction"],
                "Cu": pre_psd["d60"] / pre_psd["d10"],   # Uniformity coefficient
                "Cc": (pre_psd["d30"] ** 2) / (pre_psd["d10"] * pre_psd["d60"]),
            },
            "post_erosion": {
                "d10": post_psd["d10"],
                "d30": post_psd["d30"],
                "d50": post_psd["d50"],
                "d60": post_psd["d60"],
                "fine_fraction": post_psd["fine_fraction"],
                "Cu": post_psd["d60"] / post_psd["d10"],
                "Cc": (post_psd["d30"] ** 2) / (post_psd["d10"] * post_psd["d60"]),
            },
        }

    def generate_psd_curve(self, erosion_state: str = "pre") -> tuple:
        """
        Generate a smooth particle size distribution curve for plotting.

        Returns
        -------
        (diameters_mm, percent_finer) — both as numpy arrays
        """
        if erosion_state == "pre":
            psd = self.pre_params["psd"]
            fine_frac = psd["fine_fraction"]
        else:
            psd = self.post_params["psd"]
            fine_frac = psd["fine_fraction"]

        # Generate log-spaced diameters from 0.001 to 5 mm
        d = np.logspace(-3, 0.7, 200)

        # Fit a log-normal CDF through the d10, d50, d60 points
        # Using log-normal approximation: P(d) = Φ((log(d) - μ) / σ)
        from scipy.stats import norm
        d50 = psd["d50"]
        d10 = psd["d10"]
        d90 = psd["d60"] * 1.5    # Approximate

        mu    = np.log(d50)
        sigma = (np.log(d90) - np.log(d10)) / (2 * 1.282)
        sigma = max(sigma, 0.1)

        percent_finer = norm.cdf(np.log(d), loc=mu, scale=sigma) * 100
        return d, percent_finer

    def strength_reduction_factor(self) -> float:
        """
        Compute a reduction factor for dynamic strength after erosion.
        Based on the ratio of G_max values and increased void ratio.
        """
        G_pre  = self.pre_params["G_max"]
        G_post = self.post_params["G_max"]
        return G_post / G_pre

    def summary(self) -> str:
        """Return a human-readable erosion summary."""
        vr = self.void_ratio_change()
        psd = self.psd_comparison()
        rf = self.strength_reduction_factor()
        return (
            f"\n{'='*60}\n"
            f"EROSION EFFECTS SUMMARY\n"
            f"{'='*60}\n"
            f"  Erosion pressure:         300 kPa\n"
            f"  Fine particles removed:   {self.ERODED_FINE_FRACTION*100:.0f}%\n"
            f"  Void ratio:               {vr['pre_erosion_void_ratio']:.3f} → "
            f"{vr['post_erosion_void_ratio']:.3f}  (Δe = +{vr['delta_e']:.3f})\n"
            f"  Porosity:                 "
            f"{vr['porosity_pre']*100:.1f}% → {vr['porosity_post']*100:.1f}%\n"
            f"  Fine content (< 0.075mm): "
            f"{psd['pre_erosion']['fine_fraction']*100:.0f}% → "
            f"{psd['post_erosion']['fine_fraction']*100:.0f}%\n"
            f"  Strength reduction:       {rf*100:.0f}% of original G_max\n"
            f"{'='*60}\n"
        )
