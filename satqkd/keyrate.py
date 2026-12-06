"""Secure key rate of decoy-state BB84 with weak laser pulses.

Uses the standard asymptotic (infinitely many decoys, infinite key) formula of
Lo, Ma and Chen, PRL 94, 230504 (2005), with the GLLP security bound:

    R = q * [ Q1 * (1 - h(e1)) - f * Q_mu * h(E_mu) ]   (bits per pulse)
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class SourceDetectorParams:
    mu: float = 0.5               # mean photon number of signal pulses
    rep_rate: float = 100e6       # pulses per second
    y0: float = 1e-6              # background + dark-count probability per pulse
    e_detector: float = 0.01      # misalignment error (polarisation drift etc.)
    f_ec: float = 1.16            # error-correction inefficiency
    q_sift: float = 0.5           # basis sifting factor of BB84


def h2(x):
    """Binary entropy, safe at 0 and 1."""
    x = np.clip(x, 1e-12, 1 - 1e-12)
    return -x * np.log2(x) - (1 - x) * np.log2(1 - x)


def decoy_bb84(eta, s: SourceDetectorParams = SourceDetectorParams()):
    """Return (key bits per pulse, QBER) for channel transmittance eta."""
    eta = np.asarray(eta, dtype=float)
    e0 = 0.5                                      # background clicks are random

    q_mu = s.y0 + 1 - np.exp(-eta * s.mu)        # overall gain
    e_mu = (e0 * s.y0 + s.e_detector * (1 - np.exp(-eta * s.mu))) / q_mu   # QBER

    y1 = s.y0 + eta                               # single-photon yield (eta << 1)
    q1 = y1 * s.mu * np.exp(-s.mu)                # single-photon gain
    e1 = (e0 * s.y0 + s.e_detector * eta) / y1    # single-photon error rate

    r = s.q_sift * (q1 * (1 - h2(e1)) - s.f_ec * q_mu * h2(e_mu))
    return np.maximum(r, 0.0), e_mu
