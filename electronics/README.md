# OpenPlotter electronics

[Electrical simulation results and bench priorities](validation/) cover all eleven KiCad projects. **Keep production on hold** pending servo, restart and optical tests.

[Download all nine assembly jobs](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/electronics/order/OpenPlotter-PCBA.zip) · [Illustrated quote guide](order/)
[External DC pilot A1](../docs/pilot/) has a separate prototype fabrication set, [drawing](../docs/pilot/drawing.pdf) and [layer views](../docs/pilot/layers.png). This optional restart circuit is outside the nine-job assembly kit.

[Lean A1 hand-soldered controller, 3D model and layer drawings](../docs/lean/controller/) is a separate option for manual feed. It uses socketed modules and has its own bare-board fabrication archive.


**Use [Motion A3](motion/) and [Transport A2](transport/).** Discard older sets including placement files. Motion now has dedicated driver bypass returns. Transport adds two input pull-ups and higher-rated current sense resistors. Seven designs remain A1. See the [copper readback](copper/) and [paste and drill comparison](stencil/).

[Interactive copper and pin viewer](viewer/) · [Open the 77-page drawing book](boards.pdf) · [Installed optics](paper/locations.svg) · [Cabinet drill guide](transport/mount/base.svg) · [Parts, assembly costs and stock risks](assembly/)

[Assembled plotter and service drawings](installed/) · [Panel cable path](fascia/) · [Wire labels and connectors](loom/) · [Pocket seating trial](seat/) · [Temperature study and probe map](heat/) · [Encoder cable lengths and fit](routes/)

[![Inside the controller bay with all three custom base boards](installed/cutaway.png)](installed/)

Select a board to inspect its populated 3D model, front and back, copper layers, mounting dimensions, schematic and factory files. Each image is a separate view with its own scale.

| Motion | Controls | Transport |
|---|---|---|
| [![Motion board](motion/preview.png)](motion/) | [![Panel](panel/preview.png)](panel/) | [![Transport](transport/preview.png)](transport/) |
| [Main controller](motion/) · 1 | [Keys and indicator](panel/) · 1 | [Feeder controller](transport/) · 1 |
| [![Encoder switch](mux/preview.png)](mux/) | [![Roller pickup](angle/preview.png)](angle/) | [![Reflective paper detector](paper/paper-reflect/preview.png)](paper/paper-reflect/) |
| [Encoder switch](mux/) · 1 | [Shaft sensor](angle/) · 4 | [Reflective sensor](paper/paper-reflect/) · 5 |
| [![Emitter](paper/paper-tx/preview.png)](paper/paper-tx/) | [![Receiver](paper/paper-rx/preview.png)](paper/paper-rx/) | [![Transmission detector](paper/paper-analog/preview.png)](paper/paper-analog/) |
| [Infrared emitter](paper/paper-tx/) · 3 | [Beam receiver](paper/paper-rx/) · 2 | [Transmission detector](paper/paper-analog/) · 1 |

**Quantities are for one hanging machine.** The hand-fed build can start with just motion and the front controls. The full prototype has 19 boards across nine designs. The transport render includes the separately fitted Pico WH. Cable leads, power controls, end switches, the independent seating sensor and external supplies need their own hardware. See [build status](../docs/readiness.md) and [optics locations](paper/).

[Board mounting plan](transport/fit.md) · [Motion firmware](../firmware/motion.md) · [Electrical tests](tools/test_assembly.py)

[X home fork](home/) · [Lift and arm switches](limits/) · [Independent cam contacts](cam/) · [Servo seat and cable](../docs/pen-drive.md)

[External supply and restart tests](power/) · [USB diagnostics](../firmware/diagnostic/) · [Paired edge capture](../firmware/edge_capture/)

## Before a quote

1. Open the project in KiCad 9. Review the schematic, mounting dimensions, stack thickness and mating connectors. Inspect the SVG plots in `layers/` at full zoom. All copper plots look down from the component side. The rendered back view looks directly at the underside.
2. Use **one project at a time**. Its `fab/gerbers.zip` includes copper, masks, front paste, silkscreen, outline and separate plated and non-plated drill plots. Set the layer count and thickness from page 1 of `drawing.pdf`. Check the [assembly size limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) for the chosen service. Ask for assembler panelisation and rails if needed. The supplied files describe individual boards.
3. For JLCPCB assembly using LCSC catalogue parts, use the matching `fab/bom.csv` and `fab/placements.csv`. The [placement coordinates](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) are millimetres from the lower-left corner, X right and Y up. All fitted components go on top. Through-hole parts require a service that supports them. Verify availability, minimum quantities and exact manufacturer codes before accepting substitutions.
4. Inspect **each placement** in the assembler preview, especially polar parts, connector openings, pin 1 and through-hole sockets. The [assembler's zero angle can differ](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2) from the library footprint. Catalogue rotation adjustments in [publish.py](tools/publish.py) are provisional. Halt on a mismatch. Save the corrected preview and compare the physical first article before ordering more.

No board has been uploaded, ordered, electrically commissioned or physically tested.

## Regenerate

Open the native projects for ordinary edits. The design scripts regenerate the sources and overwrite manual PCB edits. Store any change you want to regenerate in the appropriate generator first. The publisher reads the native KiCad files and writes the drawing and fabrication packages. The 3D STEP is generated separately. Rebuild the combined book using `/usr/bin/python3 electronics/tools/atlas.py` with pypdf 6.9.2 and the same drawing libraries. Use KiCad 9.0.8 with its Python bindings, matching libraries including 3D models, Inkscape, DejaVu Sans, Pillow and ReportLab 5.1.3 available to the same interpreter. Set KiCad's library path variables if installed outside the default locations.

```sh
export PYTHONPATH=electronics/tools
/usr/bin/python3 electronics/tools/publish.py --check angle
/usr/bin/python3 electronics/tools/publish.py angle
kicad-cli pcb export step -f --drill-origin --subst-models -o electronics/angle/angle.step electronics/angle/angle.kicad_pcb
PYTHONPATH=cad .cad-env/bin/python electronics/angle/fit.py electronics/angle/angle.step
```

Omit the project name to process all boards. Publishing requires zero reported ERC and DRC violations including schematic parity and compares fitted references to the exported BOM. It does not validate numeric pin assignments against datasheets or the supplier's placement database. The STEP fit check uses the [mechanical environment](../cad/).

KiCad library footprints and associated 3D models are used in the designs under the [KiCad library licence and design exception](https://www.kicad.org/libraries/license/).

## Fabrication readback

Run `/usr/bin/python3 electronics/tools/check_fab.py` with KiCad 9 bindings and `python3 electronics/tools/test_assembly.py` to verify the committed packages. The first reads the native pad positions and drill classes, then parses each archived X2 top copper and Excellon file independently. It also compares the profile bounds, BOM and placement rows. The second checks archive members and selected component centres and rotations.

Across one of each current board design, **786 numbered copper pad positions, 479 plated holes and 32 non-plated holes** matched the native projects. Counts include thermal pads and vias. The [copper checks](copper/) separately reconstruct labelled connections from the plots. Verify the assembler's actual feeder orientation. Review the fabrication viewer before ordering.
