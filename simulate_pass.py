"""Simulate one overhead pass of a LEO quantum satellite and plot the results.

Run:  python simulate_pass.py --altitude 500
"""
import argparse
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from satqkd import (overhead_pass, orbital_period, DownlinkParams,
                    total_transmittance, to_db, SourceDetectorParams, decoy_bb84)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altitude", type=float, default=500, help="orbit altitude in km")
    ap.add_argument("--min-elev", type=float, default=10, help="elevation mask in degrees")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    link = DownlinkParams()
    src = SourceDetectorParams()

    t, rng, el = overhead_pass(args.altitude * 1e3, args.min_elev)
    eta = total_transmittance(rng, el, link)
    loss_db = to_db(eta)
    r_pulse, qber = decoy_bb84(eta, src)
    key_rate = r_pulse * src.rep_rate                  # bits per second
    total_key = np.trapezoid(key_rate, t)

    print(f"Altitude            : {args.altitude:.0f} km "
          f"(orbital period {orbital_period(args.altitude*1e3)/60:.1f} min)")
    print(f"Pass duration       : {t[-1]-t[0]:.0f} s above {args.min_elev:.0f} deg")
    print(f"Slant range         : {rng.min()/1e3:.0f} - {rng.max()/1e3:.0f} km")
    print(f"Channel loss        : {loss_db.min():.1f} dB (zenith) - {loss_db.max():.1f} dB (horizon)")
    print(f"QBER                : {100*qber.min():.2f} % - {100*qber.max():.2f} %")
    print(f"Peak secure key rate: {key_rate.max()/1e3:.1f} kbit/s")
    print(f"Secure key per pass : {total_key/1e6:.2f} Mbit")

    t_min = t / 60
    fig, ax = plt.subplots(2, 2, figsize=(11, 7))
    ax[0, 0].plot(t_min, el, color="#1d4ed8")
    ax[0, 0].set(title="Elevation angle", xlabel="Time from zenith (min)", ylabel="Elevation (deg)")
    ax[0, 1].plot(t_min, rng / 1e3, color="#7c3aed")
    ax[0, 1].set(title="Satellite-ground distance", xlabel="Time from zenith (min)", ylabel="Slant range (km)")
    ax[1, 0].plot(t_min, loss_db, color="#c2410c")
    ax[1, 0].set(title="Total channel loss", xlabel="Time from zenith (min)", ylabel="Loss (dB)")
    ax[1, 0].invert_yaxis()
    ax[1, 1].plot(t_min, key_rate / 1e3, color="#0d9488")
    ax[1, 1].set(title=f"Secure key rate  (total {total_key/1e6:.2f} Mbit per pass)",
                 xlabel="Time from zenith (min)", ylabel="Key rate (kbit/s)")
    for a in ax.flat:
        a.grid(alpha=0.3)
    fig.suptitle(f"Decoy-state BB84 downlink, {args.altitude:.0f} km circular orbit, overhead pass")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "satellite_pass.png"), dpi=130)

    # key per pass vs orbit altitude
    alts = np.arange(300, 1201, 50)
    keys = []
    for a in alts:
        tt, rr, ee = overhead_pass(a * 1e3, args.min_elev)
        rp, _ = decoy_bb84(total_transmittance(rr, ee, link), src)
        keys.append(np.trapezoid(rp * src.rep_rate, tt) / 1e6)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(alts, keys, "o-", color="#1d4ed8")
    ax.set(title="Secure key per overhead pass vs orbit altitude",
           xlabel="Altitude (km)", ylabel="Secure key (Mbit)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "key_vs_altitude.png"), dpi=130)


if __name__ == "__main__":
    main()
