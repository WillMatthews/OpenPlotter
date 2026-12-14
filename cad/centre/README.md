# Centre the sheet as it enters Rail 350

![Front cutaway showing both gold guides, the green loading fork and the seated sheet](entry.png)

Two removable guides hang on the lower edge of the front slot. Their flared ends help start a landscape sheet straight. Once the paper reaches the slot the [fork](../hand_lever/) can pass between them. The [two rear keys](../square/) still set the final angle. The guides use the existing 312 × 7 mm opening and need no holes, adhesive or bought hardware.

**[All sizes and two fit samples](sizes.zip)** · [Nominal left](left.stl) · [Nominal right](right.stl) · [Installed detail STEP](entry.step)

For the [hand-fed machine](../hand/) with the [lever](../hand_lever/), [screen](../visor/) and either the printed front or the [cut front](../panels/rail350/). This is a bench prototype. The hanging parts can be knocked off and the left heel partly covers a vent. Remove them before power, motion, service or storage above a desk.

## Choose one pair

[Check your stock in the offline calculator](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/sim/sheet_fit/fit.html) before printing. **Check the narrowest sheet too.** A 296 mm sheet in the 297 guides can expose one grit edge in the [full-travel simulation](../../sim/sheet_fit/). Sort widths into separate groups and check actual centring after releasing the guides. A sheet fitting through the slot can still sit too far to one side.

1. **Measure the slot and the sheet.** Check the front is flat, 4 mm thick at both ends and centred on the shaft. Remove burrs from the prints. The ends must have square lower corners where the tongues sit. Measure the long dimension of a few sheets at both ends and through the middle. Sort unusually different widths.
2. **Choose a jaw.** Unzip the archive. Each of the `jaw-4.1` and `jaw-4.3` folders has a small `fit.stl`. Print the 4.1 first. Hold the sample throughout the trial, with the small hook pointing down at the right end of the slot. Use the smallest jaw that slides on and off freely without scraping or bending the face. Try 4.3 if 4.1 binds. If neither works, measure the actual gap and regenerate. Keep the sample out of the paper path.
3. **Choose a width inside that folder.** Round the widest sheet up to the next 0.5 mm, including measurement uncertainty. For instance a maximum of 297.2 uses `297.5`. Print only that folder's left and right files. Each pair adds 0.8 mm to the indicated width. The individual links above are the 297.0 pair with a 4.3 jaw.
4. Print flat as supplied. The broad top face goes on the bed, so check first-layer spread along the straight inner edges. For the nominal pair, PrusaSlicer 2.9.4 using [the comparison settings](../printset/trial.ini) estimated **22.01 g and 1 h 58 min** summed over two separate slices, no support paths. About **44p** at £20/kg before trials and electricity. Each fits a 129 × 39 mm footprint. Check the slender heel and 1.6 mm hook for sound layers.

