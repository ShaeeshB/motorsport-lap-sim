# Motorsport Lap-Time Simulator

## Goal
Model a simplified racing car around a circuit and show how vehicle parameters
affect lap time.

This is an educational model, not a validated vehicle-dynamics package. Its
results are not real vehicle performance.

## Scope
Version 1 is a point-mass car on a circuit described by curvature, limited by
power, drag, braking and cornering grip.

So far: drag-limited top speed and straight-line braking distance.

## Assumptions
See [docs/longitudinal.md](docs/longitudinal.md) for equations and assumptions.

## Planned features
- [ ] Straight-line acceleration simulation with speed plots
- [ ] Circuit from straights and corners
- [ ] Cornering speed limit from grip and curvature
- [ ] Speed profile and lap time
- [ ] Comparison of two car setups on one circuit

## How to run
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/longitudinal.py
pytest
```
