"""Quasi-static paper bend, traction and handoff bounds in N, mm, s."""

import argparse
import itertools
import json
from dataclasses import asdict, dataclass, replace
from math import exp, hypot, isfinite, pi, sin, sqrt

import feeder as f


@dataclass(frozen=True)
class Stock:
    """Effective properties and bench inputs, all loads summed across both tyres."""

    thickness_mm: float = f.PAPER
    gsm: float = 80
    modulus_mpa: float = 1800
    width_mm: float = f.WIDTH
    radius_mm: float = f.RADIUS
    rest_gap_mm: float = f.REST_GAP
    channel_mm: float = f.GUIDE_GAP
    tyre_mu: float = 1.0
    pad_mu: float = 0.50
    sheet_mu: float = 0.25
    guide_mu: float = 0.20
    deck_mu: float = 0.15
    pick_n: float = 0.45
    separator_n: float = 2.0
    platen_n: float = 0.45
    relay_n: float = 2.0
    torque_nmm: float = 25
    acceleration_mm_s2: float = 200
    transition_mm: float = 12
    contact_stiffness_n_mm: float = 4
    overfeed_fraction: float = 0
    recovery: float = 0.5

    def __post_init__(self):
        signed = {"overfeed_fraction"}
        zero_allowed = {"recovery", "rest_gap_mm", "acceleration_mm_s2", "torque_nmm"}
        for key, value in asdict(self).items():
            if (
                not isfinite(value)
                or (key not in signed and value < 0)
                or (
                    key not in signed | zero_allowed
                    and not key.endswith(("_mu", "_n"))
                    and value == 0
                )
            ):
                raise ValueError(f"invalid feed parameter {key}")
        if (
            self.recovery > 1
            or abs(self.overfeed_fraction) > 1
            or self.radius_mm <= self.thickness_mm / 2
        ):
            raise ValueError("invalid recovery, overfeed or bend radius")

    @property
    def rigidity(self):
        return self.modulus_mpa * self.width_mm * self.thickness_mm**3 / 12

    @property
    def mass_per_mm(self):
        return self.gsm * self.width_mm * 1e-9

    def grip(self, load):
        return min(load * self.tyre_mu, self.torque_nmm / f.TYRE_RADIUS)


def spans(stock):
    """Unroll the two tangents and quarter arc from the bottom of a fresh stack."""
    arc_start = f.STACK_Z - f.BEND_Z
    arc_end = arc_start + stock.radius_mm * pi / 2
    back = f.TONGUE - f.RAMP_REAR
    front = f.RAMP_FRONT - f.FLAT_END
    height = f.NIP - f.DECK_Z
    relay = arc_end + f.BEND_Y - f.TRANSFER_Y + hypot(back, height) - back
    grit = relay + f.TRANSFER_Y + hypot(front, height) - front
    return {
        "pick": f.STACK_Z - f.PICK_Z,
        "pad": f.STACK_Z - f.PAD_Z,
        "turn_in": arc_start,
        "turn_out": arc_end,
        "relay": relay,
        "grit": grit,
    }


def column(stock, length, load):
    """Euler bounds for a straight strip. Lateral deck contact is unilateral."""
    pinned = pi**2 * stock.rigidity / length**2
    k = stock.modulus_mpa * stock.width_mm * stock.thickness_mm / length
    return {
        "span_mm": length,
        "compression_n": load,
        "pinned_n": pinned,
        "free_n": pinned / 4,
        "shortening_mm": load / k,
        "pinned_margin_n": pinned - load,
    }


def handoff(stock, length, rate, traction, load, free_span, driven_mm=None):
    """A transiently slower downstream nip compresses the sheet between contacts."""
    out = column(stock, free_span, load)
    overlap = max(0, f.LENGTH - length)
    driven = overlap if driven_mm is None else min(overlap, driven_mm)
    imposed = driven * stock.overfeed_fraction
    axial = stock.modulus_mpa * stock.width_mm * stock.thickness_mm / length
    coupled = 1 / (1 / axial + 1 / stock.contact_stiffness_n_mm)
    force = abs(imposed) * coupled
    limit = max(0, out["pinned_margin_n"])
    slip = max(0, traction)
    if imposed <= 0:
        mode = "matched" if imposed == 0 else "tension" if force <= slip else "slip"
    elif min(limit, slip) >= force:
        mode = "compressed"
    elif slip < limit:
        mode = "slip"
    else:
        mode = "buckling risk"
    excess = max(0, imposed - limit / coupled) if mode == "buckling risk" else 0
    out.update(
        nip_spacing_mm=length,
        overlap_mm=overlap,
        overlap_s=overlap / rate,
        driven_mm=driven,
        imposed_mm=imposed,
        extra_force_n=min(force, slip, limit) if imposed >= 0 else -min(force, slip),
        traction_reserve_n=slip,
        mode=mode,
        buckle_overfeed_fraction=limit / (coupled * driven) if driven else None,
        bow_mm=2 / pi * sqrt(excess * free_span),
    )
    return out


