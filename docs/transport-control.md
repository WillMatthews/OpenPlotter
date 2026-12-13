# Bench model for the top feeder, hanging pocket and wing tray

[Check measured edge offsets before trusting the timing window](edge-light.md) · [Replay Pico scans and fault examples](../firmware/transport_replay/)

![Magnetic shaft sensor and its matching magnet carrier](hardware/feedback.jpg)

The [transport controller](../firmware/transport_control.py) runs one sheet at a time from sensor samples. It proposes a variant using the [common grip cam](release.md). Its interface contains no board imports, pin setup, communications or output drivers. **Keep the mechanism disconnected.** An empty set of requests cannot physically stop motors or keep a wing supported. There is no automatic startup, homing or retry.

## Reproduce a trial

Run from the repository root. The first test needs only Python. Install the [host](../host/README.md) for the other commands.

```sh
python3 -m unittest discover -s tests -p test_transport_control.py
.venv/bin/python -m unittest sim.test_feeder_trial
.venv/bin/python -m sim.feeder_trial examples/batch.json
.venv/bin/python -m sim.feeder_trial examples/batch.json --fault jam --sheet 2
.venv/bin/python -m sim.feeder_trial examples/batch.json --receiver pocket
.venv/bin/python -m sim.feeder_trial examples/batch.json --receiver pocket --fault no-seat --sheet 2
```

The example confirmed three sheets in **388.302 simulated seconds with the pocket** and **391.302 with the default folding wings**. The jam and missing-seat trials exit with 1 after one confirmed sheet. For the wings, try `double-feed`, `skew`, `grip`, `heartbeat`, `jam`, `stuck-wing` or `no-drop`. The unit tests also suppress individual switches, stall each motor, introduce contradictory contacts, lose a scan, send stale host responses and verify reset gates.

The [synthetic bench](../sim/feeder_trial.py) models switches, pulse counts, beam occupancy and host replies at 2 ms intervals. A dry run through the [virtual controller](virtual.md) supplies plot time. The bench forwards 11 confirmations per sheet to the existing [batch coordinator](../host/BATCH.md). It extends the estimate for the register phase to 25 s, allowing a 60 s outer timeout for transfer and X homing. Individual controller deadlines still apply. Only the simulated host starts subsequent sheets. The core disarms after every sheet.

This test uses the transfer roller to place paper through **open** grit arms. The [CAD transport model](transport.md) uses synchronised drives with the grit already engaged. Its slip and grip predictions do not validate this alternative. Compare the two handoffs with sacrificial sheets before choosing a drive arrangement.

## Hanging pocket

Choose the [fixed receiver](basket.md) explicitly with `Transport(receiver="pocket")`, `Bench(receiver="pocket")` or `rehearse(queue, receiver="pocket")`. Use the same receiver for the host and the controller. A mode change needs a new instance with fresh feedback. The default remains `wings`. Pocket trials have no wing requests, wing contacts or open and close moves.

| Pocket confirmation | Required evidence |
| --- | --- |
| `pocket_fitted_stack_clear` | At startup and before picking, verify the receiver is latched, the stack leaves room and the transit and seating signals are inactive. Require the separate host space check too. |
| `drop_seen_clear` | After runout, verify the lower exit contact has released. Capture a fresh blocked then clear drop beam even if the upper shaft is still rising. Acknowledge only after the lift has been commanded for at least 600 ms and its upper contact is stable. |
| `sheet_seated` | Require a separate fresh seating pulse after the beam has cleared. Require the pulse to end. Wait at least 500 ms from both the end of this pulse and the drop confirmation, with the path clear. |
| `pocket_ready` | Verify the grit grips have returned, Idle at park, the complete rest frame and clear receiver. Only now count the sheet. |

The pocket uses `POCKET_SWITCHES` in place of `SWITCHES`. Four wing contacts disappear. `pocket_fitted` and `stack_clear` are independent permissive inputs. Both must remain true throughout the cycle, including the drop. A stack detector must distinguish earlier pages intruding into the working space from the new page in transit. Do not use an unqualified copy of the drop signal. The separate `seat` signal must report a newly seated page even on top of nine others. A switch kept down by the previous sheet is unsuitable. Neither a pulse generated from elapsed time nor a repeated old measurement provides evidence of seating.

