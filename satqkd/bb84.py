"""Monte Carlo simulation of the BB84 protocol, photon by photon.

Alice sends random bits in random bases (Z = rectilinear, X = diagonal).
Photons are lost with probability 1 - eta. Bob measures in random bases.
They keep only the rounds where the bases match (sifting) and compare a
sample to estimate the quantum bit error rate (QBER).

An optional eavesdropper (Eve) performs an intercept-resend attack: she
measures each photon in a random basis and sends a new one. When she picks
the wrong basis she disturbs the state, which shows up as ~25 % QBER.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class BB84Result:
    sent: int
    detected: int
    sifted: int
    qber: float


def run_bb84(n_pulses, eta=1.0, channel_error=0.01, eve=False, seed=None):
    rng = np.random.default_rng(seed)

    alice_bits = rng.integers(0, 2, n_pulses)
    alice_bases = rng.integers(0, 2, n_pulses)

    # state travelling in the channel: (bit, basis)
    bits, bases = alice_bits.copy(), alice_bases.copy()

    if eve:
        eve_bases = rng.integers(0, 2, n_pulses)
        wrong = eve_bases != bases
        # measuring in the wrong basis gives a random result
        bits = np.where(wrong, rng.integers(0, 2, n_pulses), bits)
        bases = eve_bases                         # she re-sends in her basis

    # loss in the channel
    arrived = rng.random(n_pulses) < eta

    bob_bases = rng.integers(0, 2, n_pulses)
    bob_bits = np.where(bob_bases == bases, bits, rng.integers(0, 2, n_pulses))

    # imperfect optics flip a small fraction of bits
    flips = rng.random(n_pulses) < channel_error
    bob_bits = bob_bits ^ flips

    sift = arrived & (alice_bases == bob_bases)
    errors = np.count_nonzero(alice_bits[sift] != bob_bits[sift])
    n_sift = int(np.count_nonzero(sift))
    qber = errors / n_sift if n_sift else float("nan")

    return BB84Result(n_pulses, int(arrived.sum()), n_sift, qber)