def analyse(stock, speed=20, step=0.5):
    if not (0 < speed <= 250 and 0.05 <= step <= 5):
        raise ValueError("speed in (0,250] mm/s and integration step 0.05..5 mm")
    s = spans(stock)
    start, end = s["turn_in"], s["turn_out"]
    radius = stock.radius_mm
    rigidity = stock.rigidity
    # Energy per unit arc length has dimensions of force.
    bend_cost = rigidity / (2 * radius**2)
    gravity = 9.81
    acceleration = stock.acceleration_mm_s2 / 1000
    mass = stock.mass_per_mm * f.LENGTH
    inertial = mass * acceleration
    drag = stock.mass_per_mm * gravity * stock.deck_mu
    pad = stock.separator_n * stock.pad_mu
    pickup_loss = stock.sheet_mu * stock.pick_n
    # Gravity aids travel but cannot substitute for a controlled pickup.
    picker = stock.grip(stock.pick_n) - max(0, pickup_loss - mass * gravity + inertial)
    reject = (stock.pad_mu - stock.sheet_mu) * stock.separator_n
    # A cosine change of curvature over transition_mm gives this absolute
    # integrated bending shear reaction per end. Use it as a friction screen.
    reaction = pi * rigidity / (radius * stock.transition_mm)
    peaks = {
        "bend_push_n": 0.0,
        "separator_n": 0.0,
        "relay_n": 0.0,
        "turn_drag_n": 0.0,
        "pad_drive_n": 0.0,
        "upstream_tail_n": 0.0,
    }
    peak_at = {}

    def peak(key, val):
        if val > peaks[key]:
            peaks[key] = val
            peak_at[key] = lead

    # Sample either side of abrupt contact changes as well as interior points.
    # Include exact station transitions in addition to the integration grid.
    boundaries = [
        s["pad"],
        start,
        end,
        s["relay"],
        f.LENGTH,
        s["pad"] + f.LENGTH,
        start + f.LENGTH,
        end + f.LENGTH,
        s["grit"],
    ]
    samples = {value + offset for value in boundaries for offset in (0, -1e-7)}
    samples.update(i * step for i in range(int(s["grit"] / step) + 1))
    for lead in sorted(samples):
        if lead < s["pad"]:
            continue
        tail = lead - f.LENGTH
        arc = max(0, min(end, lead) - max(start, tail))
        angle = arc / radius
        vertical = max(0, min(start, lead) - tail)
        if arc > 0:
            # Gravity component parallel to travel integrated over the arc.
            a = max(tail - start, 0) / radius
            b = min(lead - start, end - start) / radius
            vertical += radius * (sin(b) - sin(a))
        assist = vertical * stock.mass_per_mm * gravity
        horizontal = max(0, lead - max(end, tail))
        surface = horizontal * drag
        # Formation consumes elastic work; only a fraction returns on unbending.
        elastic = bend_cost * (
            (start <= lead < end) - stock.recovery * (start <= tail < end)
        )
        rubbing = 2 * reaction * stock.guide_mu * min(1, arc / stock.transition_mm)
        # Screening allowance for normal force induced by axial load in a guide.
        factor = exp(stock.guide_mu * angle)
        backing = pad if tail <= s["pad"] else 0
        stack = stock.sheet_mu * stock.platen_n if tail < 0 else 0
        peak("turn_drag_n", rubbing)
        if lead <= s["relay"]:
            push = max(0, (surface + inertial + elastic) * factor + rubbing - assist)
            peak("bend_push_n", push)
            peak("separator_n", push + backing + stack)
        else:
            # Assume the live separator keeps paying out against its own pad
            # until the tail leaves it. Also evaluate an unpowered pad.
            pull = (
                max(0, stack + elastic - assist) * factor + rubbing + surface + inertial
            )
            peak("relay_n", pull + stock.relay_n * stock.deck_mu)
            peak("pad_drive_n", backing)
            peak(
                "upstream_tail_n",
                pull + backing * factor + stock.relay_n * stock.deck_mu,
            )
    separator = stock.grip(stock.separator_n) - peaks["separator_n"]
    relay = stock.grip(stock.relay_n) - peaks["relay_n"]
    # A downstream roller cannot pull a blocked upstream pad for free.
    stall = stock.grip(stock.relay_n) - peaks["upstream_tail_n"]
    free = f.TONGUE - f.TRANSFER_Y
    deck_load = free * (drag + stock.mass_per_mm * acceleration)
    grip_load = f.TRANSFER_Y * (drag + stock.mass_per_mm * acceleration)
    columns = {
        "separator_to_guide": column(stock, f.PAD_Z - f.EXIT_Z, peaks["bend_push_n"]),
        "guide_to_relay": column(stock, free, deck_load),
        "relay_to_grit": column(stock, f.TRANSFER_Y, grip_load),
    }
    matches = {
        "pad_to_relay": handoff(
            stock, s["relay"] - s["pad"], speed, min(separator, relay), deck_load, free
        ),
        "relay_to_grit": handoff(
            stock,
            s["grit"] - s["relay"],
            speed,
            relay,
            grip_load,
            f.TRANSFER_Y,
            driven_mm=f.LENGTH - f.REGISTER_Y,
        ),
        "relay_held_down": handoff(
            stock, s["grit"] - s["relay"], speed, relay, grip_load, f.TRANSFER_Y
        ),
    }
    limits = {
        "rest_blocked": stock.rest_gap_mm - stock.thickness_mm,
        "guide_blocked": stock.channel_mm - stock.thickness_mm,
        "picker_slip": picker,
        "separator_slip": separator,
        "relay_slip": relay,
    }
    warnings = []
    if stock.rest_gap_mm >= 2 * stock.thickness_mm:
        warnings.append("two sheets fit the rest")
    if reject <= 0:
        warnings.append("pad cannot hold a second sheet")
    if stall <= 0:
        warnings.append("relay needs separator assistance")
    for name, case in columns.items():
        if case["compression_n"] >= case["free_n"]:
            warnings.append(f"{name} exceeds cantilever bound")
    for name, case in matches.items():
        if case["mode"] in ("slip", "buckling risk"):
            warnings.append(name + " " + case["mode"])
    return {
        "bend": {
            "strain": stock.thickness_mm / (2 * radius),
            "rigidity_n_mm2": rigidity,
            "energy_n_mm": bend_cost * radius * pi / 2,
            "entry_n": bend_cost,
            "moment_n_mm": rigidity / radius,
            "transition_reaction_n": reaction,
        },
        "mass_g": mass * 1000,
        "station_mm": s,
        "peaks": peaks,
        "peak_lead_mm": peak_at,
        "margins_n": {
            "picker": picker,
            "separator": separator,
            "relay": relay,
            "idle_separator": stall,
            "double_rejection": reject,
        },
        "gate_clearance_mm": limits["rest_blocked"],
        "first_limit": next((k for k, v in limits.items() if v <= 0), None),
        "double_feed_possible": stock.rest_gap_mm >= 2 * stock.thickness_mm
        and reject <= 0,
        "columns": columns,
        "handoffs": matches,
        "warnings": warnings,
    }