The proposed drop beam is at Z −166 mm. From the paper plane at 54.3, 210 mm of unreleased sheet plus 4 mm reach allowance leaves 6.3 mm to this beam. A seated stack reaching Z −172 leaves 6 mm on the other side. Check beam diameter, placement error, curl, sag and corner hangups at both limits. During the synthetic lift the lower switch releases at 24 ms, the beam is blocked from 120 to 220 ms and the seat pulse lasts from 246 to 270 ms. These are injected samples for exercising event order. Physical times are unknown.

Each positive or cleared pulse needs 4 ms of stability. Allow at least another scan for timing uncertainty. Missing drop and missing clearance each have a 1,000 ms wait after entering their respective states. The 1,000 ms settle budget includes the final 500 ms dwell. Verify the seating signal can rearm within the first 500 ms of that budget. Out-of-order evidence, a second confirmed passage, receiver removal or loss of stack clearance latches a hold. No count, automatic retry or further pickup follows a hold. The reset procedure below applies to both receivers.

Try `missing-pocket`, `hung-page`, `early-drop`, `no-drop`, `stuck-drop`, `early-seat`, `no-seat`, `stuck-seat` or `second-drop` with `--receiver pocket`. Feed, skew, grip, heartbeat and exit-jam injections apply to both. Keep automation disabled until independent sensors, the actual timing and the physical cutoff have been demonstrated on the bench.

## Common sequence with folding wings

All times below are trial values. The deadlines in `DEADLINES` apply separately to each step. No timeout counts as successful motion.

| Stage | Request and evidence |
| --- | --- |
| Inspect | Fresh heartbeat and a steady rest frame. Confirm paper available, empty path and tray space. Ask the main axis controller to centre X with the pen raised. Confirm closed wings, both lifts up and both grit wheels down. |
| Release and pick | Open both grit arms and verify both upper contacts. For the pocket, verify both cam locks independently. Request forward motion from the picker and separator at a nominal 20 mm/s. Require the index to leave home, paper to reach the pad, and the index to return within 12 of 256 counts of one turn. Stop the picker. |
| Separate and transfer | Require a stable single-sheet classification, then a fresh transfer-entry indication. Start the transfer drive and lower its roller. Confirm down before losing the paper at the pad. Stop the separator on pad clearance. |
| Align | Detect the first registration beam, then require both. At 20 mm/s the 8 ms acceptance window plus 2 ms scan uncertainty corresponds to 0.20 mm across the proposed 240 mm span. Advance from the first confirmed edge by 89/256 turn of a nominal 20 mm roller, about 21.84 mm. The balance to 22 mm is a trial allowance for sensor and stopping delay. |
| Grip and establish origin | Stop the transfer drive. Confirm both grip arms down and both pocket cam locks released before raising the transfer roller. Only then request a fresh datum and raised pen. The host model allows 16.5 s for the return from centre and homing. No X motion is requested with either arm lifted. |
| Plot and dry | Issue a single plot ticket. Monitor transfer release, both grips, closed wings, stationary auxiliary shafts and heartbeat. Ignore exit crossings during plotting. Require Idle at park with the pen raised, both registration beams occupied and exit clear. Enforce the manifest's full drying interval. |
| Eject | Rearm the exit detector. Ask for centred X and Y195 with the pen up. Require fresh occupancy, both registration beams clear and a fresh main-axis reply. Lower the exit rollers and confirm down before lifting both grit arms. |
| Clear and release | Start the exit drive only after both arms are up and the pocket cam locks are confirmed. Wait for the exit beam to clear, then count 28/256 turn on the 16 mm exit tyre, about 5.50 mm. Stop and raise the shaft. Encoder motion alone cannot prove that the paper moved. |
| Stack | Confirm the exit lift is up before opening both wings. Require both open contacts, then a blocked and cleared drop beam. Wait 500 ms for settling, close both wings and verify both closed contacts. A transit pulse and delay are only a proxy for a flat stack. |
| Count | Confirm both grips down, then request return to the empty-machine park position. Count the sheet only after the host confirms Idle and the path is clear. Disarm. |

