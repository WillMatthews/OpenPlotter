"""Small reproducible checks including wrong-cut and snag examples."""

import unittest

import wire as w
from glazing import model as glazing


class Fit(unittest.TestCase):
    def test_bore_required(self):
        lip = glazing.parts()["lipL"][0].val()
        tail = w.lower()["tail"].val()
        self.assertGreater(lip.intersect(tail).Volume(), 35)
        opened = w.bored(glazing.parts()["lipL"][0]).val()
        self.assertGreater(tail.distance(opened), 1.9)
        # A straight sleeve allowance between the upper turn and the exit.
        sleeve = w.post(*w.BORE, 90, 95.9, 3.4).cut(w.post(*w.BORE, 89, 97, 2.1)).val()
        self.assertGreater(sleeve.distance(opened), 0.5)
        self.assertGreater(sleeve.distance(tail), 0.19)

    def test_low_turn_hits_mount(self):
        # An earlier prototype cleared the plinth at X zero but hit it in transit.
        at_crossing = (-27.5, 0, 0)
        low = w.wire(
            [(x, y, z - 7 if z in (111, 120) else z) for x, y, z in w.PIG], 7, 3.8
        ).val()
        cap = w.clamp(False)["cap"].val()
        self.assertGreater(low.distance(cap), 2)
        self.assertGreater(low.translate(at_crossing).intersect(cap).Volume(), 1)
        self.assertGreater(
            w.wire(w.PIG, 7, 3.8).val().translate(at_crossing).distance(cap), 3
        )

    def test_tab_passage(self):
        slot = w.outrigger().val()
        leader = w.wire(
            [(40.5, -19.5, 106.5), (40.5, -9.25, 106.5), (40.5, -9.25, 112)], 1.2, 1
        ).val()
        self.assertGreater(slot.distance(leader), 0.3)

    def test_length_and_conductor(self):
        cuts, total, old = w.report()
        self.assertLess(total, 1.13)
        self.assertAlmostEqual(cuts["flex"], 233.69, places=2)
        self.assertAlmostEqual(sum(cuts.values()) - cuts["stock"], 939.92, places=2)
        self.assertAlmostEqual(w.report(173)[0]["stock"], 199.93, places=2)
        self.assertLess(old, 4.8)
        self.assertAlmostEqual(w.supply(), 4.836)
        self.assertLess(w.supply(source=5), 4.8)
        self.assertLess(w.supply(current=1), 4.8)

    def test_fillet_refusal(self):
        with self.assertRaisesRegex(ValueError, "Bend won't fit"):
            w.spine([(0, 0, 0), (3, 0, 0), (3, 10, 0)], 7)


if __name__ == "__main__":
    unittest.main()
