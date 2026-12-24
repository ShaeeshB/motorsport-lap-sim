"""Circuit as constant-curvature cells; see docs/lap-time.md."""
import csv
from math import ceil, isfinite

import numpy as np


def load_segments(path):
    """Read (length_m, radius_m) rows. Radius is inf on straights, + for left, - for right."""
    with open(path, newline="") as f:
        return [(float(row["length_m"]), float(row["radius_m"])) for row in csv.DictReader(f)]


def discretise(segments, step=1.0):
    """Split segments into cells no longer than step (m). Return cell lengths and curvatures (1/m)."""
    if not segments or not step > 0:
        raise ValueError("need at least one segment and step > 0")
    lengths, curvatures = [], []
    for length, radius in segments:
        if not (length > 0 and isfinite(length)) or not abs(radius) > 0:
            raise ValueError(f"bad segment: length {length} m, radius {radius} m")
        n = ceil(length / step)
        lengths += [length / n] * n
        curvatures += [1 / radius] * n
    return np.array(lengths), np.array(curvatures)
