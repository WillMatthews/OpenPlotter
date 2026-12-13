"""Gravity deflection screen for a 7 degree acrylic window. N, mm, MPa."""

from dataclasses import dataclass
from math import cos, radians

G = 9.80665
DENSITY = 1.19e-6  # kg/mm3
ANGLE = 7
GAP = 0.963  # conservative original link clearance normal to glazing
NORMAL = cos(radians(ANGLE))


@dataclass(frozen=True)
class Seat:
    name: str
    span: float
    depth: float
    rise: float

    def deflection(self, thickness=3, modulus=3210, force=0):
        """Simply supported width strips under gravity and optional line at midspan."""
        if min(thickness, modulus) <= 0:
            raise ValueError("Need positive thickness and modulus")
        stiffness = modulus * self.depth * thickness**3 / 12
        load = self.depth * thickness * DENSITY * G * NORMAL
        return (5 * load * self.span**4 / 384 + force * self.span**3 / 48) / stiffness

    def margin(self, thickness=3, modulus=3210, force=0, loss=0):
        return GAP + self.rise - self.deflection(thickness, modulus, force) - loss


ORIGINAL = Seat("flush", 359, 102, 0)
RAISED = Seat("lift-off", 357, 99, 2.5)
TRIALS = (
    ("nominal", 3, 3210, 0, 0),
    ("ledge 0.5 low", 3, 3210, 0, 0.5),
    ("thin + softer", 2.7, 2200, 0, 0.5),
    ("low stiffness", 3, 1200, 0, 0.5),
    ("2 N centre", 3, 3210, 2, 0.5),
    ("4 mm", 4, 3210, 0, 0),
)


def report():
    for name, t, e, f, l in TRIALS:
        for seat in (ORIGINAL, RAISED):
            print(
                f"{name:16} {seat.name:9} sag {seat.deflection(t, e, f):6.3f}  gap {seat.margin(t, e, f, l):+6.3f} mm"
            )


if __name__ == "__main__":
    report()
