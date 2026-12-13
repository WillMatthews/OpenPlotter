# Small feeder drives and replaceable rubber treads

![Five rings on the indexed flat pickup and five on the round transport hub](hardware/treads.jpg)

**Try one pickup on a scrap of tube before ordering four motors.** A drive shaft nested inside an Ø8 aluminium tube fits the existing width. A slotted cradle leaves the transfer shaft free to move. Ten small O-rings replace the D-shaped donor rollers in this trial. The contact and loaded feed tests are still outstanding.

[Motorised magazine STEP](../cad/out/auxiliary/magazine.step) · [Drive parts](../cad/out/auxiliary/) · [Tread STEP](../cad/out/treads/tyres.step) · [Printable cores](../cad/out/treads/) · [Feeder path](feeder.md)

## Cut and fit the three shafts

![Tube end, D insert, cradle and motor, exploded and assembled](hardware/motor.jpg)

1. Measure the actual tube first. The [B&Q 8 × 1 mm aluminium tube](https://www.diy.com/departments/aluminium-round-tube-l-1m-dia-8mm-t-1mm/254238_BQ.prd) was listed at £7.70 per metre. Cut 316, 316 and 334, leaving 34 for saw loss and an insert trial. Deburr the ends and check straightness on glass. **Keep solid steel for the precision grit drive.**
2. Print the alternative right magazine cheek and transfer tower in [the drive folder](../cad/out/auxiliary/). Keep the left parts. Tap two M3 pilots for each motor, spaced 18.5 along Y and symmetric about the shaft centre. Leave the axle bores smooth. Fit a fixed cradle at each of the two magazine stations. Use the slotted one at Y145. The inner faces seat at X155.5 and X164.5. Check printed head clearance with actual screws.
3. Print three identical D inserts flange down. The nominal bonded spigot is Ø5.85 × 11. Check a tight, concentric, supported fit in the Ø6 tube ID. Test the actual shaft flat before bonding. The 0.8 flange seats against the tube end. Support on a straight mandrel during cure. Bond choice, tube tolerances, wear and runout need a coupon test. Keep adhesive out of the D socket.
4. Try a single [298:1 gearmotor](https://thepihut.com/products/micro-metal-gearmotor?variant=35654648273). The 26 × 12 × 10 case, Ø3 D shaft with 10 projection and the pins are **trial envelopes** informed by the [Pololu drawing, page 8](https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors.pdf#page=8). These are different suppliers. Confirm flat depth, projection, polarity, output offset and terminal bend before printing several mounts. Route leads sideways. Set the case face 3.8 beyond the tube end. Shim the seat for concentricity before installing two narrow ties through the channels. The motor needs axial restraint independent of the D socket. Mark both drive interfaces to detect slip.
5. Fit two M3 × 8 screws per fixed cradle, checking thread engagement in the 5 mm wall. Use smooth shoulder guides and end stops for the 3.2 sliding stroke at the relay. The model represents the pilot diameters, heads and nominal 0.2 under-head gaps. The loose slots alone cannot lift or preload the shaft. Add axial retention on the opposite end and test that no force passes through the motor bearings while lifting.

The direct assembly passed the [three CAD states](../cad/out/auxiliary/checks.json) including the case, tray, glazing and fixed magazine. A 4.2 mm side clearance remains to the limiting case wall in the sampled poses, before cable bends. The two fixed shafts share the same length and cradle. At a provisional 25 N mm total torque and 11 mm bonded engagement, the average insert bond shear is about 0.043 MPa. Start/stop peaks, D-flat stress, wear and peeling require a physical slip test. At 20 mm/s the input tyres require 19.1 rpm. The vendor's 75 rpm no-load and 3.3 kg cm stall figures at 6 V do not establish controlled speed under load at 5 V. Verify feedback and handoff synchronisation.

| Station | Paired load | Tube deflection at tyre | Solid Ø8 steel comparison |
|---|---:|---:|---:|
| Pickup | 0.45 N | 0.013 mm | 0.003 mm |
| Separator | 2 N | 0.059 mm | 0.014 mm |
| Transfer | 2 N | 0.069 mm | 0.016 mm |

The calculation uses a simply supported beam with equal point loads at ±80. Assume E 69 and 200 GPa respectively. It omits runout, weight, bush compliance and motor loads. Measure under actual pressure. With a 0.10 mm sheet the difference is significant. Adjustable backing pads or matched springs must take up that movement.

## Print and tread one pair

The [D hub](../cad/out/treads/picker.stl) accepts five [15 × 2 NBR rings](https://www.airebearings.co.uk/product/15-x-2-nitrile-nbr-o-ring-15mm-id-x-2mm-c-s/) per side, listed at £0.29 each including VAT. They loop over the flat and around both corners. No splice crosses the printing face. Fit the rings without twist and check that each stays seated after a hundred loaded turns. The two faces must start and stop in phase. Set both flats towards the stack when parked.

Use four [round hubs](../cad/out/treads/round.stl) with five 16 × 2 rings each at the separator and relay. The [exit hub](../cad/out/treads/exit.stl) takes three 12 × 2 rings per side. Those sizes match the [original worksheet](batch-bom.csv). All hubs use a nominal 8.15 bore for bonding after alignment. Fit the two input tracks at X ±80 and exit tyres at X ±140. Round groove roots have nominal zero ring stretch. Check for rubber rolling or circumferential slip before relying on them. The exported drive assembly retains smooth tyre envelopes. The [separate tread study](../cad/out/treads/tyres.step) shows each core with its actual ring sections.

**Revision after assembly check.** The earlier 5 mm flat put the inside of the ring through the Ø8 tube. Discard that core and its 14 × 2 ring spec. The revised groove leaves about 1.56 mm of material over the Ø8.15 bore and 2.4 mm of clearance to the stack at rest. The export now checks all three tread designs on a real-size tube.

The D profile uses a 2 mm corner radius. Solving for constant rubber volume around the offset groove gives 3.22% mean stretch and a 1.969 mm section. The CAD rolling envelope reaches a 10 mm radius and a flat 7.6 mm from centre. The full-radius arc advances **44.34 mm**, compared with 41.89 on the original sharp D. The first 14 mm must reach the pad, so about 68% slip would exhaust the theoretical pickup margin. Do not operate near this limit. Corner strain, rubber relaxation, contact pressure and compression change these numbers. Reject a ring that rounds off the flat, twists or polishes the paper. Record measured advance and the index stop under pressure.

## What this might save

The original two donor kits and steel bar allowance was £33.30. Ten rings plus tube cost £10.60 at those listings. Allow **another £6 for two separating pads** as a placeholder. That gives a possible **£16.70 reduction** before extra hardware, bonding, shipping and spoilage. Keep the original budget until separation and friction have been measured. The support bracket, shaft feedback, grip release and bearings have their own costs.

```sh
.cad-env/bin/python cad/auxiliary.py
.cad-env/bin/python cad/treads.py
.cad-env/bin/python cad/transport.py --ring-picker --sheets 10
PYTHONPATH=cad .cad-env/bin/python -m unittest cad.test_auxiliary
```

The extra switch on the transport simulator uses the calculated full-radius arc, with equal inactive angles either side. It still assumes near-constant paper speed once the separator grips. A successful run establishes timing under the assumptions. It cannot prove double-sheet separation.
