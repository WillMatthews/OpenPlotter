# Prepare an assembly quote

[Download the nine-job kit](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/electronics/order/OpenPlotter-PCBA.zip) · [Drawing book](../boards.pdf) · [Stock and rotation checks](../assembly/) · [Drill review](../stencil/)

[![Local order review page showing the Motion A3 controls and checkboxes](review.png)](OpenPlotter-PCBA.zip)

Extract the whole archive and open **index.html** locally. Use the hand-fed filter for just Motion A3 and Panel A1. Each job contains the same three files as the corresponding board's fabrication directory, with a revision in each filename to help keep downloads together. The images are reference views. The 19-board pocket includes the same two boards as the hand-fed machine.

1. For each job separately, use its inner **gerbers.zip** for the bare board. Compare the outline, holes and layer count to the drawing. Specify the listed FR4 thickness. Keep the optical boards at 0.8 mm. Choose green mask and check the finish, edge clearance, overhanging parts and handling rails with the assembler.
2. For top-side assembly, pair **bom.csv** with **placements.csv** from that same job. The LCSC codes identify the requested parts. Request all listed parts including manual placements. Verify the connector leads and orientation, placement centres, polarity and hidden thermal pads. Record any part that requires hand fitting. The Pico WH, cables, power modules, mechanics and optical leads are separate.
3. Check quantities and total cost before accepting a quote. [JLCPCB's capability table](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) lists a 10 × 10 mm single-board minimum for Economic and a 70 × 70 mm minimum for Standard. Every outline here meets the former size minimum. Only Motion and Transport meet the latter as individual boards. Check the actual job eligibility, panel handling and [through-hole charges](https://jlcpcb.com/help/article/pcb-assembly-faqs). Use factory panelisation if required and verify the repeated placement preview.

**Prototype only.** No files have been submitted and the boards have no physical results. The local review ticks are temporary. Keep a record of accepted files and previews outside the archive.

## Reproduce and verify

Run `python3 electronics/order/pack.py` from the repository root. It checks all nine BOMs against the catalogue snapshot, matches placement references, checks layer inventories and compares the complete archive to the source files. Follow the separate [KiCad checks](../README.md) after a design change. Rebuild with `--write` only after checking schematic title blocks and board dimensions. To check an extracted copy for corruption on Linux, run `sha256sum -c SHA256SUMS` inside it.
