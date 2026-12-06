# Satellite-to-Ground Quantum Key Distribution Simulator

A Python simulator for **quantum key distribution (QKD) from a low-Earth-orbit satellite to a ground station**, the idea behind satellite quantum communication missions such as China's Micius.

It models one satellite pass end to end:

1. **Orbit geometry**: elevation angle and satellite–ground distance during an overhead pass
2. **Optical downlink**: beam diffraction, pointing jitter, atmospheric absorption, receiver and detector efficiency
3. **Secure key rate**: decoy-state BB84 with weak laser pulses
4. **BB84 protocol, photon by photon**: sifting, error estimation, and detection of an intercept-resend eavesdropper

## Results

Default settings: 500 km orbit, 850 nm, 1 m ground telescope, 100 MHz source, 10° elevation mask.

![Satellite pass](results/satellite_pass.png)

| Quantity | Value |
|---|---|
| Pass duration above 10° | ~7.4 min |
| Slant range | 500 – 1697 km |
| Channel loss | 21.6 dB (zenith) – 36.8 dB (low elevation) |
| QBER | 1.0 – 1.5 % |
| Secure key per pass (asymptotic) | ~12 Mbit |

**Eavesdropper detection.** If Eve measures and re-sends photons, she disturbs about 25 % of the bits she touches. When the QBER rises above ~11 %, BB84 can no longer guarantee a secure key and Alice and Bob abort.

![Eavesdropper](results/eavesdropper_qber.png)

**Orbit altitude trade-off.** Higher orbits are visible for longer but the beam spreads more, so less key is produced per pass.

![Key vs altitude](results/key_vs_altitude.png)

## How it works

**Geometry.** For a circular orbit of radius *r = R<sub>E</sub> + h*, the slant range at Earth-central angle θ is

d = √(R<sub>E</sub>² + r² − 2 R<sub>E</sub> r cos θ),  sin(elevation) = (r cos θ − R<sub>E</sub>) / d

**Channel transmittance.** η = η<sub>geo</sub> · η<sub>atm</sub> · η<sub>rx</sub> · η<sub>det</sub>

- η<sub>geo</sub>: fraction of a Gaussian beam (diffraction + pointing jitter) collected by the telescope, 1 − exp(−2a²/w²)
- η<sub>atm</sub> = T<sub>zenith</sub><sup>1/sin(elevation)</sup>: more air to cross at low elevation

**Key rate.** Decoy-state BB84 with the GLLP bound (Lo, Ma & Chen, 2005):

R = q · [ Q<sub>1</sub>(1 − h(e<sub>1</sub>)) − f · Q<sub>μ</sub> · h(E<sub>μ</sub>) ]

where Q<sub>1</sub> and e<sub>1</sub> are the gain and error of single-photon pulses, Q<sub>μ</sub> and E<sub>μ</sub> the overall gain and QBER, and h the binary entropy.

## Run it

```bash
pip install -r requirements.txt
python simulate_pass.py                 # default 500 km orbit
python simulate_pass.py --altitude 800  # try another altitude
python eavesdropper_demo.py
```

Plots are saved in `results/`. All link and source parameters can be changed in `satqkd/channel.py` and `satqkd/keyrate.py`.

## Project structure

```
satqkd/
  orbit.py      pass geometry
  channel.py    optical downlink losses
  keyrate.py    decoy-state BB84 secure key rate
  bb84.py       photon-by-photon BB84 Monte Carlo with optional eavesdropper
simulate_pass.py       full satellite pass + altitude sweep
eavesdropper_demo.py   intercept-resend attack demo
```

## Limitations

This is a simplified, educational model:

- Overhead passes only, non-rotating Earth, clear night sky
- No atmospheric turbulence beyond a pointing-jitter term
- **Asymptotic key rate** (infinite decoys, infinite key length), so it is an *upper bound*. Real systems lose a lot more to finite-key effects, practical decoy settings and duty cycle. Micius reported key rates of around a kilobit per second, well below this model's ideal figures.

Possible extensions: finite-key analysis, turbulence models (Rytov variance, beam wander), daytime background light, entanglement-based (E91/BBM92) links between two ground stations.

## References

- C. H. Bennett and G. Brassard, *Quantum cryptography: Public key distribution and coin tossing* (1984)
- H.-K. Lo, X. Ma and K. Chen, *Decoy State Quantum Key Distribution*, Phys. Rev. Lett. 94, 230504 (2005)
- S.-K. Liao et al., *Satellite-to-ground quantum key distribution*, Nature 549, 43–47 (2017)

## Author

Fatima Tu Zahra, Electrical Engineering undergrad
