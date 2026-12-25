# Longitudinal motion: speed, acceleration, drag, braking

All quantities are SI (m, s, kg, N, W). Convert km/h to m/s by dividing by 3.6.
The x axis points forward: positive acceleration speeds the car up, and drag and
braking forces are negative.

## Speed and acceleration

Speed is `v = dx/dt`, acceleration is `a = dv/dt`. Newton's second law for the car:

    m a = F_drive - F_drag - F_brake

A lap is naturally described by distance, not time. By the chain rule,

    a = dv/dt = (dv/dx)(dx/dt) = v dv/dx     so     dx = v dv / a

## Drag and top speed

    F_drag = 1/2 rho CdA v^2 = k v^2

Drag force grows with v², so the power needed to overcome it grows with v³.
An engine of power P can push with at most `P / v`. Top speed is where the two
balance:

    P / v = k v^2     so     v_top = (P / k)^(1/3)

Because of the cube root, 10% more power gives only about 3% more top speed.

## Downforce and grip

Wings push the car down with a force that, like drag, grows with v²:

    F_down = 1/2 rho ClA v^2 = c v^2

It loads the tyres without adding mass, so total grip becomes

    F_grip(v) = mu (m g + c v^2) = mu m g + mu c v^2

The code calls `mu c` `grip_k`. `ClA` is positive downwards and 0 by default.

## Braking

The tyres can push back with at most `F_brake = F_grip(v)`. Drag helps, so

    -m v dv/dx = mu m g + K v^2,     K = k + mu c

Separating variables and integrating from v1 down to v2:

    d = m/(2K) * ln( (mu m g + K v1^2) / (mu m g + K v2^2) )

As K goes to 0 this becomes the familiar `d = (v1^2 - v2^2) / (2 mu g)`. In that
limit mass cancels: a heavier car has more grip force but needs more to stop.

## Assumptions

1. The car is a point mass on a flat, straight road, with no wind.
2. Friction `mu` is constant: no tyre temperature, wear, slip or load sensitivity.
3. `ClA` and `CdA` are constant: no change with ride height, pitch, yaw or DRS.
   Downforce is shared so that all tyres stay equally loaded for their grip.
4. All four tyres reach their grip limit together; weight transfer is ignored.
5. Brakes are strong enough that the tyres are always the limit, and act instantly.
6. Power is constant at every speed: no gears, torque curve or drivetrain loss.
7. Rolling resistance is ignored.

Parameter values in `Car` are illustrative, not measurements of a real car.
