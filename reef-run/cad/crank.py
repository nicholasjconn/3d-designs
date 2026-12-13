"""Print the pinion, raised crank and captive spinner as one object. All dimensions in mm."""

from manifold3d import CrossSection as C, FillRule


def turn(points):
    return C([points], FillRule.EvenOdd).revolve(96)


def crank(teeth):
    # Bed at z = 0. A continuous disk under the arm carries torque directly.
    # The hub bore ends above the 8.4 mm journal on the base.
    drive = teeth.extrude(6) + C.circle(40, 192).extrude(8.8)
    outline = C.batch_hull([C.circle(13, 96), C.circle(12.2, 96).translate((27.5, 0))])
    drive += outline.extrude(4.4).translate((0, 0, 8.8))
    drive -= C.circle(6.32, 96).extrude(9)
    # Matching 45-degree cones hold the spinner captive. The lower flange
    # runs between the base rails. No breakaway support inside the bearing.
    bore = turn([
        (0, -1), (9.75, -1), (9.35, 0), (9.35, 2.05), (6.25, 5.15),
        (6.25, 13.1), (6.35, 13.2), (6.35, 14), (0, 14),
    ])
    handle = turn([
        (0, 0), (8.2, 0), (8.65, 0.45), (8.65, 2.0), (5.8, 4.85),
        (5.8, 13.45), (10.2, 17.85), (10.2, 21), (9.4, 24),
        (9.4, 37), (10.2, 40), (10.2, 42), (9.8, 43), (8.6, 44), (0, 44),
    ])
    drive -= bore.translate((27.5, 0, 0))
    handle = handle.translate((27.5, 0, 0))
    assert drive.min_gap(handle, 1) > 0.39
    return drive, handle
