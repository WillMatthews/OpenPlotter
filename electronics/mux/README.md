# Four encoder channels · A1

[![Four branch sockets on the left, upstream input on the right](preview.png)](drawing.pdf)

[3D STEP](mux.step) · [KiCad project](mux.kicad_pro) · [Assembly and mounting drawing](drawing.pdf) · [Schematic](schematic.pdf) · [Vector layers](layers/) · [Gerber and drills](fab/gerbers.zip) · [Parts](fab/bom.csv) · [Placements](fab/placements.csv)

The [TI TCA9548APWR](https://jlcpcb.com/partdetail/TCA9548APWR/C130026) lets four identical [AS5600 heads](../angle/) share one address. Only channels 0–3 have sockets. This preserves the low four bits of the [bought four-way switch](../../docs/feedback.md). Leave bits 4–7 clear. The switch powers up disconnected.

![Front and back with copper plots](layers.png)

## Plug order

Connect the [transport board](../transport/) J5 to this board J1. Every socket uses 1 ground, 2 supply at 3.3 V, 3 SDA and 4 SCL. Check end-to-end continuity before applying power. The input opens to the right and the outputs to the left. Verify U1 pin 1 at upper left in the assembly preview.

| Socket | Roller | Mask written to 0x70 |
|---|---|---|
| J2 | Pickup | 0x01 |
| J3 | Separator | 0x02 |
| J4 | Transfer | 0x04 |
| J5 | Exit | 0x08 |

Select one channel and issue STOP as specified by [TI](https://www.ti.com/lit/ds/symlink/tca9548a.pdf). Read back the mask before reading magnet status and raw angle at 0x36. Verify zero after deselection. The upstream contact expander is 0x20. Discard the entire scan on an error. R9 holds RESET high. A stuck branch can block access to all contacts and prevent software deselection. Keep the independent actuator cut-off accessible and switch off motion before diagnosing or cycling logic power.

## Speed and cable length

The [offline timing model](../angle/sampling.py) checks a 441-clock scan with readback, four angle reads and one contact poll. Start at 100 kHz for static diagnostics only. At 400 kHz the assumed 15 µs per call plus 200 µs other work gives **1.646 ms** per scan with 0.154 ms spare at a 1.8 ms period. At 100 kHz it takes about 5.14 ms. These estimates exclude unpredictable firmware stalls. Measure worst-case timing during motor operation. The four samples have different timestamps.

Use one 2.2 kΩ pull-up on each line upstream, already on the transport board. This board has 2.2 kΩ per line on each isolated output. Disable further pull-ups. With a selected 150 mm trunk and 250 mm branch, assumed 100 pF/m cable and 80 pF fixed capacitance, the [RC estimate](https://www.ti.com/lit/an/slva689/slva689.pdf) gives about **115 ns** rise time. The previous 4.7 kΩ branch estimate is 155 ns for the same wiring. The 120 ns screening target is conservative. Check both ends with a low-capacitance probe, including the effect of the probe, contacts and bends. At 3.3 V and 0.4 V low the sink load is about 2.64 mA. Qualify a longer run by measurement. Never enable multiple branches together.

**Use the [installed cable study](../routes/) for the shelf machine.** The 250 mm example only reaches the transfer head. The exit branch needs about 481 mm before service slack. Check all four branches under load.

Run `python3 -m unittest electronics.angle.test_sampling` from the repository root for timing, counters, address isolation and fault tests. The [assembly review](../README.md) still applies.
