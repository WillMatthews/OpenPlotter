"""First-order screen and support sensitivity, mm, MPa, kg, N."""

from dataclasses import dataclass
from math import pi, sqrt


@dataclass(frozen=True)
class Screen:
    width: float = 400
    height: float = 60
    thickness: float = 5
    modulus: float = 3210
    density: float = 1.19e-6
    expansion: float = 77e-6
    span: float = 400

    def __post_init__(self):
        if (
            min(
                self.width,
                self.height,
                self.thickness,
                self.modulus,
                self.density,
                self.span,
            )
            <= 0
        ):
            raise ValueError("positive dimensions required")

    @property
    def mass(self):
        return self.width * self.height * self.thickness * self.density

    def clearances(self, delta=0):
        # Worst overlap when the pane shifts to one side. Slots extend
        # between |X| 192 and 201.5. Socket dimensions held constant.
        factor = 1 + delta * self.expansion
        width = self.width * factor
        return {
            "end": 403 - width,
            "engagement": width - 393.5,
            "height": 61.4 - self.height * factor,
            "slot": 6 - self.thickness * factor,
        }

    @property
    def inertia(self):
        return self.height * self.thickness**3 / 12

    def bow(self, force):
        # Full-height line load at the span centre.
        return force * self.span**3 / (48 * self.modulus * self.inertia)

    def gap(self, force, offset=0):
        # Inner slot face Y-43 against the worst moving extent at Y-36.
        return 7 - self.bow(force) - offset

    def frequency(self):
        ei = self.modulus * self.inertia * 1e-6
        kg_per_m = self.mass * 1000 / self.width
        return pi / 2 * sqrt(ei / kg_per_m) / (self.span / 1000) ** 2

    def arm(self, modulus=1400):
        # One end takes half the pane plus its entire socket at the tip.
        load = 9.80665 * (self.mass / 2 + 9000 * 1.27e-6)
        length = 39
        inertia = 5.5 * 4.2**3 / 12
        return {
            "N": load,
            "Nmm": load * length,
            "mm": load * length**3 / (3 * modulus * inertia),
        }


if __name__ == "__main__":
    for panel in (Screen(), Screen(thickness=4.5, modulus=2200), Screen(thickness=3)):
        print(
            "mass", panel.mass, "first mode", panel.frequency(), "support", panel.arm()
        )
        for temp in (-25, 0, 25):
            print(temp, panel.clearances(temp))
        for force in (0, 0.5, 1, 2, 3):
            print(force, panel.bow(force), panel.gap(force), panel.gap(force, 1))
