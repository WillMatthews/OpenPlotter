# FluidNC commissioning profile

For the FEETECH FS90, check [horn direction and pulse endpoints](../docs/pen-drive.md) before commissioning. The trial uses reversed endpoints.

Use the [Y tracking routine](../docs/bench.md) first on a configured Y test controller. [config.yaml](config.yaml) is for the **assembled XYZ prototype** with an MKS DLC32 V2.1, standalone 16× drivers and servo. Other board revisions need their own pin map. This profile has not been loaded on hardware. Values are deliberately slow. No automatic feed or eject.

## Connections

| Function | Controller connection | Destination |
|---|---|---|
| Power | DC input via switch and fuse | External regulated DC brick rated for the actual board and drivers |
| Motors | X and Y motor headers | Each motor's two winding pairs, verified against motor and board drawings |
| X direction and step | I2SO.2 and I2SO.1 | X socket |
| Y direction and step | I2SO.6 inverted and I2SO.5 | Y socket |
| Shared disable | I2SO.0 | Both drivers |
| Home | X limit GPIO36 active low | [Normally open switch](../cad/hand_home/) to ground, verify external 3.3 V pull-up |
| Pen | GPIO32 PWM signal | Servo signal only, verify header conditioning and logic levels |
| Servo power | Separate regulated 5 V buck | Servo supply and common signal ground |
| Storage | GPIO12/13/14 and CS15 | Onboard SD |
| Edge sensor | Unassigned | Characterise on bench before connecting conditioned logic |
| Load, Pause, Pen and indicator | Unassigned | Faceplate placeholders |

Use a common ground between the controller, buck and servo. Do not connect a supply rail to a GPIO. Confirm GPIO32 is accessible as logic PWM independently of peripheral enable. Do not power a servo from a switched accessory connector. Select current, jumper settings, wire and fuse ratings using the actual motor, driver, supply and board documentation. Keep power disconnected when changing wiring or plugging motors. Check driver orientation and do not rely on silent-driver UART setup. This profile uses step/direction only.

## Commissioning order

1. Confirm the board revision, pin markings, driver settings and motor rotation with the drive mechanically decoupled. Install FluidNC following its [project instructions](https://github.com/bdring/FluidNC). Back up existing settings before installing the profile. Check the boot log for configuration errors. Enable the local Telnet service on port 23 only on a trusted network and select machine position status reports.
2. Leave the pen out and disconnect the servo linkage. Confirm that operating the X switch changes the X limit report. Check Z4 and Z0 with the horn unloaded. Set the horn so Z4 lifts, then adjust the pulse endpoints in small steps to prevent binding. At rest the drivers stay enabled. Verify temperature and holding force on the bench.
3. Confirm X homes left and pulls away 2 mm. Use the [two removable registration keys](../cad/square/) or a measured mark for the sheet's rear edge at Y +198 in the cabinet, after checking the proposed pen line at Y −9. Remove the stop. Run `$H` only with a registered sheet or on an empty rig. It assigns Y0 wherever the sheet is, raises Z and homes X. Query `?` and require Idle and MPos 2,0,4 before sending. If the installed version handles homing differently, stop and check the reported coordinates.
4. With no pen fitted, test small moves first. Positive Y moves the sheet towards the front. If wrong, correct the direction setting and re-home. Check clearances with a paper template at all four corners. Do not assume the wide M1 pinch wheels clear a full plot. For the original M1 centre-line tracking trial the datum is 202.5 instead of 198.
5. Test one colour with a sacrificial page. Inspect actual endpoints, then calibrate. Speeds above 40 mm/s require a new validated controller setting. Eject by parking with the pen up, lifting both arms and withdrawing the sheet manually.

Reference inputs are the upstream [V2.1 stepper map](https://github.com/bdring/fluidnc-config-files/blob/f792c68d02f592115bdb48f678338535c27b6c48/official/MKS_DLC32_21_XYZ.yaml), [RC servo implementation](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Motors/RcServo.cpp) and [homing cycles](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Homing.h). Check the installed firmware revision against them.

## Bare Y drive

For M1 use [bench.yaml](bench.yaml) on the same board with only the Y socket populated. It assumes 3:1, 16× and 16.6 mm effective diameter. For 1:1 change the Y calibration to 61.361. Use only the [shuttle files](../docs/bench.md). There is no automatic reference move. Set up an empty rig first, power up stationary and use `?` to verify Idle and machine Y0. Manually align the paper before a run. Do not use `$H` on this profile. If the origin is uncertain after a fault, stop, remove the sheet, restart and verify the reference before continuing. The 2400 mm/min cap limits testing to 40 mm/s until deliberately tuned.

## Repeat the schema checks

With an upstream FluidNC checkout at revision `166deb85f01554be0a7fe7994489117870aaa2e3` in `../FluidNC`, run from the OpenPlotter root

```sh
python3 ../FluidNC/tools/validate_fluidnc_config.py --no-auto-install --json firmware/bench.yaml
python3 ../FluidNC/tools/validate_fluidnc_config.py --no-auto-install --json firmware/config.yaml
```

Both profiles passed this schema check. It cannot test GPIO wiring, motor direction, the installed firmware parser or the mechanics.

The pinned source uses `$10=1` for MPos status. On this revision [Axis.cpp](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Axis.cpp) may log a missing Y switch because it checks direction even for cycle −1. Y uses a manual datum. Investigate any other switch or configuration warning. On the assembled profile use the full `$H` procedure, not an isolated `$HY`. The cycle −1 single-axis code returns early in [Homing.cpp](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Machine/Homing.cpp).
