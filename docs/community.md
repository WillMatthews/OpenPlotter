# What plotter users would test first

![Three split pen collars and a pen seated on the forked height setter](hardware/pens.jpg)

**Start with one fine, low-pressure pen, one ream of flat 80 gsm A4 and a drawing that includes real work at its densest.** Prove a single sheet, then two, then ten. Inspect the last sheet as carefully as the first. The cheapest useful upgrade may be a different paper or a better path order.

The accounts below describe particular machines, materials and people. The tests are proposals for OpenPlotter. No physical batch results are available yet. DrawingBots is a [community-curated resource](https://drawingbots.com/about/) and its [supplies catalogue](https://drawingbots.com/knowledge/supplies/) includes affiliate links. Treat it as a shortlist. The comparisons below use public pages, without assuming access to private Discord discussions.

## The wheels change the choice of paper

The closest mechanical comparison is a [discussion among vinyl-cutter users plotting with pens](https://www.reddit.com/r/PlotterArt/comments/1j2e1o2/why_dont_more_people_use_vinyl_cutters_as_pen/). One user saw a grit impression from the back, ink picked up and redeposited by the upper wheels, and visible stepping on curves at speeds that worked for straight lines. Another reported degraded feed accuracy with a carrier mat on several cutters. These are owner reports, without controlled force or speed measurements.

Keep the [260 mm drawing width](motion.md). With a centred sheet, each side margin is 18.5 mm. The 11 mm pinch face centred at X143 begins at X137.5, leaving 7.5 mm from the planned ink limit at X130. The 11 mm lower exit idler centred at X140 leaves only 4.5 mm underneath. The 10 mm upper tyre leaves 5 mm on the ink side. These are nominal gaps. Check for lateral wander, nib width and wet spread before reducing them.

1. Shuttle blank paper first. Tilt the sheet under a light and inspect both wheel tracks for embossing. Check both faces. If marks deepen with reversals, recheck matched spring forces and wheel runout against the [tracking log](bench.md).
2. On a sacrificial page, draw near both limits while staying inside the profile. Follow with a blank witness sheet. Repeated ink marks beside the drawing suggest transfer by a rotating part. A broad mirrored patch on the next sheet suggests transfer in the stack.
3. Keep the active sheet supported over the output stack and the transfer rollers clear during drawing. Test the [tray](tray.md) empty and near capacity. A carrier mat adds another moving load and changes thickness at the separator.

## Match the pen to the failure

| Observation | What people found | OpenPlotter check |
|---|---|---|
| Faint lines always on one side | A [new owner using felt pens](https://www.reddit.com/r/PlotterArt/comments/1ryyonj/new_plotter_seems_uneven/) saw the same side draw lighter across two jobs. A respondent reported improvement after changing both the reference height and spring setting, so the cause remains uncertain. | Plot the same hatch at left, centre and right. Compare platen height and free pen travel before replacing ink. |
| Starts missing, followed by crushed tips after adding pressure | [Stoli’s wall plotter build](https://forum.v1e.com/t/wall-mounted-pen-plotter/47355?page=2) describes slight slider binding defeating a light return spring and a stronger spring overloading fineliners. | Check the complete collar and pen for free gravity return at several carriage positions. Keep the servo as a lifter. Avoid loose weights on an overhead machine. |
| Short tails between strokes | [Felipe OG’s four trials](https://blog.felipeog.com.br/en/blog/pen-plotter/primeiros-testes/) showed travel beginning before the pen cleared. A 100 ms delay around lift movements nearly eliminated tails. Some returned at 75 ms. The paper and setup also changed. | Inspect the [alternating hatch and dots](calibration.md). The host starts with 80 ms after each Z move. Test one timing change at a time on identical stock. A stationary blob and a travel tail need different remedies. |
| White gel skips on dark paper | [Michelle Chandra’s artist interviews](https://penplotterartwork.com/blog/2023/10/11/how-to-pen-plot-on-black-paper/) include slow plotting and repeat passes. In a [white-ink troubleshooting thread](https://www.reddit.com/r/PlotterArt/comments/1e8bgur/need_help_with_white_ink/), one owner still had failures after slowing down. Others found a little texture helpful. | Reserve for manual trials. Compare two surfaces, the same pen and one pass. Let the first pass dry before adding another. Recheck the optical edge signal on dark stock. |
| Fountain pen fades partway through | [mrmrs’ plotting notes](https://mrmrs.cc/writing/pen-plotting-intro/) report variable flow, regular cleaning and easier registration with identical pen bodies. | Test both drawing directions and a restart after a drying pause. Mark nib rotation and insertion depth. A vertical holder needs its own trial before committing a set of sheets. |

DrawingBots lists smooth Bristol and 300 gsm black stock among artists’ options. The [feeder](feeder.md) uses a tight turn and a separator adjusted for one stock. A good surface for a stationary sheet can be a poor feed candidate. Qualify 160 gsm separately by manual loading first.

## Plot time, dense lines and stroke order

[David Bliss](https://davidbliss.com/2021/09/13/penelope/) traced long plots and end blobs to a graphics export that split lines into tiny independent strokes. [Unsharpen’s comparison](https://unsharpen.com/measuring-how-far-pens-write-writing-distance-test-pattern/) held drawing distance near 512 m while sorting reduced estimated pen-up travel from about 512 m to 1 m. The calculated time fell from about 132 to 97 minutes. Extra optimisation made little difference on that particular file. These were software estimates.

The [virtual sender](virtual.md) gives another comparison. Five horizontal lines from X20 to X220 at drawing Y10 through Y14 each cover 200 mm. Splitting each into equal separate strokes **after** path preparation keeps the same 1,000 mm of ink and the same drawing order.

| Separate strokes | Simulated seconds, rounded |
|---:|---:|
| 5 | 80 |
| 50 | 106 |
| 500 | 369 |

Reproduce with the installed host package. This isolates the effect of stops and lifts. Wi-Fi time, pen changes and sheet handling are excluded.

```python
from openplotter.job import Layer, program
from openplotter.virtual import run

for count in (1, 10, 100):
    width = 200 / count
    paths = [[(20 + i * width, y), (20 + (i + 1) * width, y)]
             for y in range(10, 15) for i in range(count)]
    commands, _, _ = program(Layer(1, "black", paths))
    print(len(paths), round(run(commands).seconds))
```

- For handwriting, start with [DrawingBots’ single-line lettering](https://drawingbots.com/guides/single-line-text-for-pen-plotters/). Check accents, counters and gaps with the intended pen. A font outline makes the pen trace both edges.
- For line art, compare the source and preview. [Drawing With Machines](https://github.com/golanlevin/DrawingWithMachines/blob/main/generating_svg/vpype_svg_prep/README.md) demonstrates cropping, sorting and simplifying. OpenPlotter fits or rejects oversized work. Deliberately crop stray paths before loading. Near-touching endpoints can merge. Brushes and broad nibs may need a preserved direction that the current optimiser cannot guarantee.
- For colour, [DrawingBots’ layered examples](https://drawingbots.com/guides/multi-color-pen-plotting-from-a-photo/) show how density and paper colour affect which layers earn their place. Choose a small palette, register the sheet once and change pens manually. Avoid attaching tape to a moving sheet.
- Compare 10, 20 and 30 mm/s on identical small samples at fixed acceleration before asking for more speed. These are proposed bench settings. A speed percentage from another plotter has no fixed conversion to this machine. Check curves, closed joins, starts, ink coverage and tracking at every step.

## Drying has two deadlines

**Before the next crossing.** [Abe Pazos’s art-fair notes](https://buttondown.com/hamoid/archive/abes-art-code-journey-may-2024/) show a gel pen lifting fresh ink where paths repeatedly crossed. He experimented with removing overlaps. A delay after finishing cannot repair this. Inspect intersections first, thin the hatch or separate dense passes. His experience also shows why a sleeping laptop can leave a pen marking one spot.

**Before the next sheet.** In [Mountain of Ink’s hand-written paper comparison](https://mountainofink.com/blog/copy-paper-conundrum), one inexpensive stock dried in 5 seconds with heavy bleed-through, while another took 40 seconds with much cleaner results. The [ink property tests](https://mountainofink.com/blog/ink-properties) also show how nib choice changes drying. These observations explain why the [example queue’s](../examples/batch.json) 15 seconds is only a placeholder.

For a bench trial, finish each coupon with the wettest intersection, a dot and a hatch. Start a timer at the last stroke. On separate coupons try 5, 15, 30 and 60 seconds. Lay clean paper over each, add the weight of nine more sheets for one minute, then lift straight up. Inspect the witness and original for transfer, sticking and bleeding. Repeat the first clean interval three times, then test the next longer interval in the actual drop tray. If all fail, extend the delay or change materials. Confirm ten consecutive clean outputs before trusting the combination. Compare the first mark after each pause with the last mark before it.

## Access and recovery

The [AxiDraw product page](https://shop.evilmadscientist.com/productsmenu/890AxiDrawV3) suggests hands-free writing as an application. That is a manufacturer’s use case. In her [first-person account of Cinematica](https://www.imperica.com/en/magazine/tics-and-tech), Rosa Francesca describes participants making drawings without manual mark-making and explains how unwanted clicks still made setting up software difficult. [BPLOT](https://apricot.cis.ibaraki.ac.jp/BPLOT/) offers another approach through text-based preparation of tactile graphics. OpenPlotter draws ink and offers no embossing capability.

Check the whole task with the intended operator. At shelf height, try loading one-handed, retrieving a page, exchanging a pen and clearing a simulated double feed with power off. A removable magazine loaded at desk height may matter more than a larger hopper. Test the 450 mm loading clearance with a cardboard model. Preserve front loading if the upper reach fails. Use distinct button shapes and readable labels, provide text for every colour-coded state and test prompts with keyboard-only input. OpenPlotter has yet to undergo accessibility testing.

[Aesthetic Data’s practical checklist](https://aestheticdata.eu/useful-things-to-know-when-using-a-pen-plotter/) recommends a short trial and watching the first lines. Add a written record of the paper, side, pen, ink age, settings and last confirmed sheet. On a fault, inspect the actual stack before reprinting. An Idle report cannot establish that a pen wrote or that a sheet landed.
