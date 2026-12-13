# Explore the copper

[Download the standalone viewer](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/electronics/viewer/boards.html) · [File in this revision](boards.html) · [Fabrication drawings](../boards.pdf) · [Machine wiring](../loom/)

[![Tracing PAUSE_N from the control panel connector to the ESP32](preview.png)](boards.html)

Save **boards.html** and open it locally in a browser. GitHub may display the HTML as text. No server, libraries, internet access or board connection are needed.

1. Pick a board and click a pad. The highlighted signal stays selected when switching copper layers. All views look through the board from above, including B.Cu. Mirror the mental view when probing the underside.
2. To follow the pause button, choose Motion, J7, pin 4. **PAUSE_N** also reaches R9 pin 2 and U1 pin 7. Change layers to follow the entire route. The [wiring card](../loom/) connects it to the separate Controls board. Highlighting stops at each PCB.
3. Search by reference, value, manufacturer number, LCSC code or signal. Select a result from the filtered menus. Try C701341 for the radio module. Click a highlighted destination in the sidebar to inspect that device. Clear resets the view.
4. Drag to pan, scroll to zoom or use the buttons. Hide labels on small passive parts. Hide copper pours to inspect covered connections. Front components disappear on internal and rear layers unless they have drilled pads.

The viewer reads nine native KiCad projects, with 214 fitted placements and four additional solder interfaces on the optical boards. Labels sit at the centre of each visible pad group. Some overlap at this scale. Board corners, hole shapes, pad markings and labels are illustrative. The viewer omits package outlines, paste, mask and silkscreen. The [native PCB files, layer drawings and Gerbers](../) remain the manufacturing references. Highlighting displays the net assignments in the saved project and cannot detect an open solder joint or a stale pour.

## Reproduce

With KiCad 9 and its Python bindings installed, run from the repository root. Omit `--check` to regenerate. The second command inserts the browser tests into a temporary copy, leaving the distributed file unchanged.

```sh
/usr/bin/python3 electronics/viewer/generate.py --check
sed '/^<\/script>/e cat electronics/viewer/check.js' electronics/viewer/boards.html > /tmp/board-test.html
```

Open that copy in a browser. A successful run changes the title to **PASS 782 pads 22 layers** after checking layer selection, trace counts, pad counts, the optical solder points, a part search, pin assignment, zoom and reset. The test uses GNU sed.
