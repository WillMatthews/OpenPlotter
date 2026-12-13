"""Sensitivity study of an open U-shaped flexible pen harness. SI inputs."""

from dataclasses import dataclass
from math import pi


@dataclass(frozen=True)
class Loop:
    # SI. Secant stiffness and mass are sensitivity inputs, not supplier ratings.
    radius: float = 0.019
    straight: float = 0.174
    fixed: float = 0.020
    moving: float = 0.027
    width: float = 0.005
    thickness: float = 0.0004
    modulus: float = 2e9
    kg_per_m: float = 0.010

    def legs(self, x):
        if not -0.132 <= x <= 0.130:
            raise ValueError("outside X stroke")
        b = (self.fixed + self.moving + x - self.straight) / 2
        lengths = (self.fixed - b, x + self.moving - b)
        if min(lengths) < 0:
            raise ValueError("negative tangent")
        return lengths

    @property
    def length(self):
        return self.straight + pi * self.radius

    @property
    def rigidity(self):
        return self.modulus * self.width * self.thickness**3 / 12

    @property
    def strain(self):
        return self.thickness / (2 * self.radius)

    @property
    def moment(self):
        return self.rigidity / self.radius

    def sag(self, x, *, supported):
        # Upper leg, simply supported at the bend and mast or unrestrained
        # at its bend. Linear beam only. Large deflections flag invalid runs.
        _, length = self.legs(x)
        k = 5 / 384 if supported else 1 / 8
        return k * self.kg_per_m * 9.81 * length**4 / self.rigidity


def voltage(length, current, *, ohm_per_m=0.15, contacts=0.08, supply=5.1):
    if min(length, current, ohm_per_m, contacts, supply) < 0:
        raise ValueError("negative electrical input")
    return supply - current * (2 * length * ohm_per_m + contacts)


if __name__ == "__main__":
    for t in (0.3, 0.35, 0.4, 0.45, 0.5):
        loop = Loop(thickness=t / 1000)
        print(
            f"{t:.2f} mm   {100 * loop.strain:.2f}%   {loop.moment * 1000:.2f} N mm   "
            f"{loop.sag(0.130, supported=True) * 1000:.1f} / {loop.sag(0.130, supported=False) * 1000:.1f} mm"
        )
    for size in (0.6, 0.8, 1.0):
        print(
            f"{size:.1f} m   {voltage(size, 0.8):.3f} V   {voltage(size, 0.8, supply=5.0):.3f} V"
        )
