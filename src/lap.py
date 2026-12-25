"""Acceleration run, speed profile and lap time. SI units; see docs/lap-time.md."""
from math import sqrt

import numpy as np

from longitudinal import top_speed


def speed_limit(car, curvature):
    """Highest speed (m/s) the car can hold at this curvature, set by grip or power."""
    # Tyres must supply cornering force and the drive force that cancels drag.
    demand = np.hypot(car.mass * curvature, car.drag_k)
    top = top_speed(car)
    # If grip still covers demand at top speed, power is the limit (downforce can outgrow demand).
    return np.sqrt(car.grip(0) / np.maximum(demand - car.grip_k, car.grip(0) / top**2))


def spare_grip(car, v, curvature):
    """Tyre force (N) left for driving or braking after cornering (friction circle)."""
    return sqrt(max(0.0, car.grip(v)**2 - (car.mass * v**2 * curvature) ** 2))


def drive_acceleration(car, v, curvature=0.0):
    """Full-throttle acceleration (m/s^2), limited by spare grip or power, minus drag."""
    drive = spare_grip(car, v, curvature)
    if drive * v > car.power:
        drive = car.power / v
    return (drive - car.drag_k * v**2) / car.mass


def braking_deceleration(car, v, curvature=0.0):
    """Full-braking deceleration (m/s^2, positive), including drag."""
    return (spare_grip(car, v, curvature) + car.drag_k * v**2) / car.mass


def _march(car, v0, dx, curvature, limit, rate):
    """Step v^2 -> v^2 + 2 a dx through the cells, never exceeding the limit at each node."""
    v = [v0]
    for step, k, cap in zip(dx, curvature, limit[1:]):
        v.append(min(cap, sqrt(max(0.0, v[-1] ** 2 + 2 * rate(car, v[-1], k) * step))))
    return np.array(v)


def travel_time(dx, v):
    """Elapsed time (s) at each node, taking constant acceleration within a cell."""
    return np.concatenate([[0.0], np.cumsum(2 * dx / (v[:-1] + v[1:]))])


def standing_start(car, distance, step=1.0):
    """Full throttle from rest on a straight. Return position (m), speed (m/s) and time (s)."""
    x = np.linspace(0, distance, max(1, round(distance / step)) + 1)
    dx = np.diff(x)
    v = _march(car, 0.0, dx, np.zeros_like(dx), np.full_like(x, top_speed(car)), drive_acceleration)
    return x, v, travel_time(dx, v)


def flying_lap(car, dx, curvature):
    """Fastest repeating lap. Return position (m), speed (m/s) and time (s) at each node."""
    cell_limit = speed_limit(car, curvature)
    node_limit = np.minimum(cell_limit, np.roll(cell_limit, 1))  # node i joins cells i-1 and i
    # The slowest point is always reached at its limit, so one lap from there closes on itself.
    start = int(np.argmin(node_limit))
    d, k = np.roll(dx, -start), np.roll(curvature, -start)
    limit = np.roll(node_limit, -start)
    limit = np.append(limit, limit[0])
    v = _march(car, limit[0], d, k, limit, drive_acceleration)
    v = _march(car, v[-1], d[::-1], k[::-1], v[::-1], braking_deceleration)[::-1]
    v = np.roll(v[:-1], start)
    v = np.append(v, v[0])
    return np.concatenate([[0.0], np.cumsum(dx)]), v, travel_time(dx, v)
