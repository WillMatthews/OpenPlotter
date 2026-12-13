"""Run with python3 -m unittest electronics.angle.test_sampling."""

import unittest

if __package__:
    from . import sampling as s
else:
    import sampling as s
from firmware.transport_control import COUNTERS
from firmware.transport_io import POCKET_EXPANDER, POCKET_GPIO


def scan(start=0, angles=(0, 0, 0, 0), word=0xFF7F):
    trace = []
    done = start
    for tr in s.plan():
        if tr.write and tr.address == s.MUX:
            mask = tr.write
            data = b""
        elif tr.address == s.MUX:
            data = mask
        elif tr.address == s.EXPANDER:
            data = word.to_bytes(2, "little")
        else:
            angle = angles[s.CHANNELS.index(tr.name)]
            data = bytes([0x20, angle >> 8, angle & 0xFF])
        # Include nine periods per addressed byte, one call per phase,
        # and round the separate START/STOP allowance upwards.
        done += round(tr.clocks * 2.5 + 15 * tr.phases + 4)
        trace.append((tr, data, done))
    return trace


class Budget(unittest.TestCase):
    def test_pico(self):
        self.assertEqual(set(s.GPIO), set(POCKET_GPIO) - {1, 3, 5, 7} | {11})
        for pin, name in s.GPIO.items():
            if pin not in (10, 11):
                self.assertEqual(name, POCKET_GPIO[pin])
        self.assertEqual((s.GPIO[20], s.GPIO[21]), ("sda", "scl"))
        self.assertEqual((s.GPIO[10], s.GPIO[11]), ("seat_dt", "seat_clk"))
        self.assertEqual(POCKET_EXPANDER[7], "stop_ok")

    def test_stop_after_selection(self):
        tx = list(s.plan())
        selects = [t for t in tx if t.address == 0x70 and t.write]
        self.assertEqual([tr.write[0] for tr in selects], [1, 2, 4, 8, 0])
        self.assertTrue(all(not t.read and t.clocks == 18 for t in selects))
        self.assertEqual([t.name for t in tx if t.address == 0x36], list(s.CHANNELS))
        self.assertTrue(
            all(
                (t.write, t.read, t.clocks) == (b"\x0b", 3, 54)
                for t in tx
                if t.address == 0x36
            )
        )
        self.assertEqual(tx[-1], s.Transfer("contacts", 0x20, b"\0", 2))
        self.assertEqual(tx[-1].clocks, 45)

    def test_software_cost(self):
        nominal = s.timing()
        self.assertEqual(nominal["calls"], 20)
        self.assertEqual(nominal["clocks"], 441)
        self.assertAlmostEqual(nominal["scan_us"], 1646)
        self.assertTrue(nominal["meets_period"])
        self.assertAlmostEqual(nominal["spare_us"], 154)
        self.assertFalse(s.timing(delay_us=155)["meets_period"])
        self.assertFalse(s.timing(call_us=40)["fits_controller_ceiling"])
        self.assertEqual(s.timing(verify=False)["clocks"], 351)
        slow = s.timing(100000)
        self.assertAlmostEqual(slow["scan_us"], 5144)
        self.assertFalse(slow["fits_controller_ceiling"])
        self.assertGreater(slow["exit_counts_per_scan"], 8)
        with self.assertRaises(ValueError):
            s.timing(1000000)

    def test_wires(self):
        normal = s.wiring()
        self.assertTrue(normal["mode_rise_cap_sink_ok"])
        self.assertAlmostEqual(normal["selected_rise_ns"], 114.89, places=2)
        self.assertLess(normal["selected_high_1pct_ns"], 120)
        self.assertLess(normal["sink_3v6_low_1pct_ma"], 3)
        self.assertLess(normal["selected_room_high_1pct_pf"], 5)
        self.assertTrue(normal["selected_as5600_120ns_ok"])
        old = s.wiring(downstream=4700)
        self.assertTrue(old["mode_rise_cap_sink_ok"])
        self.assertFalse(old["selected_as5600_120ns_ok"])
        self.assertIsNone(old["max_branch_m_selected_120ns"])
        self.assertFalse(s.wiring(pf_m=120)["selected_as5600_120ns_ok"])
        self.assertFalse(s.wiring(branch_m=1.8)["mode_rise_cap_sink_ok"])
        self.assertTrue(s.wiring(branch_m=1.8, hz=100000)["mode_rise_cap_sink_ok"])
        self.assertFalse(s.wiring(downstream=1000)["mode_rise_cap_sink_ok"])
        with self.assertRaises(ValueError):
            s.wiring(branch_m=-1)


class Acquisition(unittest.TestCase):
    def setUp(self):
        self.signs = (1, -1, 1, -1)
        self.reader = s.Replay(self.signs)

    def test_mapping_rollover(self):
        initial = self.reader.frame(0, scan(angles=(4095, 1, 1000, 1500)))
        self.assertEqual(set(initial), set(COUNTERS) | set(POCKET_EXPANDER) - {None})
        for k in range(1, 201):
            angles = tuple(
                (base + delta * k) % 4096
                for base, delta in zip((4095, 1, 1000, 1500), (3, -3, 2, -4))
            )
            frame = self.reader.frame(k * 1800, scan(k * 1800, angles, word=0xEF1E))
            self.assertEqual(
                [frame[key] for key in COUNTERS], [3 * k, 3 * k, 2 * k, 4 * k]
            )
        self.assertTrue(frame["stop_ok"] and frame["grit_right_up"] and frame["stock"])
        self.assertFalse(frame["grit_right_down"])

    def test_latched_faults(self):
        for index, data in [
            (1, b"\x03"),
            (2, b"\x20\x00"),
            (5, b"\x30\x00\x00"),
            (8, b"\x20\x10\x00"),
            (13, b"\x08"),
            (14, b"\xff\xff"),
        ]:
            with self.subTest(index=index):
                reader = s.Replay(self.signs)
                trace = scan()
                tr, _, stamp = trace[index]
                trace[index] = (tr, data, stamp)
                with self.assertRaises(ValueError):
                    reader.frame(0, trace)
                with self.assertRaisesRegex(ValueError, "latched"):
                    reader.frame(1800, scan(1800))

    def test_stale_or_timeout(self):
        self.reader.frame(0, scan())
        with self.assertRaisesRegex(ValueError, "stale"):
            self.reader.frame(2001, scan(2001))
        with self.assertRaisesRegex(ValueError, "timeout"):
            s.Replay(self.signs).frame(0, scan(600))
        with self.assertRaises(ValueError):
            s.Replay(self.signs).frame(0, scan()[:-1])
        with self.assertRaises(ValueError):
            s.Replay(self.signs).frame(0, scan()[1:])

    def test_bad_delta(self):
        self.reader.frame(0, scan())
        with self.assertRaisesRegex(ValueError, "implausible"):
            self.reader.frame(1800, scan(1800, (0, 0, 9, 0)))


if __name__ == "__main__":
    unittest.main()
