# OpenPlotter electronics

[![Encoder board and connector](angle/preview.png)](angle/)

The A1 boards are engineering prototypes. See the [motion controller](motion/), [front controls](panel/), [roller encoder](angle/), [four-channel switch](mux/), [paper optics](paper/) and [transport controller](transport/). Each page includes component and solder sides, a mounting drawing, schematic and individual copper plots. Use [the build status](../docs/readiness.md) alongside these drawings. CAD clearance and KiCad checks cannot demonstrate sensor performance, power integrity, thermal margins or paper registration.

[Board mounting plan](transport/fit.md) · [Motion firmware](../firmware/motion.md) · [Electrical tests](tools/test_assembly.py)

## Before a quote

1. Open the project in KiCad 9. Review the schematic, mounting dimensions, stack thickness and mating connectors. Inspect the SVG plots in `layers/` at full zoom. All copper plots look down from the component side. The rendered back view looks directly at the underside.
2. Use **one project at a time**. Its `fab/gerbers.zip` includes copper, masks, front paste, silkscreen, outline and separate plated and non-plated drill plots. Set the layer count and thickness from page 1 of `drawing.pdf`. Check the [assembly size limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) for the chosen service. Ask for assembler panelisation and rails if needed. The supplied files describe individual boards.
3. For JLCPCB assembly using LCSC catalogue parts, use the matching `fab/bom.csv` and `fab/placements.csv`. The [placement coordinates](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) are millimetres from the lower-left corner, X right and Y up. All fitted components go on top. Through-hole parts require a service that supports them. Verify availability, minimum quantities and exact manufacturer codes before accepting substitutions.
4. Inspect **each placement** in the assembler preview, especially polar parts, connector openings, pin 1 and through-hole sockets. The [assembler's zero angle can differ](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2) from the library footprint. Catalogue rotation adjustments in [publish.py](tools/publish.py) are provisional. Halt on a mismatch. Save the corrected preview and compare the physical first article before ordering more.

No board has been uploaded, ordered, electrically commissioned or physically tested.

## Regenerate

Open the native projects for ordinary edits. The design scripts regenerate the sources and overwrite manual PCB edits. Store any change you want to regenerate in the appropriate generator first. The publisher only reads native KiCad files. Use KiCad 9.0.8 with its Python bindings, matching libraries including 3D models, Inkscape, DejaVu Sans, Pillow and ReportLab 5.1.3 available to the same interpreter. Set KiCad's library path variables if installed outside the default locations.

```sh
export PYTHONPATH=electronics/tools
/usr/bin/python3 electronics/tools/publish.py --check angle
/usr/bin/python3 electronics/tools/publish.py angle
kicad-cli pcb export step -f --drill-origin --subst-models -o electronics/angle/angle.step electronics/angle/angle.kicad_pcb
PYTHONPATH=cad .cad-env/bin/python electronics/angle/fit.py electronics/angle/angle.step
```

Omit the project name to process all boards. Publishing requires zero reported ERC and DRC violations including schematic parity and compares fitted references to the exported BOM. It does not validate numeric pin assignments against datasheets or the supplier's placement database. The STEP fit check uses the [mechanical environment](../cad/).

KiCad library footprints and associated 3D models are used in the designs under the [KiCad library licence and design exception](https://www.kicad.org/libraries/license/).
