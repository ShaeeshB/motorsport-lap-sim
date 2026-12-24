from dataclasses import replace
from math import pi

import numpy as np
import pytest

from lap import braking_deceleration, drive_acceleration, flying_lap, speed_limit, standing_start
from longitudinal import G, Car, braking_distance, top_speed
from simulate import ROOT
from track import discretise, load_segments

CAR = Car()
SEGMENTS = load_segments(ROOT / "data" / "track.csv")


def lap_time(car=CAR, segments=SEGMENTS, step=1.0):
    return flying_lap(car, *discretise(segments, step))[2][-1]


def test_standing_start_is_grip_limited_then_reaches_top_speed():
    assert drive_acceleration(CAR, 0) == pytest.approx(CAR.mu * G)
    _, v, _ = standing_start(CAR, 20_000)
    assert np.all(np.diff(v) >= 0)
    assert v[-1] == pytest.approx(top_speed(CAR), rel=1e-3)


def test_standing_start_without_drag_or_power_limit_is_uniform_acceleration():
    car = Car(cd_a=1e-9, power=1e12)
    _, v, t = standing_start(car, 100)
    assert v[-1] == pytest.approx((2 * car.mu * G * 100) ** 0.5)
    assert t[-1] == pytest.approx((2 * 100 / (car.mu * G)) ** 0.5)


def test_corner_limit_is_sqrt_mu_g_r_without_drag():
    assert speed_limit(Car(cd_a=1e-9), 1 / 50) == pytest.approx((CAR.mu * G * 50) ** 0.5)


def test_forces_balance_at_corner_limit():
    k = 1 / 50
    assert drive_acceleration(CAR, float(speed_limit(CAR, k)), k) == pytest.approx(0, abs=1e-6)


def test_circle_is_lapped_at_constant_speed():
    expected = 2 * pi * 50 / speed_limit(CAR, 1 / 50)
    assert lap_time(segments=[(2 * pi * 50, 50)]) == pytest.approx(expected)


def test_braking_in_lap_matches_braking_distance():
    dx, k = discretise([(3000, float("inf")), (100, 50)], step=0.1)
    x, v, _ = flying_lap(CAR, dx, k)
    peak, corner = int(np.argmax(v)), int(np.searchsorted(x, 3000))
    assert 3000 - x[peak] == pytest.approx(braking_distance(CAR, v[peak], v[corner]), abs=0.5)


def test_lap_respects_limits_and_closes():
    dx, k = discretise(SEGMENTS)
    _, v, _ = flying_lap(CAR, dx, k)
    limit = speed_limit(CAR, k)
    assert v[0] == v[-1]
    assert np.all(v[:-1] <= limit + 1e-9) and np.all(v[1:] <= limit + 1e-9)
    a = np.diff(v**2) / (2 * dx)
    for i, cell in enumerate(k):
        assert a[i] <= drive_acceleration(CAR, v[i], cell) + 1e-9
        assert -a[i] <= braking_deceleration(CAR, v[i + 1], cell) + 1e-9


def test_lap_time_does_not_depend_on_start_line_or_corner_direction():
    base = lap_time()
    assert lap_time(segments=SEGMENTS[4:] + SEGMENTS[:4]) == pytest.approx(base)
    assert lap_time(segments=[(length, -r) for length, r in SEGMENTS]) == pytest.approx(base)


def test_lap_time_is_repeatable_and_converged():
    assert lap_time() == lap_time()
    assert lap_time() == pytest.approx(lap_time(step=0.1), rel=2e-3)


@pytest.mark.parametrize("change", [{"mu": 1.76}, {"power": 770e3}, {"mass": 720}, {"cd_a": 1.08}])
def test_better_car_is_faster(change):
    assert lap_time(replace(CAR, **change)) < lap_time()


@pytest.mark.parametrize("segments", [[], [(0, 50)], [(-5, 50)], [(100, 0)], [(100, float("nan"))]])
def test_rejects_bad_tracks(segments):
    with pytest.raises(ValueError):
        discretise(segments)
