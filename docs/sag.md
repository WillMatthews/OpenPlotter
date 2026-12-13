# Can a page touch the finished drawings?

![Catch tray with wings horizontal for plotting and vertical for release](hardware/wings.jpg)

**Use flat, long-grain A4 for the first tray trial.** The stiffer direction should run across the 297 mm width. The model predicts that changing grain alone can make the difference between a page hanging on both supports and a page folding through them. Mark the two orientations, compare actual droop and record the ream and humidity.

| Stock scenario | Clear span | During plotting, mm down | After release, mm down | Maximum free strip span |
|---|---:|---:|---:|---:|
| Long grain, earlier tray | 244 | 60.1 | No equilibrium | 210.6 |
| Long grain, revised tray | 192 | 28.7 | 40.4 | 210.6 |
| Short grain, revised tray | 192 | 42.5 | No equilibrium | 154.3 |
| Thin and soft, revised tray | 192 | 71.7 | No equilibrium | 134.9 |

These are screening calculations. The old supports stood 54.9 mm above a flat 1 mm stack. Wider leaves and a lower floor now give **70.9 mm**. The free strip retains about 42 mm on each side for the long-grain case. A missing equilibrium means the ideal strip cannot span the gap with the assumed freedom to slide. A real sheet could remain suspended by friction or fold and land early. In particular, a tail sliding off while the exit tyres are engaged needs testing.

## Reproduce

In the CAD environment, install the additional dependencies with `.cad-env/bin/python -m pip install -r sim/requirements.txt`. From the repository root run

```sh
.cad-env/bin/python -m sim.sag
.cad-env/bin/python -m unittest sim.test_sag
```

[Source](../sim/sag.py) · [Analytic and convergence checks](../sim/test_sag.py) · [Catcher](tray.md)

- The nominal 80 g/m², 103 μm and 4.6 / 1.8 GPa are sample values from Table 1 in [Holmberg, 2008](https://www.diva-portal.org/smash/get/diva2%3A18192/FULLTEXT01.pdf). The soft case assumes 90 μm and 1.8 GPa both ways. Poisson ratio 0.25 in the stiff direction and shear modulus 1 GPa are assumptions. Replace all with measurements for the actual ream. Tensile stiffness is only a proxy for bending stiffness.
- In motion, approximate a 167 mm projection from the cabinet by an orthotropic plate with one clamped end, supported sides and a free tip. Minimise discrete bending and twisting energy minus gravity work on a 48 × 32 grid. The side supports start immediately in this idealisation, so check the real 13 mm transition and entry catch separately. The linear result loses accuracy at large slopes. Even the revised nominal slope reaches 0.48. Doubling the grid changes its predicted tip sag by less than 0.6 mm.
- At release, solve a large-rotation, inextensible transverse strip. With arc length s from midspan and angle θ above horizontal, EI θ″ = −q s cos θ per unit width. Set θ(0) = 0 and zero bending moment at the support. Vary the half arc length up to 148.5 mm, find the maximum horizontal reach and take the first solution at the requested span. Ignore the outer overhang moment, drag, twist and membrane tension. Both solvers approach 5qL⁴/(384EI) on the small-slope beam check. The two columns represent different boundary conditions.
- This model excludes ink moisture, impacts, curl, static, wing deflection, air trapped under the falling sheet and paper contact after collapse. The CAD motion checks use flat stock. Neither calculation qualifies stacking.

## A cheap trial before printing

Set two smooth straightedges 192 mm apart at equal height, with a card 71 mm below. Support the rear of a landscape sheet on a flat board and slowly extend it to 167 mm. Measure the lowest point against a vertical ruler with a side photo. Release the rear, measure again and mark any edge migration. Repeat flipped over and with ten samples from the ream. Check the inked version at the shortest planned dry time.

For the first build reserve 10 mm for curl and measurement error. Stop if any sample touches the card, sags more than 61 mm, folds through, leaves less than 10 mm on a wing or rubs on reversal. Try the other grain or stiffer paper before raising motor current. Also repeat through the curved feeder before adopting heavier stock.
