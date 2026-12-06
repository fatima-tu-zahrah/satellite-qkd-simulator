"""Optical downlink model: how much of the transmitted light reaches the detector.

Total transmittance  eta = eta_geo * eta_atm * eta_rx * eta_det
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class DownlinkParams:
    wavelength: float = 850e-9      # m (Micius used 850 nm)
    tx_waist: float = 0.05          # m, beam waist radius (~5 urad half-angle divergence)
    rx_radius: float = 0.50         # m, ground telescope radius (1 m aperture)
    pointing_jitter: float = 2.0e-6 # rad, RMS pointing error
    zenith_transmission: float = 0.80  # clear-sky atmospheric transmission at zenith
    eta_rx_optics: float = 0.40     # losses inside the ground receiver optics
    eta_detector: float = 0.50      # single-photon detector efficiency


def geometric_efficiency(distance, p: DownlinkParams):
    """Fraction of a Gaussian beam collected by a circular telescope.

    Beam spreads by diffraction; pointing jitter widens the long-term spot.
    """
    z_r = np.pi * p.tx_waist**2 / p.wavelength           # Rayleigh range
    w_diff = p.tx_waist * np.sqrt(1 + (distance / z_r) ** 2)
    w_eff = np.sqrt(w_diff**2 + 4 * (distance * p.pointing_jitter) ** 2)
    return 1 - np.exp(-2 * p.rx_radius**2 / w_eff**2)


def atmospheric_efficiency(elevation_deg, p: DownlinkParams):
    """Beer-Lambert with plane-parallel air mass: T_zenith ** (1 / sin(elevation))."""
    air_mass = 1 / np.sin(np.radians(elevation_deg))
    return p.zenith_transmission ** air_mass


def total_transmittance(distance, elevation_deg, p: DownlinkParams = DownlinkParams()):
    return (geometric_efficiency(distance, p)
            * atmospheric_efficiency(elevation_deg, p)
            * p.eta_rx_optics
            * p.eta_detector)


def to_db(eta):
    return -10 * np.log10(eta)