A4 is nominally 210 × 297 mm. [ISO 216:2007](https://www.iso.org/standard/36631.html) permits ±2 mm on both dimensions unless closer tolerances are specified. See [the dimension ranges and A4 table from Cambridge](https://www.cl.cam.ac.uk/~mgk25/iso-paper.html). That gives **295–299 mm across** and **208–212 mm along the feed**. A fixed 297.8 mm guide could pinch wide stock, while a 299.8 mm guide would allow a narrow sheet 4.8 mm of play. These limits describe the size designation. They do not predict variation within a ream.

## Hang, load, remove

![Plan of the two entry guides and section through the hook](guide.svg)

1. On a low bench, park the raised pen centrally, isolate power including USB, place both rear keys and lift the release lever to its stop. Verify both cams have crossed their peaks and both wheels stay up. Leave space for the 123 mm projections, the full sheet and access to the lever from the left.
2. With the triangular braces **outwards**, hold each guide by the thick foot, heel down. Start the tongue just inboard of its slot end, above the sill. Insert the hook about 5.7 mm until the flat flange touches the front. Lower about 1.9 mm to seat the hook. Slide gently outwards to the end stop. The heel rests against the front and the flare faces you. If a guide tilts, hangs loose or can pull straight out without lifting, remove it.
3. Check the gap at the slot and just before the flares. Aim for 0.8 mm total extra width. As an initial bench screen use 0.5–1.3 mm beyond the measured page at both stations, with no more than 0.5 mm difference between stations. Check the middle against the shaft centre and both guide tops above the intended paper plane. Reseat, select a closer jaw or reprint if needed. A guide that can move sideways under its own weight fails. Push gently on the guides during this check to expose play. These are trial acceptance limits.
4. Support a single page level by hand. Feed through the flares and into the open slot. Watch both sides as it approaches the grit. Stop if the edges climb, an end moves off its seat, the page bows or the leading edge stalls. The rails have no floor. Avoid using the page to force them apart.
5. Hand over to the fork with the trailing edge at the front. Use the centre seam or the measured midpoint of the cut front. Seat lightly against both rear keys. The last **26–30 mm** are beyond the guides, depending on page length. The fork grooves mark 28 mm. Do not push to its guard ribs.
6. Lower the lever gently and pull out the fork. Lift each guide about 1.9 mm and pull towards you. Lift both rear keys straight up. **Count five loose tools** before powering up. Check the sheet position at both sides and [measure skew after removing the keys](../square/#check-both-edges). The guide cannot correct a slanted cut, later slip or uneven wheel pressure.

## What can move

For a rigid sheet spanning the whole parallel length, both long edges must fit at both ends. For width W, opening G and yaw θ, the condition is

```text
W / cos(θ) + 105 × |tan(θ)| ≤ G
```

With 297 mm paper in an ideal 297.8 mm opening the limit is 0.432°. Even this allows about 2.24 mm difference between the leading corners. The bound only applies while the full 105 mm is engaged with straight, stationary, parallel walls. It weakens immediately as the sheet leaves them. Use the keys for registration.

A long handle can amplify small fit errors. [The contact model](slack.py) rocks the guide on its heel until the hook touches the rear of the sill. Separately it rotates outwards against the wide flange until the inboard edge of the lip touches. Numbers below use a straight 4 mm face, a flat 0.10 mm page at Z54.3 and nominal rails. They describe separate geometric limits, without friction, print warp or paper loads.

| Jaw | Pitch | Guide height above page at mouth | Outward movement per side at flare start |
|---|---:|---:|---:|
| 4.1 mm | 0.13° | 1.91 mm | 0.30 mm |
| 4.3 mm | 0.40° | 1.34 mm | 0.90 mm |
| 4.5 mm, excess play example | 0.67° | 0.76 mm | 1.49 mm |

A loose pair can exceed the bench screen. Neither hook resists inward sliding along the slot. Stop using the guides if the gaps change in service. For qualification, compare at least ten loads of the same stock with and without the guides, alternating the order. Record both lateral offsets at entry, the rear readings after removing all tools, catches and re-seats. Check the narrowest sheet still grips both wheels. A smaller entry angle alone does not establish better registration through a plot.

## Reproduce

With the CAD environment active at the repository root run

```sh
python -m unittest cad.centre.test_centre
PYTHONPATH=cad:. python -m centre.slack
PYTHONPATH=cad:. python -m centre.export
PYTHONPATH=cad:. python -m centre.audit
PYTHONPATH=cad:. python -m centre.view  # optional, requires Pillow
```

[The audit](audit.py) checks both 214-part hosts with the centred FS90, screen and fork. It bounds the insertion and removal paths in the raised and lowered lever poses, checks the separate contact extremes and sends the 299 mm page envelope through the open nip. The STEP shows the cut face, deck, sheet, fork, guides and two keys at registration. Rigid intersections allow touching faces. The deck leaves 0.8 mm beside the tongues. The rear tips end at Y−34.3, only 0.3 mm ahead of the resting arm envelope in Y. [The sweep test](test_centre.py) checks the rounded arm over 0–5° and a lower bound of 0.22 mm in Y. The height difference gives over 0.65 mm actual separation at rest. Check this on both real arms before relying on the lever. The hook fits through the 7 mm opening with nominal 0.3 mm below and 0.5 mm above when raised. Cut radii, bowed panels and elephant foot can consume these allowances.

For measured stock, the example below generates just a custom pair. The slot parameter assumes symmetric end stops. The jaw is the actual opening of the hook before printing errors. Custom dimensions need fresh checks.

```sh
PYTHONPATH=cad:. python -m centre.export --width 297.2 --slot 312 --jaw 4.2 --out /tmp/entry-pair
```
