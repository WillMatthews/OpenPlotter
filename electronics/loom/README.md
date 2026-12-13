# Pocket wiring card

Use this with the [installed machine drawing](../installed/) and the board silkscreens. This is a checked **prototype schedule** for 19 boards. Harnesses, distribution, switch brackets and a validated seat adapter still require physical work. Keep automatic feed disabled.

![Connector reference with separate motion, transport, encoder and optical groups and a pin-by-pin comparison of easily confused plugs](loom.svg)

| Bench sheet | Contents |
|---|---|
| [Connector schedule](schedule.csv) | 47 rows cover 40 cable heads including service and trial, two direct module sockets and five open connectors. Seventeen of the cables reach another PCB. |
| [Wire labels](wires.csv) | 116 individual board-side paths. Print the bundle name at both ends and identify each conductor by source pad, e.g. EDGE-L-1. The last columns give the destination pin or function. |
| [Breakouts](breakouts.csv) | Ten ground tails at five remote splices, separate grip supply pair and two USB links. |
| [Angle branch routing](../routes/) | Plug reservations, motion allowances and signal checks for the four shaft looms. |

**Always identify pin 1 at the PCB.** Mark its mating cavity on the loose housing before crimping. Looking into a housing reverses the view from its wire side. The card shows numerical order only. Both ends of all SH leads are wired 1→1, 2→2 and so on. Read `schedule.csv` for all PCB pins including the unused ones, then populate only the cavities listed in `wires.csv`. Label both the plug and its socket. Cap unused positions, especially the wing outputs.

## Mates for one pocket machine

The [board-side parts](../assembly/) are already in the assembly BOMs. This list prices only the cable-side hardware. UK distributor observations in GBP exclude VAT, carriage, cut-strip fees, wire, crimping, solder, heat shrink, splices, switch hardware, protection, supplies, adapters, USB leads and Pico WH. Recheck pack multiples, stock and crimp tooling before ordering. The buy column allows a few housing spares and practice contacts.