def guide_contact(stock, segments=32):
    """Discrete planar elastic strip with unilateral walls and an open deck."""
    import numpy as np

    if not 12 <= segments <= 128:
        raise ValueError("use 12..128 arc segments")
    r = stock.radius_mm
    h = pi * r / (2 * segments)
    upstream = f.PAD_Z - f.BEND_Z
    downstream = f.BEND_Y - f.TRANSFER_Y
    # Snap to guide lips so changing resolution cannot move the contacts.
    stations = [
        -upstream,
        f.BEND_Z - f.EXIT_Z,
        0.0,
        pi * r / 2,
        pi * r / 2 + f.BEND_Y - f.TONGUE,
        pi * r / 2 + downstream,
    ]
    s = np.concatenate(
        [
            np.linspace(a, b, max(2, round((b - a) / h)), endpoint=False)
            for a, b in itertools.pairwise(stations)
        ]
        + [np.array([stations[-1]])]
    )
    angles = np.clip(s / r, 0, pi / 2)
    normals = np.stack([np.cos(angles), -np.sin(angles)], axis=1)
    points = normals * r
    points[:, 1] -= np.minimum(0, s)
    points[:, 0] -= np.maximum(0, s - stations[3])
    span = np.diff(points, axis=0)
    length = np.linalg.norm(span, axis=1)
    # Rotation of each link to first order in normal motion of its two ends.
    perpendicular = np.stack([-span[:, 1], span[:, 0]], axis=1) / length[:, None] ** 2
    jac = np.zeros((len(span), len(s)))
    ix = np.arange(len(span))
    jac[ix, ix] = -np.sum(perpendicular * normals[:-1], axis=1)
    jac[ix, ix + 1] = np.sum(perpendicular * normals[1:], axis=1)
    turn = np.diff(np.unwrap(np.arctan2(span[:, 1], span[:, 0])))
    turn_jacobian = np.diff(jac, axis=0)
    ds = (length[:-1] + length[1:]) / 2
    weights = stock.rigidity / ds
    matrix = turn_jacobian.T @ (weights[:, None] * turn_jacobian)
    linear = turn_jacobian.T @ (weights * turn)
    linear[1:-1] += 9.81 * stock.mass_per_mm * ds * normals[1:-1, 1]
    low = np.full_like(s, -np.inf)
    high = np.full_like(s, np.inf)
    in_guide = (s >= stations[1]) & (s <= stations[4])
    deck = s > stations[4]
    high[in_guide] = f.GUIDE_OUTSET - stock.thickness_mm / 2
    low[in_guide] = f.GUIDE_OUTSET - stock.channel_mm + stock.thickness_mm / 2
    high[deck] = f.NIP - f.DECK_Z
    if np.any(low >= high) or np.any(high < 0) or np.any(low > 0):
        raise ValueError("sheet does not fit the nominal guide centreline")
    # At the pad and relay prescribe position and direction (two nodes each).
    u = np.zeros_like(s)
    u[-2:] = high[-2:]
    free = np.ones(len(s), dtype=bool)
    free[:2] = free[-2:] = False
    candidates = free.copy()
    # Active-set quadratic solve. Add the first wall hit, or release the
    # strongest unphysical reaction once the remaining nodes equilibrate.
    for _ in range(5 * len(s)):
        force = matrix @ u + linear
        p = np.zeros_like(s)
        p[free] = np.linalg.solve(matrix[np.ix_(free, free)], -force[free])
        if np.max(abs(p)) > 1e-8:
            alpha = np.ones_like(s)
            up = p > 1e-10
            down = p < -1e-10
            alpha[up] = (high[up] - u[up]) / p[up]
            alpha[down] = (low[down] - u[down]) / p[down]
            stop = alpha.argmin()
            if alpha[stop] < 1:
                free[stop] = False
            u += min(1, max(0, alpha[stop])) * p
        else:
            wrong = np.where(abs(u - high) < 1e-8, force, -force)
            wrong[free | ~candidates] = 0
            # A unilateral wall can push the sheet but cannot pull it.
            if wrong.max() <= 1e-8:
                break
            free[wrong.argmax()] = True
    else:
        raise ArithmeticError("contact solve did not converge")
    actual = turn + turn_jacobian @ u
    reaction = np.sum(np.abs(force[in_guide]))
    return {
        "segments": segments,
        "nodes": len(s),
        "peak_strain": float(np.max(abs(actual / ds)) * stock.thickness_mm / 2),
        "energy_n_mm": float(weights @ actual**2 / 2),
        "guide_reaction_n": float(reaction),
        "guide_rubbing_n": float(reaction * stock.guide_mu),
        "peak_slope_change_rad": float(np.max(abs(jac @ u))),
        "gap_violation_mm": float(max(0, np.max(low - u), np.max(u - high))),
        "force_residual_n": float(max(abs(force[free]), default=0)),
        "active_contacts": int(np.count_nonzero(in_guide & ~free)),
    }


