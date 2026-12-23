"""Sensitivity of the upper jaw to hinge drag over one bite. Units mm, g, s."""

from math import cos, radians, sin

import numpy as np

from motion import bite, TX, JX, PAD

# Mass properties estimated from the H2D slices for the head (plate 1) and rod (plate 5).
# Replace these if the head, slicing profile or materials change.
HEAD_G = 6.733353
ROD_G = 0.358204
X, Z = 14.76136, 0.50506  # head center of mass relative to hinge when closed
R2 = 347.88053  # mean squared radius from hinge axis, mm²
TIP_RADIUS = 36
STEP = 0.0002


def travel_rate(q):
    """Vertical movement of the lifter per radian of head rotation."""
    return (TX - JX - PAD - 5.4 * sin(q)) / cos(q) ** 2


def max_lag(rpm, drag, rod=0):
    """Largest tip lag in mm. The cam can push the head up but cannot pull."""
    # Three bites per two crank turns. Start at the crest.
    times = np.linspace(0, 40 / rpm, 2001)
    stops = [bite(radians(254 + 3 * rpm * t)) for t in times]
    cam = np.interp(np.arange(0, times[-1] + STEP, STEP), times, stops)
    q, speed, lag = cam[0], 0, 0

    def inertia(angle):
        return HEAD_G * R2 + rod * travel_rate(angle) ** 2

    for prev, stop in zip(cam, cam[1:]):
        gravity = 9810 * (HEAD_G * (X * cos(q) - Z * sin(q)) + rod * travel_rate(q))
        slope = (inertia(q + 1e-5) - inertia(q - 1e-5)) / 2e-5
        speed -= STEP * (gravity + 0.5 * slope * speed**2) / inertia(q)
        # Constant opposing torque, converted from N mm to g mm²/s².
        friction = STEP * drag * 1e6 / inertia(q)
        speed = np.sign(speed) * max(0, abs(speed) - friction)
        q += STEP * speed
        if q < stop:
            q, speed = stop, (stop - prev) / STEP
        lag = max(lag, TIP_RADIUS * (q - stop))
    return lag


if __name__ == "__main__":
    for mass in (0, ROD_G):
        print(f"Rod mass {mass:.3f} g. Maximum tip lag (mm)")
        print("Drag (N mm)    30 rpm    60 rpm   120 rpm")
        for torque in (0.50, 0.70, 0.75, 0.80):
            row = [max_lag(rpm, torque, mass) for rpm in (30, 60, 120)]
            print(f"{torque:11.2f}" + "".join(f"{x:10.4f}" for x in row))