Minimum travel budgets are 500 ms for the relay lift, 600 ms for the exit lift and 1,000 ms for the grip cam. Their deadlines are 1,100, 1,200 and 1,800 ms respectively. Each needs both time and feedback. Measure full loaded travel and holding torque on the actual hardware. The [actuator stand study](actuators.md) considers an external 4∶1 drive. The slow exit case misses its deadline.

## Controller contract

- Provide `tick(now, frame, heartbeat, reply=None)` every 1–2 ms. Use strictly increasing integer milliseconds. A future adapter must unwrap the local clock and pulse counters across rollover. The heartbeat is a monotonically increasing sequence number from the supervising host. Repeated copies do not extend the 250 ms lease. The example issues a new number every 100 ms. A late scan or lost heartbeat latches a hold while active.
- Supply every boolean named in the selected profile’s `unit.switches`, every integer in `COUNTERS` and `thickness` on every scan. Normalise true to active for position switches and blocked for beams. The three `*_ok` inputs must be true. Thickness 0 means clear and 1 means a single sheet. Doubles, ambiguous values and missing data inhibit the cycle. A real adapter must turn an acquisition failure into a fault immediately. Repeating a stale sensor frame could conceal a jam.
- Positive confirmations need 4 ms of stability. Contradictory contacts, loss of required holding feedback and drive or stop faults act on the first sample. The velocity check compares 200 ms windows with nominal counts at 20 mm/s, with a provisional ±30% band. This detects a gross stall or overspeed. It provides no closed-loop speed control.
- After stable scans, call `start(now, path_clear=True, tray_free=True, dry_ms=..., plot_ms=...)` only on explicit authority. `intents()` returns a tuple of forward drives and the requested mechanism positions in a dictionary. Read it after each tick. Boot, preparation, hold and completion return an empty dictionary. The host-facing `request` is a numbered ticket and action. Acknowledge it once with the matching ticket and response from `REPLIES`. The plot deadline is twice the supplied estimate plus 10 s. A mismatched ticket or negative response holds the sheet. Tickets persist across manual reset, but a power cycle requires a new communications session and reconciliation.
- Record the first `fault`. A hold clears every request and never commands a recovery move. Inspect the last good sheet, remove any suspect output, and restore a clear mechanism with fresh samples and heartbeat. The in-memory `reset` requires explicit path-clear, raised-pen, homed and suspect-sheet-removed checks. It returns to disarmed. Start the unconfirmed page from inspection. Never resume a partial plot.

## Pico W pin and parts check