def simulate(**kwargs):
    stock = Stock(**kwargs)
    result = analyse(stock)
    # Keep the blocked-stock diagnostic even if no feasible reference
    # centreline exists for the contact cross-check.
    if stock.thickness_mm < stock.channel_mm and stock.thickness_mm / 2 <= min(
        f.GUIDE_OUTSET, stock.channel_mm - f.GUIDE_OUTSET
    ):
        result["guide_contact"] = guide_contact(stock)
    else:
        result["guide_contact"] = None
    cases = {}
    for key, values in {
        "thickness_mm": (0.08, 0.103, 0.12, 0.16),
        "modulus_mpa": (1800, 4600),
        "radius_mm": (20, 35, 45),
        "guide_mu": (0.10, 0.35, 0.5),
        "tyre_mu": (0.65, 0.8, 1.2),
        "pad_mu": (0.20, 0.75),
        "overfeed_fraction": (0.0001, 0.001, 0.01),
        "transition_mm": (6, 18),
    }.items():
        for value in values:
            case = analyse(replace(stock, **{key: value}))
            cases[f"{key}={value}"] = {
                "strain": case["bend"]["strain"],
                "separator_n": case["margins_n"]["separator"],
                "relay_n": case["margins_n"]["relay"],
                "limit": case["first_limit"],
                "handoff": case["handoffs"]["relay_to_grit"]["mode"],
                "bow_mm": case["handoffs"]["relay_to_grit"]["bow_mm"],
                "warnings": case["warnings"],
            }
    return dict(inputs=asdict(stock), **result, sensitivity=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key, value in asdict(Stock()).items():
        parser.add_argument("--" + key.replace("_", "-"), type=float, default=value)
    try:
        print(
            json.dumps(simulate(**vars(parser.parse_args())), indent=2, allow_nan=False)
        )
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
