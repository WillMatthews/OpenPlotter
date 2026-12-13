# Prepare an A4 batch

## Prepare files for manual loading

After [installing the host package](README.md), run the following from the repository root.

```sh
.venv/bin/python -m openplotter.batch examples/batch.json --export plots/run-01
```

This writes up to ten independent numbered NC files, matching previews and a printable run list. Use a new directory each time. Every sheet is checked before export. A failed export leaves earlier runs alone. Review the previews and complete [commissioning](../firmware/README.md) before any movement. Follow the run list, manually register each sheet and execute one file at a time through the controller. No command is sent by the exporter. Drying and unloading are manual. The stock and space options apply only to the simulation.

## Rehearse automatic feeding offline

This offline simulator checks a single-pen queue and the sequence needed to move each sheet from the top hopper to the output tray. It has no network or machine interface. It cannot verify that the physical feeder separates sheets or that ink has dried.

Install the [host package](README.md) first. From the repository root run

```sh
.venv/bin/python -m openplotter.batch examples/batch.json
.venv/bin/python -m openplotter.batch examples/batch.json --space 1
.venv/bin/python -m openplotter.batch examples/batch.json --fault jam --sheet 2
```

The first run should confirm three sheets. The next two deliberately stop with one confirmed sheet. Exit status 0 means simulated completion, 1 means a hold and 2 means bad input.

## Queue different drawings or copies

Edit [batch.json](../examples/batch.json). Its first job makes two fitted copies of stroke group 1. Its second job draws that group at the original size. Substitute a different SVG in either entry to mix drawings.

- Set `dry_seconds` to a non-negative time. The example uses 15 seconds as a trial value. Test for transfer with the actual ink and paper before choosing a delay.
- Each job needs an `svg` path relative to the manifest. Optional fields are `copies` (default 1), `actual_size` (default false), and `layer` (a stroke group starting at 1). Specify a layer when a drawing uses several stroke colours.
- Every drawing passes through the same path preparation and bounds checks as the [plot command](README.md) before the first simulated pickup. All selected groups must use one stroke colour. A colour change requires a separate batch.
- `--stock` and `--space` specify available sheets and remaining output places. Both default to the ten-sheet design target. These are simulated counts.

## Sheet sequence and faults

1. Check the path is clear, paper is available, the tray has space and its supports are closed.
2. Confirm exactly one pickup and correct registration. Keep the supports closed during reversals so the sheet stays above the finished stack.
3. Wait for the plot to finish, the pen to lift and park, and the controller to become idle. Allow the full drying delay.
4. Require the exit sensor to become occupied and then clear. This prevents an initially clear sensor from being mistaken for completed ejection.
5. Open the supports, confirm the stack has settled and close the supports again. Only then count the sheet and allow another pickup.

Use `--fault` with `failed-pickup`, `double-feed`, `skew`, `jam`, `timeout` or `stuck-support`. The sheet number defaults to 1. Out-of-order confirmations, early drying completion and timeouts also latch a hold. Virtual time uses the plot estimate, specified drying delay and one second per other phase. Events more than twice their estimated phase duration plus ten seconds late relative to phase start trigger a simulated timeout. These timings are placeholders for measured transport delays.

There is no automatic retry. The in-memory coordinator's retry test requires explicit confirmation that the suspect sheet is removed, the path is clear, the pen is raised and the machine has been homed. It starts that sheet again at inspection. A new CLI invocation always starts from the beginning. After a failure, check the output stack before preparing a queue of outstanding sheets, especially if the supports failed after the drop.

Physical automation needs independent evidence for the confirmations above, including double-feed detection, support position, a clear exit and successful stacking. The current registration sensor alone cannot provide this evidence. Never use the virtual clock to trigger a feeder.
