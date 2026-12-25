# Lap-time simulator v1: method and results

**Question:** on one circuit, how much time do 10% more grip, 10% more power or
added downforce save?

All results are simulated with illustrative parameters. They are not the
performance of any real car. Drag, top speed, downforce and braking are derived in
[longitudinal.md](longitudinal.md); this note adds acceleration, corners and the lap.

## 1. Circuit

`data/track.csv` lists segments of constant radius R: `inf` on straights,
positive for left, negative for right. Curvature is `kappa = 1 / R`. Segments are
cut into cells of at most 1 m. The circuit is fictional. Its corners add up to
360°, but its map position has not been checked to close; only distance and
curvature enter the model.

## 2. Driving force

The engine can deliver `P / v`, which is unbounded as v goes to 0. The tyres cap it:

    F_drive = min(P / v, F_grip(v))       (on a straight)
    a = (F_drive - k v^2) / m

`F_grip(v) = mu m g + mu c v^2`, where c is zero without downforce. For the
baseline car the two limits cross at `v = P / (mu m g)`, about 201 km/h.
Below that the car is grip-limited, above it power-limited. This is the kink in
the acceleration plot:

![Standing start](../results/standing_start.png)

## 3. Cornering limit

Following a curve needs a sideways force `m v^2 kappa`. If that used all the grip
and there were no downforce, `v = sqrt(mu g R)`. But holding a constant speed also needs a drive force equal to
drag, and one tyre supplies both. Forces at right angles add by Pythagoras:

    (m v^2 kappa)^2 + (k v^2)^2 = (mu m g + mu c v^2)^2

Taking the square root of both sides leaves v² as the only unknown:

    v_max = sqrt( mu m g / ( sqrt( (m kappa)^2 + k^2 ) - mu c ) )

With k = c = 0 this returns `sqrt(mu g R)`. The limit is also capped at top speed.

Demand and downforce grip both grow with v². If `mu c` is at least as large as
the inner square root, grip grows as fast as demand and there is no grip limit at
any speed: only power limits the car. The code then uses top speed.

## 4. Friction circle

Grip not used for cornering is available for driving or braking:

    F_spare = sqrt( F_grip(v)^2 - (m v^2 kappa)^2 )

    a_drive = ( min(P / v, F_spare) - k v^2 ) / m
    a_brake = ( F_spare + k v^2 ) / m

## 5. Speed profile

From `v dv = a dx`, with a held constant across a cell of length dx:

    v_next^2 = v^2 + 2 a dx

1. Compute the speed limit everywhere.
2. Start at the slowest point of the circuit. The car can always reach and hold
   that speed, so the lap starts and ends there at the same speed: a flying lap.
3. **Forward pass:** accelerate as hard as possible, never exceeding the limit.
4. **Backward pass:** go round in reverse with `a_brake`, lowering any speed from
   which the car could not slow down in time.

## 6. Lap time

At constant acceleration the mean speed in a cell is the average of its ends, so

    dt = 2 dx / (v_i + v_(i+1)),     lap time = sum of dt

## Results

Baseline: 800 kg, 700 kW, CdA 1.2 m², mu 1.6. Circuit length 3289 m.

| Setup | Lap time (s) | Difference (s) | Min speed (km/h) | Max speed (km/h) |
|---|---|---|---|---|
| Baseline | 58.78 | | 78.1 | 344.2 |
| +10% grip | 56.82 | -1.96 | 81.9 | 345.0 |
| +10% power | 58.34 | -0.44 | 78.1 | 354.7 |
| +Downforce | 55.35 | -3.43 | 81.1 | 325.5 |

"+Downforce" adds ClA 2.0 m² and raises CdA from 1.2 to 1.5 m², because wings
also add drag. Both numbers are illustrative.

![Speed profile](../results/speed_profile.png)
![Comparison](../results/comparison.png)

**Why grip beats power here.** Grip raises corner speed by about `sqrt(1.1)`, or 5%,
shortens braking, and improves acceleration below about 200 km/h. The time
difference falls through every braking zone and corner. Power helps only above
about 200 km/h, so its gain comes on the straights, mostly the two longest, and
drag growing as v² limits it.

**What downforce does.** Its benefit grows with speed. The limit in the 30 m
corner rises only from 78 to 81 km/h, but in the 120 m corner from 156 to
185 km/h. Braking from 300 to 100 km/h takes 110 m instead of 162 m. The cost is
19 km/h of maximum speed. Separating the two effects:

| Change | Lap time (s) |
|---|---|
| Baseline | 58.78 |
| Extra drag only (CdA 1.5) | 59.40 |
| Downforce only (ClA 2.0) | 54.56 |
| Both | 55.35 |

With ClA 2.0, the gain disappears only when CdA reaches somewhere between 2 and
3 m² (56.68 s and 59.33 s).

## Checks

- Shrinking cells from 1 m to 0.05 m changes the baseline lap by 0.006 s and the downforce lap by 0.003 s.
- A constant-radius circle gives exactly `2 pi R / v_max`.
- Braking in the lap matches the closed-form braking distance.
- Every cell respects the speed, drive and braking limits.
- Lap time is unchanged by moving the start line or mirroring the circuit.

These show the equations are solved correctly. They do not show that the model
matches a real car; nothing has been compared with measured data.

## Limitations

The assumptions in [longitudinal.md](longitudinal.md) still apply, except that
the road may now curve. In addition:

1. Downforce and drag coefficients are constant, and grip rises in proportion to
   load. Real tyres gain less grip per extra newton, so the benefit is overstated.
2. The whole car's weight provides traction, like ideal four-wheel drive. A
   rear-wheel-drive car would launch more slowly.
3. Grip is equal in all directions (a circle, not an ellipse).
4. The driver is perfect and follows a fixed line; no racing line is optimised.
5. Curvature jumps at corner entry and exit, where a real car turns in gradually.
6. "+10% grip" and "+10% power" are not equal in cost or difficulty, so this does
   not say which upgrade is the better one to pursue.

## Conclusion

For this circuit and this car, 10% more grip saves about 2.0 s and 10% more power
about 0.4 s. The downforce package saves about 3.4 s despite its drag, but its size
was chosen for illustration, so it is not a like-for-like comparison with the 10%
changes. The ranking depends on the circuit: longer straights favour power and
low drag.
