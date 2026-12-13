# Assembly review · Motion A3 and Transport A2

**Start with motion and the front panel.** One installed hand-fed set contains **$16.27** in catalogue components. The hanging machine has **$56.40** installed, including those two boards. Nine separate assembly jobs could cost much more than the parts. These figures exclude bare PCBs, labour, external hardware, shipping, VAT and currency conversion.

[All 46 parts and quantities](parts.md) · [216 individual rotation checks](placements.csv) · [Public catalogue snapshot](catalogue.csv) · [Board previews and drawings](../README.md)

![Alternative parts quantities and two separate assembly fee examples for the two machines](costs.svg)

## What to build first

- Ask for a price on the motion board first. Its two exposed-pad motor drivers and the radio module are good candidates for factory placement. Check [current and thermal limits](../motion/current.md). The hand-fed count assumes one motion board and one panel. A paper detector is optional on this build.
- The pocket version adds transport, a multiplexer, four shaft boards, five reflective boards, three emitters, two beam receivers and one analogue receiver. Prove one shaft sensor and two registration sensors before buying duplicate assemblies. Budget separately for the Pico WH, harnesses and terminations, sensors outside these boards, fasteners, power controls, external supplies and machinery. The [assembly plan](../README.md) defines the configuration.
- Consider bare PCBs for the optical boards and hand assembly of the small parts if tools and skill permit. The four optical designs contribute **$21.95** in installed components, including **$15.63** for the eight phototransistors. Other potential savings come from hand-fitting the eight through-hole components on motion and 33 on transport. Keep the original BOMs intact and record every omission in a separate build list. Align the carrier sockets with the Pico before soldering.
- Avoid cross-substituting the two 100 nF codes purely for price. The [Yageo part](https://jlcpcb.com/partdetail/C14663) and [Samsung part](https://jlcpcb.com/partdetail/C1591) both use 0603 footprints. Consolidation is worth reviewing for the low-voltage optical boards if it reduces extended-part charges. Check capacitance at bias, voltage rating and assembly stock before changing procurement.

## Supply exceptions

The **13 December 2026** catalogue snapshot compares the JLCPCB product title with the exact MPN in each published BOM. All 46 matched. The two stock columns in [parts.md](parts.md) preserve the public page's `canPresaleNumber` and `overseasStockCount` fields. These are different views with unknown allocation rules. Counts can be stale or inconsistent. A matching part and positive count do not guarantee availability in a particular service.

| Priority | Evidence | Action |
|---|---|---|
| Optical receivers | [TEMT7100X01 C144928](https://jlcpcb.com/partdetail/C144928) had **9** in each field. One pocket requires 8. A second analogue board brings usage to 9 before losses. | Confirm assembly stock first. [DigiKey UK cut tape](https://www.digikey.co.uk/en/products/detail/vishay-semiconductor-opto-division/TEMT7100X01/4075722) and [Farnell UK 1779653](https://uk.farnell.com/vishay/temt7100x01/phot-trans-pcb-smd-fil-870nm/dp/1779653) list the same phototransistor for local fit. The similar TEMD7100X01 is a photodiode and unsuitable as a direct replacement. |
| Angle ICs | [AS5600-ASOT C499458](https://jlcpcb.com/partdetail/AMS-AS5600ASOT/C499458) showed **0** presale, **1,114** overseas and an InStock flag. Four are needed. | Ask for allocation by exact code. [AS5600-ASOM C79815](https://jlcpcb.com/partdetail/C79815) is the same [SOIC-8 device in a shorter reel](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/10/C79815.pdf#page=37). Its own JLC page showed zero in both fields. Try [Farnell UK 4158625](https://uk.farnell.com/ams-osram-group/as5600-asom/magnetic-sensor-3-to-5-5v-soic/dp/4158625) for hand placement. [Catalogue pin direction](https://easyeda.com/api/products/C79815/components?version=6.5.1) also places pin 1 at bottom left, so the same −90° correction is plausible. Verify the tape orientation and preview again. |
| Remaining low counts | [C108859 bulk capacitor](https://jlcpcb.com/partdetail/C108859) showed 74 presale for 5 installed. [C3151600 IR LED](https://jlcpcb.com/partdetail/C3151600) showed 97 for 8. | Recheck before multiples or reorders. Verify capacitor height, polarity and lead spacing before changing vendor. |

Transport A2 adds two pull-ups and uses four higher-rated 0.2 Ω resistors. Motion A3 rotates and moves the two 5VOUT filter capacitors. No design was uploaded. If substituting, review the new package drawing, function, temperature and voltage ratings, actual tape orientation and the corresponding assembly files together.

## Parts and service are separate

The figures use each component page's USD `initialPrice` multiplied by the fitted quantities, with unrounded arithmetic until display. This ignores price breaks, minimum component quantities and attrition. The [published capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) list two boards as the minimum assembly order. As an illustration, assume a separate order per design with at least two of each board, including any additional spares. Hand-fed then needs 4 assembled boards with **$32.54** of parts. Pocket needs 24 boards with **$85.60**. A bare PCB fabricator may require more boards than are assembled.

For separate single-sided Economic jobs, the [fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price) lists $8.18 setup plus $1.53 stencil per job. Two jobs give **$19.42** and nine give **$87.39**. If every extended SMT code incurs a $3.07 feeder charge on each distinct design, 15 and 37 entries would add **$46.05** and **$113.59**, respectively. The same code can recur on different designs. The calculation excludes manual components from feeder counts. Additional soldering, joint, inspection, X-ray, packaging and other charges may apply. Eligibility and fees require supplier confirmation, especially for small boards. Standard service lists 70 × 70 mm minimum and may need panelisation. Economic lists 10 × 10 mm minimum. Mixed designs on one panel can still incur per-design fees. No quote has been obtained.

## Rotation check

The readback uses the actual vector from pad 1 to pad 2 in every fitted native footprint. It removes the KiCad footprint angle and compares the vector at zero with the public EasyEDA land pattern for that LCSC code. Both vectors use positive Y upwards and counterclockwise angles. The resulting correction plus the KiCad rotation must match the CPL value modulo 360°. The check allows 180° symmetry for rectangular chip resistors, ceramic capacitors and the two-terminal pushbutton. The LED and phototransistor catalogue symbols C2297, C3151600 and C144928 use reversed numbering, so the audit reverses their pad vectors to preserve cathode or emitter polarity.

All 216 placements across one of each design passed independently of the publisher's correction table. No correction was indicated. This compares library geometry. It cannot verify the assembler's actual tape pocket, every pin function, placement centroid, nozzle, paste or orientation after a vendor substitution. In the [assembly preview](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2), verify the ESP32 antenna end, driver pad 1, sensor polarity, capacitor positive ends, TVS stripe, header keying and cable exits. Check the first article before committing to multiples. The [separate fabrication readback](../tools/check_fab.py) covers placement coordinates and drill data.

## Reproduce

From the repository root, the quantity calculator only needs Python 3. The default basket is one hand-fed machine **plus** one pocket machine. It emits TSV on standard output and sends totals and supply flags to standard error. The early warning triggers when either count leaves at most one spare or the listing is unavailable.

```sh
python3 electronics/assembly/audit.py --quantities > /tmp/both.tsv
python3 electronics/assembly/audit.py --quantities --hand 1 --pocket 0
python3 electronics/assembly/audit.py --quantities --hand 0 --pocket 1 --pairs
```

For the full offline audit use KiCad 9's Python bindings. Add `--write` to regenerate `parts.md`, `placements.csv` and `costs.svg` from the local snapshot. The service rates in the graphic are fixed assumptions. If refreshing, check the fee schedule separately.

```sh
/usr/bin/python3 electronics/assembly/audit.py
python3 electronics/assembly/catalogue.py --online --output /tmp/catalogue.csv
/usr/bin/python3 electronics/assembly/audit.py --catalogue /tmp/catalogue.csv
```

Only the optional online refresh reads public sites, requesting each code individually from JLCPCB and EasyEDA. It sends no layouts, quantities or project files. Review any change in public field definitions or angle conventions before replacing the snapshot. Cached `Cnnn.html` and `Cnnn.json` pairs can instead be read with `--cache DIR --date YYYY-MM-DD`.
