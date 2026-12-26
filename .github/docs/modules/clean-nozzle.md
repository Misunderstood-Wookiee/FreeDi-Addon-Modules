# Clean Nozzle

Source file: `X-Series 3/clean_nozzle.cfg`

Module version: `1.5.1`

Download: [clean_nozzle.cfg](../../../Modules/X-Series%203/clean_nozzle.cfg)

## Quick Navigation

- [Macro](#macro)
- [Purpose](#purpose)
- [Parameters](#parameters)
- [Behavior Summary](#behavior-summary)
- [Typical Usage](#typical-usage)
- [Recommended PRINT_START Parameters](#recommended-print_start-parameters)
- [Notes](#notes)

## Macro

- `CLEAN_NOZZLE`

## Purpose

Performs a nozzle wipe over a configured brush path. The macro homes the printer if needed, heats the hotend to a safe wipe temperature, moves over the brush, and then optionally powers down the hotend, cools it with the part fan, or homes again depending on print state.

This script is intended for general Klipper machines that do not have any specific nozzle cleaning routine requirements, and it is also suitable for DIY nozzle installations on X-Series 3, Plus 3, Max 3, and X-Smart 3 printers. It is not intended for use with Q1-Pro, Plus 4, or machines that already use purge chute routines.

## Parameters

The macro exposes a set of configurable variables in the source file:

- `passes=<int>`: Number of wipe passes. Default is `4`.
- `wipe_temp=<int>`: Hotend target temperature used before wiping. Default is `180`.
- `min_wipe_temp=<int>`: Minimum actual nozzle temperature required before wiping. Default is `150`.
- `cooling_temp=<int>`: After the wipe, the part fan cools a hotter nozzle down to this temperature before re-homing. Only runs when `home_after_wipe` is `1` and no print is active or paused. Set to `0` to disable. Default is `150`.
- `safe_travel_z=<float>`: Safe travel height before XY motion. Default is `20.0`. Must be greater than or equal to both `begin_z` and `end_z`.
- `position_tolerance=<float>`: How far, in mm, the toolhead's actual position is allowed to drift from the commanded wipe-start point before the macro treats it as a failed move (e.g. skipped steps or a stall) and aborts with an error instead of wiping in the wrong spot. Default is `0.5`.
- `approach_speed=<int>`: Speed for approach and reposition moves. Default is `15000`.
- `wipe_speed=<int>`: Speed for the actual wipe strokes. Default is `8000`.
- `start_pause_ms=<int>`: Pause after reaching the wipe start. Default is `50`.
- `wipe_pause_ms=<int>`: Pause between wipe strokes. Default is `10`.
- `powerdown_after_wipe=<int>`: Set to `1` to turn off the hotend after wiping when no print is active. Default is `1`.
- `home_after_wipe=<int>`: Set to `1` to home the printer after wiping when no print is active. Default is `1`.
- `LABEL=<string>`: Optional caller-provided context that extends the macro's `RESPOND` message. When supplied, the message becomes `CLEAN_NOZZLE: Wiping nozzle (<passes> passes) - <label>`.
- `WIPE_TEMP=<int>`: Optional per-run override of `wipe_temp`, useful for setting a one-off wipe temperature directly from the Mainsail/Fluidd macro panel without editing the config. Falls back to `variable_wipe_temp` when not supplied, and is validated against `min_wipe_temp` the same way.
- `HOME_AFTER_WIPE=<0|1>`: Optional per-run override of `home_after_wipe`. Set to `0` when the caller will handle homing after another operation.
- `POWERDOWN_AFTER_WIPE=<0|1>`: Optional per-run override of `powerdown_after_wipe`. Set to `0` when the caller needs to preserve the hotend target, including when no print is active.

## Behavior Summary

1. Validates the wipe configuration variables before moving, including that `begin_z`/`end_z` do not exceed `safe_travel_z`.
2. Homes the printer if the axes are not already homed, then confirms `homed_axes` actually reports `xyz` before continuing.
3. Heats the nozzle to the configured wipe temperature when needed, then confirms the extruder actually reached `min_wipe_temp` rather than assuming `M109` succeeded.
4. Moves the toolhead to the configured wipe start position, flushes the motion queue (`M400`), and confirms the toolhead is within `position_tolerance` of the expected coordinates before performing the swish path.
5. Optionally powers down the hotend after wiping when the printer is not actively printing or paused, using the per-run override when supplied.
6. Before re-homing, runs the part fan at 100% until the nozzle is at or below `cooling_temp`, then restores the previous fan speed. If the effective `POWERDOWN_AFTER_WIPE` setting is `0`, the heater target is set to `cooling_temp` so the cool-down can complete.
7. Re-homes after wiping when the printer is not actively printing or paused, using the per-run override when supplied, and re-confirms homing succeeded.
8. Restores the previous G-code state after the routine finishes.

Each verification step raises a descriptive error via `action_raise_error` instead of failing silently. Every error message states the likely cause and an actionable fix (e.g. which variable to adjust), and is visible in the console/log.

The `M117` display uses compact `WIPE: ` status messages; detailed messages remain in the console.

## Typical Usage

```gcode
CLEAN_NOZZLE
```

With an additional label for startup or calibration context:

```gcode
CLEAN_NOZZLE LABEL="pre-calibration pass 1/2"
```

With a one-off temperature override (e.g. run manually from Mainsail/Fluidd):

```gcode
CLEAN_NOZZLE WIPE_TEMP=200
```

For a caller-controlled pre-probe wipe that leaves homing to the caller:

```gcode
CLEAN_NOZZLE LABEL="pre-probe" HOME_AFTER_WIPE=0
```

For a pre-purge wipe that keeps the selected print temperature active:

```gcode
CLEAN_NOZZLE LABEL="pre-purge" HOME_AFTER_WIPE=0 POWERDOWN_AFTER_WIPE=0
```

The macro appends any supplied label to its wipe-start message so the console output clearly shows the caller context, for example:

```text
CLEAN_NOZZLE: Wiping nozzle (4 passes) - pre-calibration pass 1/2
```

## Recommended PRINT_START Parameters

This macro can be used both before probing and again immediately before the purge line. Home first when needed so the wipe path is safe, then use a typical startup pattern like:

```gcode
G28
CLEAN_NOZZLE LABEL="pre-probe" HOME_AFTER_WIPE=0
# Run Beacon/probe calibration and bed meshing.
M109 S{hotend_target_temp}
CLEAN_NOZZLE LABEL="pre-purge" HOME_AFTER_WIPE=0 POWERDOWN_AFTER_WIPE=0
# Run your purge macro.
```

The first wipe keeps the nozzle clean for subsequent measurements. A probe-backed `G28` may itself measure before the first wipe; account for that in the printer-specific homing flow. The second wipe removes ooze that may form during probing and heating; the following purge can clear any remaining wisps. Ensure the brush material and mount are suitable for the print temperature.

## Notes

> [!WARNING]
> The wipe path coordinates are configured in the module file and should be adjusted for your printer geometry.

- The macro is state-aware and avoids interfering with an active or paused print.
- The post-wipe cool-down keeps the nozzle at or below `cooling_temp` before `G28`.
- The default configuration is intended for the X-Series 3 workflow and should be verified with your own printer limits before use.
