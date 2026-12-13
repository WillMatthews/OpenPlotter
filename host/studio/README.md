# OpenPlotter Studio

Preview an SVG, watch the pen draw and rehearse up to ten A4 sheets on your computer. Studio works offline once installed. It has no connection to a machine.

![Landfall with paper path statistics, estimated time and sheet queue](preview.png)

## Try the example

From the root of the repository on Linux or macOS, install with Python 3.12. If you already have the host environment, repeat the install to pick up the new launcher.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ./host
.venv/bin/plot-studio
```

The launcher opens a local browser tab. If needed, use `--no-browser` and open the printed loopback address on this computer. Leave the terminal open. Reloading clears the queue. Stop the server with Ctrl+C.

1. Choose **Try Landfall**. With **Fit to travel**, this example draws 18.50 m of line, moves the paper 6.69 m and reverses feed 453 times. That makes it a demanding registration trial. Start with the [small test chart](../../examples/pen-20.svg) for real pen work.
2. Press play, change speed or drag the time slider. Enable **Pen up** to see repositioning in orange. Zoom in and drag the page to inspect crossings. The dashed box marks the reachable 260 × 195 mm rectangle on a landscape sheet.
3. Set **Copies** to 2 and choose **Update preview**. Under **Simulate a fault**, select **Double feed** on sheet 2. Rehearse and open the log. Check that the first sheet reached the pocket, the second stopped before drawing and the download is disabled. Return to **Normal run** and rehearse again.
4. Remove Landfall and add [two-pens.svg](../../examples/two-pens.svg). Switch to **Actual size** and update. The frame should be 90 × 50 mm. Select just the second colour and update again. The circle stays in place because the entire artwork determines scale and position.

## Prepare your own pages

Drop plain SVG files or use **Add SVG**. Give every shape a visible solid stroke, with one colour per pen. Choose #RGB, #RRGGBB, CSS colour names or integer rgb(r,g,b). Colours can be inherited from a group. Studio rejects hidden strokes, transparency, zero widths and incomplete path commands. It traces only the outline of a stroked, filled shape. Check the placement of transformed shapes and very short marks in the preview. Outline text, split dashes into paths, expand instances and remove fills, style sheets, masks, external references and effects. The converter can merge, reorder or simplify lines. Compare against your artwork. Actual size centres the drawing bounds and rejects oversized files. Use a single source SVG for aligned pen passes.

Select a drawing to change its size, colour or copies. The arrows move whole groups of copies. The distance, reversal and stroke figures describe **one copy of the selection**. The lower estimate covers the queue. Ten sheets is the simulation limit. The pocket has no demonstrated capacity yet.

* **One matching stroke colour throughout** runs the [pocket coordinator](../../docs/simulation.md) with simulated confirmations. It adds the selected drying time per sheet and illustrative handling delays. The log stops at the first hold. This cannot predict which real sheets will jam or slip.
* **Multiple pens** adds each drawing time and a drying allowance per sheet. Allow extra time for handling and manual changes. Playback follows the [virtual controller](../openplotter/virtual.py), including acceleration. It assumes perfect registration, a fixed preview line width and no ink spread. See the [registration magnifier](../../sim/ink_view/) for error examples.

## Download a manual pack

The ZIP contains a checklist in `run.txt`, a PNG proof for every page and numbered NC files. An export always requires manual sheet handling. Unzip and inspect every page. Only use these commands after [commissioning](../commission/) on a compatible controller. Remove both squaring keys before motion. Keep the paper gripped through all colours on a sheet. Confirm park and Idle, then change the pen without shifting the origin. Test real drying and smearing with the [pen cards](../ink/).

## Local limits

The server listens on 127.0.0.1, checks the request origin and serves packaged files only. Each conversion uses a temporary folder and a fresh worker with a 45 second timeout. Allow up to 2 MB per SVG and 5 MiB for the encoded request. Complex jobs can reach the 120,000 path point or 32 MiB result limit first. Simplify or split them. Copies share a preview. Retain your originals and only load drawings you trust.
