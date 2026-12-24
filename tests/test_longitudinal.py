import pytest
from scipy.integrate import quad

from longitudinal import G, Car, braking_distance, top_speed


def test_drag_power_equals_engine_power_at_top_speed():
    car = Car()
    v = top_speed(car)
    assert car.drag_k * v**2 * v == pytest.approx(car.power)


def test_braking_matches_numerical_integration():
    car = Car()
    # dx = v dv / deceleration
    expected, _ = quad(lambda v: v / (car.mu * G + car.drag_k * v**2 / car.mass), 25, 80)
    assert braking_distance(car, 80, 25) == pytest.approx(expected)


def test_tiny_drag_approaches_constant_deceleration():
    car = Car(cd_a=1e-6)
    assert braking_distance(car, 50) == pytest.approx(50**2 / (2 * car.mu * G), rel=1e-4)


def test_no_speed_change_needs_no_distance():
    assert braking_distance(Car(), 40, 40) == 0


@pytest.mark.parametrize("start,end", [(20, 30), (20, -1)])
def test_rejects_impossible_speeds(start, end):
    with pytest.raises(ValueError):
        braking_distance(Car(), start, end)
