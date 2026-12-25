"""Straight-line point-mass calculations. SI units throughout; see docs/longitudinal.md."""
from dataclasses import dataclass
from math import log

G = 9.81  # m/s^2


@dataclass(frozen=True)
class Car:
    """Illustrative values, not data for any real car."""
    mass: float = 800.0       # kg, including driver
    power: float = 700e3      # W, at the wheels
    cd_a: float = 1.2         # m^2, drag coefficient * frontal area
    cl_a: float = 0.0         # m^2, downforce coefficient * area, positive pushes down
    mu: float = 1.6           # tyre-road friction coefficient
    air_density: float = 1.225  # kg/m^3

    @property
    def drag_k(self):
        """k in F_drag = k * v^2, kg/m."""
        return 0.5 * self.air_density * self.cd_a

    @property
    def grip_k(self):
        """Extra grip force per v^2 from downforce, kg/m."""
        return 0.5 * self.air_density * self.cl_a * self.mu

    def grip(self, v):
        """Total tyre grip force (N) at speed v (m/s)."""
        return self.mu * self.mass * G + self.grip_k * v**2


def top_speed(car):
    """Speed (m/s) at which engine power equals drag power: P = k v^3."""
    return (car.power / car.drag_k) ** (1 / 3)


def braking_distance(car, v_start, v_end=0.0):
    """Distance (m) to slow from v_start to v_end (m/s), grip-limited and helped by drag and downforce."""
    if not 0 <= v_end <= v_start:
        raise ValueError("need 0 <= v_end <= v_start (m/s)")
    k, grip = car.drag_k + car.grip_k, car.grip(0)
    return car.mass / (2 * k) * log((grip + k * v_start**2) / (grip + k * v_end**2))


if __name__ == "__main__":
    car = Car()
    fast, slow = 300 / 3.6, 100 / 3.6
    print(f"Top speed:               {top_speed(car) * 3.6:6.1f} km/h")
    print(f"Braking 300 -> 100 km/h: {braking_distance(car, fast, slow):6.1f} m")
    print(f"  same, ignoring drag:   {(fast**2 - slow**2) / (2 * car.mu * G):6.1f} m")
