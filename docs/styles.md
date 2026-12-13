# Three enclosure directions

Compare the same A4 sheet and camera angle. These are styling studies of the core machine with the feeder and catch tray detached. The chosen treatment will carry through to those parts. The [first version](openplotter.png) is the mechanical reference. These alternatives do not replace its print files yet.

| A · Porcelain | B · Graphite | C · Lagoon |
|---|---|---|
| ![Porcelain](option-A.png) | ![Graphite](option-B.png) | ![Lagoon](option-C.png) |
| Soft white shell, a thin light bar and three circular controls. | Dark glass, a knurled dial and a small progress display. | Teal lid, ribbed cream base, three large keys and a segmented status bar. |
| Quietest on a shelf. The large radii will need care where printed panels meet. | Easiest to read at a glance during a batch. Adds a display, encoder and wiring. | Keeps the original orange Load key. Easiest to operate by touch and simplest to print in two colours. |

**Decision** — Will chose the [original enclosure](enclosure.md). These alternatives remain archived as design studies in [issue 3](https://github.com/WillMatthews/OpenPlotter/issues/3).

To reproduce, run `blender -b -P cad/studio.py -- A` from the root. Substitute B or C. The procedural shells illustrate proportions, materials and controls. The real lid needs the removable strip for long pens and panel splits for the print bed.