| Mating part and UK listing | PCB side or use | Installed | Buy | £ each | £ buy |
|---|---|---:|---:|---:|---:|
| [XHP-2](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/XHP-2/555485) | B2B-XH-A | 10 | 12 | .043 | .516 |
| [XHP-3](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/XHP-3/1651017) | B3B-XH-A | 14 | 16 | .048 | .768 |
| [XHP-4](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/XHP-4/683353) | B4B-XH-A | 3 | 4 | .070 | .280 |
| [SXH-001T-P0.6](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/SXH-001T-P0-6/26213115) | All 27 XH plugs | 73 | 100 | .0347 | 3.470 |
| [SHR-04V-S](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/SHR-04V-S/455-1394-ND/759883) | C160404, both cable ends | 10 | 12 | .065 | .780 |
| [SHR-06V-S](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/SHR-06V-S/759885) | C160405, both ends | 2 | 3 | .100 indicative | .300 |
| [SSH-003T-P0.2-H](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/SSH-003T-P0-2-H/27687551) | All SH plugs | 52 | 100 | .0599 | 5.990 |
| [M20-1060300](https://www.digikey.co.uk/en/products/detail/harwin-inc/M20-1060300/3728192) | Servo candidate | 4 | 5 | .110 | .550 |
| [M20-1180042](https://www.digikey.co.uk/en/products/detail/harwin-inc/M20-1180042/3728124) | Three full, one two-wire | 11 | 15 | .083 | 1.245 |

**About £13.90** for that parts basket, of which XH is £5.03, SH £7.07 and servo shells and contacts £1.80. Skip the matching loose parts for prebuilt leads. Factory servo leads and made-to-order SH cables can avoid buying specialist crimp tools. The six-way housing had no indexed UK stock at this listing. The [SHR-06V-S-B](https://www.digikey.co.uk/en/products/detail/jst-sales-america-inc/SHR-06V-S-B/759870) variant was listed at £0.09. Check the extra projections against the fascia recess and release space before substituting it.

### Termination rules

- **XH** – follow the [JST drawing and wire table](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=3). Pitch 2.50 mm. The specified non-N contact takes AWG 28–22 with insulation Ø0.9–1.9 mm. The N suffix raises the minimum insulation size. The 3 A family rating assumes AWG 22. Use stranded copper, trial AWG 24 for motors and AWG 26 for data, dry contacts and optical tails. Check actual strand bundle, insulation and loaded drop. Crimp one conductor per contact with a matched die. Inspect locking tabs, conductor and insulation wings, pull-test samples and reject splayed strands.
- **SH** – [JST dimensions](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf#page=2) give 1.00 mm pitch, AWG 32–28 and Ø0.4–0.8 mm insulation. Specify flexible AWG 28 in that range. Select a cable builder willing to test continuity, retention and capacitance. No mid-run joiners. A.J7 to D.J1 is a [600 mm panel trial](../fascia/). Verify the service loop and polarity before fitting the front.
- **Servo** – existing factory socket or [Harwin three-way](https://www.harwin.com/products/M20-1060300) with [loose crimps](https://www.harwin.com/products/M20-1180042). Check the [HCTL 2.54 mm header](https://jlcpcb.com/partdetail/C2894926) against the [family dimensions](https://datasheet.lcsc.com/datasheet/pdf/f79f76e2ae8e40840ed59cb159e3eabf.pdf?productCode=C2894927), nominal 0.64 mm square posts, 6 mm exposed. This mixed-vendor fit needs a physical engagement, retention, plating and clearance trial. Unkeyed. Mark ground and check each servo's own colour code and supply range.
- **No mating shell** – [KF301-5.0-2P](https://www.lcsc.com/product-detail/Screw-terminal_Cixi-Kefa-Elec-KF301-5-0-2P_C474881.html) screw terminals take three DC pairs. Trial AWG 18 within the 14–22 range. Use the manufacturer's termination instructions and check retention and loaded resistance. Paper boards have bare J1 pads. Solder each pigtail directly to its [Ø0.70 mm holes](../paper/) on 3.7 mm pitch. Try Ø1.0 mm insulated wire lying flat towards the short edge on the component side with a preformed bare end. Check the soldered board against the 2.35 mm overall envelope, keep the adhesive face clear and strain-relieve at the carrier. The pocket sleeve has only 0.20 mm spare after film and backing. Reject raised joints or a wire crossing a beam.
- **Module** – [Pico WH](https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf#page=10) with factory pins directly into B.J1 and J2 (PM254-1-20-Z-8.5). J1.1 is Pico pin 1 and J2.1 is pin 21. Check both rows against the physical board, including pin 40 at J2.20, NC. Feed from a USB data cable to Micro-B. Leave B.J4 open. Trial the left-facing elbow in the [USB envelope](../transport/fit.md). USB-A and USB-B in the breakout list are machine labels for the two host cables, independent of the host connector type.

## Length and signal checks

| Lead | Nominal path between reserved plugs, mm | Trial cable, mm | Sourcing note |
|---|---:|---:|---|
| BUS | See [transport fit](../transport/fit.md) | 150 | Custom. [Adafruit 4397](https://www.adafruit.com/product/4397) has loose sockets at one end. |
| ENC-0 | 411.6 | 450 | Custom |
| ENC-1 | 348.6 | 400 | [Pi Hut 105643](https://thepihut.com/collections/adafruit-cables/products/stemma-qt-qwiic-jst-sh-4-pin-cable-400mm-long), £1.50 inc VAT trial only |
| ENC-2 | 222.5 | 250 | Custom |
| ENC-3 | 480.5 | 550 | Custom. [SparkFun PRT-17257](https://thepihut.com/collections/all/products/qwiic-cable-500mm) at £2.70 inc VAT is 500 mm. Only 19.5 mm remains for both plug conventions, motion and slack. |

These dimensions are for fit trials. Confirm whether each supplier measures body tips, wire exits or cut conductors. Neither stock listing publishes capacitance. Define the electrical acceptance before buying a set. At [the mux](../mux/), use a single selected channel, 2.2 kΩ on each side, no additional pull-ups. With 150 + 550 mm and the [route assumptions](../routes/), specify a **55 pF/m trial target**. That adds 38.5 pF per line. At 100 pF/m the same run adds 70 pF. Measure each disconnected SDA and SCL to all other conductors tied together after nulling the fixture, then scope both ends in place. Require the project's 120 ns rise screen, acceptable low level and correct timing under concurrent motor noise. Check the expander at 0x20, switch at 0x70 and one 0x36 encoder at a time. Verify each wheel moves only its assigned channel.

The other lengths marked `measure` require a mock loom. Route cord from the actual terminal seats through the intended clips. Include a controlled removable loop and check every extreme of pen, grips, cams, rollers, apron, pocket and tray. Keep moving flex off solder joints, reserve removal space and keep motor pairs apart from ADC and bus wiring. Record the longest required laid length and connector insertion depth separately before cutting. For material planning, sum one length per populated entry in the wire and breakout lists, excluding prebuilt cables. The five four-wire SH trials plus one six-wire panel consume 10.8 conductor-metres before cuts or scrap.

## Assembly traps and acceptance

1. **Disconnect all supplies, including USB.** Ring out every loose assembly end-to-end and against adjacent pins first. Confirm unmated cavities B.J7.4 and B.J34.2. Keep A.J6, B.J4, B.J11, B.J32 and B.J33 empty. SH and XH names describe pitch families only. XH2 can carry a motor bridge, a dry contact or a 3.3 V source. A.J9 UART and A.J6 paper share a shell. A.J3 and J4 can damage a seat adapter.
2. **Steppers and DC motors.** The [17HS15-1504S-X1 drawing](https://omc-stepperonline.com/download/17HS15-1504S-X1.pdf#page=1) shows 1 m AWG 24 leads with M20-1060400. Check the delivered variant. That 2.54 mm housing needs retermination to XHP-4. Identify both isolated winding pairs with a meter and polarity from the supplied motor drawing. The schedule calls OUT1 positive for labelling. Confirm X and Y direction unloaded. Each gearmotor takes two leads directly to its tabs, with OUT1/OUT2 denoting a trial forward sense. Verify direction individually and mark both ends. Disconnect power before any repinning.
3. **Dry contacts.** B.J8, J9, J10, J12 and J13 each have one ground wire to an insulated three-way splice, then two separate tails to the two switch commons. Close each asserted contact to ground. J10 uses legacy LEFT_OP for pocket fitted and LEFT_CL for stack clear. J14 needs an isolated auxiliary dry contact closed when the stop chain is healthy. It reports state only. Open each wire in turn and check the controller inhibits the relevant operation.
4. **Optics and seat.** Seven receiver outputs pull low on assertion. B.J6 is the separate analogue 7R path through 1 kΩ and 10 nF, with no connector pull-up. B.J7.3 reaches GP10 through R4 1 kΩ with R42 10 kΩ to ground. Require a qualified **active-high 3.3 V pulse**, about 3.0 V at the pin for a strong 3.3 V source. Pin 4 through R5 to GP11 has R43 to ground and stays vacant here. A raw scale interface requires a different harness and firmware. GP10/11 are shared with wing outputs. See the [transport circuit](../transport/design.py) and [seating proof](../../docs/pocket-sensors.md). A dropped sheet alone cannot establish seating. The pulse adapter and stack-clear mechanism remain open build items.
5. **Logic-only trial.** Follow the [transport diagnostic](../../firmware/diagnostic/) with B.J3 and all actuators disconnected. Keep the Pico external 3.3 V load below the manufacturer's recommended 300 mA. Eight optical emitters at about 14 mA plus four encoders at 6.5 mA would already use 138 mA. Measure the full load including comparators, pull-ups and seat electronics. For [motion service](../../firmware/motion.md), use 3.3 V logic UART, adapter RX to A.J9.2, TX to A.J9.3 and GND to pin 1. Isolate adapter power and avoid driving unpowered logic.
6. **External DC only.** Provide separately protected branches, an independent hardware cutoff for every motion source, and a defined return plan. A.J1 takes 12 V, A.J2 feeds logic and pen from 5.1 V, B.J3 feeds transport actuators at 5.1 V. The grip servo takes its own rated supply and return. Terminate B.J34.1 as a signal reference at the grip return junction and B.J34.3 as PWM. Omit pin 2 and prevent the high-current return using the signal lead. Check for parallel paths via shared supplies and host USB. Verify the actual grip input tolerates the buffered signal even during power sequencing. With dummy loads, check both servo rails at the far ends. The [transport transient screen](../transport/) leaves only about 20 mV above 4.8 V even at 50 mΩ total path resistance. Check connectors, protection and PCB losses as well as wire. Revise distribution if the measured margin is inadequate.

## Recheck after PCB edits

From this directory run `/usr/bin/python3 schedule.py` with KiCad 9's pcbnew installed. The checker reads each native PCB and its fabrication BOM, expands repeated boards, checks plug families, ordered pad nets and straight-through mappings and rejects missing or duplicate connectors and stale CSVs. Change the explicit design intent in [schedule.py](schedule.py) first and use `--write` only to refresh the three CSVs. The drawing, supplier fits, prices, off-board wiring, electrical margins and physical routes need separate review.
