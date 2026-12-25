# Motorsport Lap-Time Simulator

## Goal
Model a simplified racing car around a circuit and show how vehicle parameters
affect lap time.

This is an educational model, not a validated vehicle-dynamics package. Its
results are not real vehicle performance.

## Scope
Version 1 is a point-mass car on a circuit described by curvature, limited by
power, drag, braking and cornering grip, with optional downforce.

Version 1 simulates a flying lap and compares car setups on one sample circuit:

| Setup | Lap time (s) | Difference (s) |
|---|---|---|
| Baseline | 58.78 | |
| +10% grip | 56.82 | -1.96 |
| +10% power | 58.34 | -0.44 |
| +Downforce (and its extra drag) | 55.35 | -3.43 |

![Setup comparison](results/comparison.png)

## Assumptions
- [docs/longitudinal.md](docs/longitudinal.md): drag, top speed, downforce, braking and base assumptions
- [docs/lap-time.md](docs/lap-time.md): cornering, lap method, results and limitations

## Planned features
- [x] Straight-line acceleration simulation with speed plots
- [x] Circuit from straights and corners
- [x] Cornering speed limit from grip and curvature
- [x] Speed profile and lap time
- [x] Comparison of car setups on one circuit
- [x] Downforce

## How to run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/simulate.py   # lap times, and plots in results/
pytest
```

To try your own, edit `SETUPS` (up to 8, keeping "Baseline") in `src/simulate.py` or the segments in
`data/track.csv`.