The [allocation](../firmware/transport_io.py) uses all 26 exposed GPIOs in the pulse-input variant plus 14 inputs on a proposed [TCA9535](https://www.ti.com/product/TCA9535). GPIO numbers below follow the [Pico W pinout](https://pip-assets.raspberrypi.com/categories/686-raspberry-pi-pico-w/documents/RP-008312-DS-2-pico-w-datasheet.pdf#page=5). The [RP2040 peripheral table](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf) places motor PWM on slices 0–3 and servo signals on 4–6. Outputs sharing a slice need compatible frequencies.

| Reservation | Purpose |
| --- | --- |
| GP0, 2, 4, 6 | Forward-only picker, separator, relay and exit PWM. Each bridge's second input must remain inactive. No reversing or controlled braking is assumed. |
| GP1, 3, 5, 7 | Respective shaft pulse inputs, 256 counts per output turn. These four pins become available with the I²C angle option. |
| GP8–12 | Transfer lift, exit lift, left wing, right wing and optional high-torque cam interface. |
| GP13–15 | Common bridge sleep control and one fault input per board. The [DRV8833 breakout](https://learn.adafruit.com/adafruit-drv8833-dc-stepper-motor-driver-breakout-board/pinouts) has active-low sleep and open-drain fault signalling. Reserve an independent means to inhibit the drives. |
| GP16–19, GP22 | Left and right registration beams, exit and drop beams, picker index. |
| GP20–21 | I²C0 for input expansion and optional angle sensors. Allow a separate host link over USB. No host protocol or watchdog hardware is supplied. |
| GP26–28 | ADC0 conditioned thickness signal, separator presence and relay-entry presence. |
| Expander ports 0 and 1 | Stock, upper and lower contacts on both lifts, both ends of each wing, up and down for each grit arm, and stop-chain status. Two spare inputs. Stop status is diagnostic. A physical stop must work independently of this bus. |

For the pocket, `POCKET_GPIO` retains GP19 for drop, assigns GP10 to the seating pulse and leaves GP11 spare. `POCKET_EXPANDER` reuses P0.5 and P0.6 for pocket fit and stack clearance. P1.0 and P1.1 read the left and right cam locks through J11, giving 14 occupied inputs. The [arm and cam trial](../electronics/limits/) reproduces premature pickup with arm switches alone. The pocket model requires stable independent lock signals before pickup and outfeed. A single lost signal during travel requests a hold. The wing study still lacks this check. A future seat measurement adapter would have to produce the same fresh pulse without blocking the 2 ms scan. Sensor choice, cost and signal conditioning are open. The [auxiliary power screen](aux-power.md) still models the wing hardware.

The [batch worksheet](batch-bom.csv) allows one Pico W, two dual bridges, four gearmotors, four small servos, five beam pairs, seven switches, a thickness experiment and £8 for input expansion and passives. The five beams cover stock, two registration spots, exit and drop. The seven switches cover index, two raised positions and four wing endpoints. **This controller asks for extra parts.**

- Two more sheet detectors at the listed £2.60 rate and six additional contacts at £1.70 add **£15.40** as placeholders. The separator and relay sites still need a viable optical or mechanical layout. The additional contacts cover the lowered positions and both ends of each grit arm.
- The hand cam adds [£6–10 of hardware](release.md), bringing the known incremental allowance to **£21.40–25.40** before the cam actuator, coupling, shaft feedback, independent stop, actuator isolation, conditioning, power sizing and any expansion overrun. The £8 allowance has not been verified against a complete circuit.
- Use one feedback approach. The pulse variant requires an independent encoder on every shaft. The [magnetic alternative](feedback.md) shares I²C. In that case instantiate `Transport(4096)` and one `AngleCounter(sign)` per shaft. The converter checks [AS5600 status and raw angle](https://www.mouser.com/pdfdocs/AMS_AS5600_Datasheet_EN.PDF#page=18), unwraps 12-bit samples and rejects implausible jumps and reversal beyond eight raw units. Forward direction must be measured. Use the unscaled counter values for 1,424-count registration and 448-count exit travel. This improves quantisation but cannot fix roller slip or magnet alignment. A conversion error must latch a hold.

## Before any board port

1. Capture signal levels and settling, including an empty path, one and two sheets, different lighting and unplugged sensors. Verify the blind spots at the pad and loaded tray. Require a distinct drop pulse long enough to debounce.
2. Measure loaded shaft speed, braking distance, coast after index, detector latency and handoff timing. Check both contact margins while varying supply voltage and stock. Validate the 0.5 mm registration target on paper. Runout and post-stop count tolerances are provisional.
3. Prove each actuator can complete the throw under load. Test closed-loop force, end stops, jam behaviour, supply transients, loss of power and a mechanically supported resting state. A stopped interpreter cannot issue a software hold. Require independent inhibition and a watchdog, including a way to stop the main axes if the feeder loses contact with the host.
4. Measure worst-case scan time including all bus transactions, debouncing, communications and garbage collection. Verify counter direction and wraparound on captured samples. Use hardware timestamping or a faster isolated acquisition loop if the 2 ms deadline cannot be guaranteed.
5. Repeat the [feeder](feeder.md) and [tray](tray.md) bench trials, including full stacks and intentional interruptions, before considering automated operation.

The pure core completed a synthetic sheet in each receiver mode on the standard Unix port of MicroPython 1.26.1 with a 128 KiB heap. This checks interpreter compatibility only. With that executable available as `micropython`, the optional test is

```sh
MICROPYPATH=.:sim micropython -X heapsize=128K -c "from feeder_trial import Bench; b=Bench(receiver='pocket'); b.start(); b.until('disarmed'); print(b.unit.completed)"
```
