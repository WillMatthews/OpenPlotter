# Prepare an A4 batch

[Check the magazine by hand](commission/) · [Dry test forms](commission/form.pdf)

[Ink, transfer and delay trial for a ten-page batch](ink/)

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

## Replay CAD transport with the actual drawings

Generate a [transport report](../docs/transport.md) with the same sheet count and drying delay as the queue. Run each step from the repository root. The host reads JSON, so the CAD dependencies can stay in their own environment.

```sh
.cad-env/bin/python cad/transport.py --sheets 3 --dry-s 15 > /tmp/transport.json
.venv/bin/python -m openplotter.replay examples/batch.json /tmp/transport.json
.venv/bin/python -m openplotter.replay examples/batch.json /tmp/transport.json --stream-fault disconnect --fault-sheet 2 --fault-at 5
```

The first replay should finish three sheets in about 318 simulated seconds. The second should hold on page two with one confirmed sheet. Replay prints a JSON timeline of coordinator confirmations and exits with 0 on success, 1 on hold and 2 for invalid input. To try a transport failure, add `--fault no-drop --fault-sheet 2` to the CAD command. That command writes a partial report and exits with 1. Replay it without a stream fault.

Every sheet starts with path clearance and a closed-support confirmation. The bridge checks intermediate CAD events in order, including the single-sheet check, transfer release, exit engagement and both roller releases. After registration it checks every shuttle reversal and return for transport failures. On a successful shuttle it substitutes the [virtual controller](../docs/virtual.md) time for the drawing in place of the shuttle time. The real host sender runs only against an in-memory link, beginning and ending at Idle and machine position 2,0,4. An interrupted stream blocks drying and ejection. A completed stream still needs the full drying delay, an occupied then clear exit, a confirmed drop and closed supports.

The drawing controls plot time. The CAD shuttle still determines simulated slip and tracking. The two models do not measure the slip caused by that particular drawing. Event times in the replay are cumulative and can differ from the original CAD clock. The coordinator's existing phase deadlines apply, so a deliberately slow transport can time out even if CAD alone would finish. Very old reports missing the initial support check will hold. Generate a fresh report with the current version.

### Recovery and integration tests

In Python, `openplotter.replay.replay(queue, report)` returns a coordinator with `timeline`, `elapsed`, `completed`, `phase` and `fault`. Optional `stock` and `space` limit the available inputs and tray positions. After a hold, `play()` refuses further events. Reconcile the last confirmed sheet and remove any unconfirmed output, even if the last event was a successful drop. Empty the tray to match the next CAD run's initial stack height. Use the four explicit `retry()` checks described above. Pass a new transport report to `play(report)` for **only the remaining sheets**, with CAD numbering restarted at one. The combined timeline retains original page numbers, including the repeated inspection of the failed sheet. Recovery is in memory only. Starting the CLI again replays the entire manifest.

The host tests include single-sheet and ten-sheet cases, missing transitions, timeouts, stream failures and restart checks. To also exercise all 17 CAD fault injections, run the same tests in a Python environment with both the host and CAD requirements installed. For example, on a POSIX system with both virtual environments using the same Python version, run

```sh
HOST_PACKAGES=$(.venv/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
PYTHONPATH="host:cad:$HOST_PACKAGES" .cad-env/bin/python -m unittest discover -s host/tests -p test_replay.py
```

## Fabric receiver

![Lined receiver and suspension rods](../docs/fabric-detail.png)

Use `python -m openplotter.batch examples/batch.json --receiver pocket` for the host-only rehearsal. The hardware confirmations then require an attached pocket with clear stack space, a complete drop pulse, independent seating and the receiver ready again. A closed-wing message cannot substitute for any of them. Try `--fault no-seat --sheet 2`.

For [CAD transport replay](../docs/transport.md#fabric-pocket-mode), the convenience function reads the receiver name from the report. Construct a persistent `Replay(queue, receiver="pocket")` for retries. A conflicting report is rejected. No live batch wiring or automatic recovery is enabled.
