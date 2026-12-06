"""Show how an intercept-resend eavesdropper is detected through the QBER.

Run:  python eavesdropper_demo.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from satqkd import run_bb84

N = 200_000
ETA = 1e-2          # keep the demo fast; real downlinks are ~1e-3 to 1e-4
THRESHOLD = 0.11    # BB84 cannot produce a secure key above ~11 % QBER


def main():
    os.makedirs("results", exist_ok=True)

    normal = run_bb84(N, eta=ETA, channel_error=0.01, eve=False, seed=1)
    attacked = run_bb84(N, eta=ETA, channel_error=0.01, eve=True, seed=1)

    for name, r in [("Without Eve", normal), ("With Eve", attacked)]:
        status = "ABORT - eavesdropper detected" if r.qber > THRESHOLD else "secure, keep the key"
        print(f"{name:12s}: sent {r.sent}, detected {r.detected}, sifted {r.sifted}, "
              f"QBER {100*r.qber:.1f} %  -> {status}")

    # QBER as Eve attacks a growing fraction of photons
    fractions = np.linspace(0, 1, 11)
    qbers = []
    for f in fractions:
        n_eve = int(f * N)
        a = run_bb84(n_eve, ETA, 0.01, eve=True, seed=3) if n_eve else None
        b = run_bb84(N - n_eve, ETA, 0.01, eve=False, seed=4) if n_eve < N else None
        errs = sum(r.qber * r.sifted for r in (a, b) if r and r.sifted)
        sift = sum(r.sifted for r in (a, b) if r)
        qbers.append(errs / sift)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(100 * fractions, 100 * np.array(qbers), "o-", color="#c2410c", label="Simulated QBER")
    ax.axhline(100 * THRESHOLD, color="#0d9488", ls="--", label="Security threshold (11 %)")
    ax.set(title="Intercept-resend attack raises the error rate",
           xlabel="Photons intercepted by Eve (%)", ylabel="QBER (%)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("results/eavesdropper_qber.png", dpi=130)


if __name__ == "__main__":
    main()
