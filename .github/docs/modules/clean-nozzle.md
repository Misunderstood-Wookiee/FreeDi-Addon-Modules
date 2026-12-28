# Clean Nozzle

Source file: `X-Series 3/clean_nozzle.cfg`

Module version: `1.6.1`

Download: [clean_nozzle.cfg](../../../Modules/X-Series%203/clean_nozzle.cfg)

## Quick Navigation

- [Macro](#macro)
- [Purpose](#purpose)
- [Brush Setup](#brush-setup)
- [Parameters](#parameters)
- [Behavior Summary](#behavior-summary)
- [Wipe Patterns](#wipe-patterns)
- [Typical Usage](#typical-usage)
- [Recommended PRINT_START Parameters](#recommended-print_start-parameters)
- [Notes](#notes)

## Macro

- `CLEAN_NOZZLE`

## Purpose

Wipes the nozzle along a configured brush path. If the brush setup is confirmed, the macro homes if needed, heats a cold nozzle, and optionally turns off the heater or homes again after wiping.

This script is intended for general Klipper machines that do not have any specific nozzle cleaning routine requirements, and it is also suitable for DIY nozzle installations on X-Series 3, Plus 3, Max 3, and X-Smart 3 printers. It is not intended for use with Q1-Pro, Plus 4, or machines that already use purge chute routines.

## Brush Setup

Wiping is disabled by default. The example coordinates are not safe for every printer.

1. Place the brush off the print bed and within the printer's travel limits.
2. Set the start and end position variables and `variable_safe_travel_z` for your setup. Check that homing, the approach, and the full wipe path clear the bed, brush mount, and other parts. For zigzag or random, also set the usable brush width.
3. Only after verifying the setup, set `variable_brush_configured: 1` in the module.

The macro cannot detect the bed or nearby obstacles; travel limits alone do not prove the path is safe. Set `variable_brush_configured` back to `0` and recheck the setup whenever the brush, printer geometry, or wipe settings change.

> [!WARNING]
> Updating the module resets this confirmation to `0` if you replace your edited configuration. `CLEAN_NOZZLE` will report that the wipe was skipped, and print start can continue without wiping.

## Parameters

### Configuration variables

Edit these `variable_*` entries in the module; they are not per-run `CLEAN_NOZZLE` parameters.

| Variable | Default | Description |
|---|---:|---|
| `variable_brush_configured` | `0` | Set to `1` after checking the brush setup and travel path |
| `variable_begin_x/y/z` | `-6.50`, `199.0`, `1.0` | Brush start position in mm |
| `variable_end_x/y/z` | `-6.50`, `150`, `1.0` | Brush end position in mm |
| `variable_passes` | `4` | Wipe passes; must be at least `1` |
| `variable_wipe_pattern` | `straight` | `straight`, `zigzag`, or `random` |
| `variable_brush_width` | `0.0` mm | Usable width; required for zigzag and random patterns |
| `variable_zigzag_segments` | `8` | Zigzag segments, from `2` to `100` |
| `variable_wipe_temp` | `180` °C | Heating target when the nozzle is below the minimum |
| `variable_min_wipe_temp` | `150` °C | Minimum temperature before wiping |
| `variable_cooling_temp` | `150` °C | Cooling target before homing; `0` disables cooling |
| `variable_safe_travel_z` | `30.0` mm | Height for travel over the brush |
| `variable_position_tolerance` | `0.5` mm | Allowed difference from the wipe start position |
| `variable_approach_speed` | `15000` mm/min | Approach speed |
| `variable_wipe_speed` | `10000` mm/min | Wipe speed |
| `variable_start_pause_ms` | `100` ms | Pause at the brush before wiping |
| `variable_wipe_pause_ms` | `30` ms | Pause between wipe strokes |
| `variable_powerdown_after_wipe` | `1` | Turn off the nozzle heater after wiping |
| `variable_home_after_wipe` | `1` | Re-home after wiping |

### Per-run parameters

These can be supplied with `CLEAN_NOZZLE` without editing the module:

| Parameter | Type | Description |
|---|---|---|
| `LABEL` | String | Adds caller context to the wipe status message |
| `WIPE_TEMP` | Integer | Per-run wipe temperature override; must meet `variable_min_wipe_temp` |
| `HOME_AFTER_WIPE` | `0` or `1` | Per-run override for post-wipe homing |
| `POWERDOWN_AFTER_WIPE` | `0` or `1` | Per-run override for post-wipe heater shutdown |

## Behavior Summary

1. If brush setup is unconfirmed, reports that wiping was skipped and returns without moving or heating. Otherwise, validates the wipe settings, including that `begin_z`/`end_z` do not exceed `safe_travel_z`.
2. Homes the printer if the axes are not already homed, then confirms `homed_axes` actually reports `xyz` before continuing.
3. If the nozzle is below `variable_min_wipe_temp`, heats it to the configured wipe temperature and checks the minimum temperature was reached.
4. Moves the toolhead to the configured wipe start position, flushes the motion queue (`M400`), and checks Klipper's reported position against `position_tolerance` before performing the selected wipe pattern. All patterns finish at the begin point.
5. Optionally powers down the hotend after wiping when the printer is not actively printing or paused, using the per-run override when supplied.
6. If re-homing and cooling are enabled, no print is active or paused, and the nozzle is hotter than `variable_cooling_temp`, runs the part fan at 100% until the target is reached, then restores the previous fan speed. If `POWERDOWN_AFTER_WIPE` is `0`, the heater target is set to `variable_cooling_temp` so cooling can complete.
7. Re-homes after wiping when the printer is not actively printing or paused, using the per-run override when supplied, and re-confirms homing succeeded.
8. Restores the previous G-code state after the routine finishes.

When wiping is enabled, invalid settings and failed safety checks stop the macro with an error.

During a wipe, the printer display shows short `WIPE: ` status messages; the console shows more detail. A skipped wipe is reported in the console.

## Wipe Patterns

The begin/end XY coordinates define the centerline and the usable length of a rectangular brush area; `brush_width` is measured perpendicular to that line. Z is interpolated between `begin_z` and `end_z`. The straight pattern follows the centerline as before.

- **Zigzag:** travels from begin to end in the configured number of segments, alternating nearly to each side of the width, then retraces the path to begin.
- **Random:** for each pass, travels to a randomly selected start point and then to a randomly selected end point inside the area. Either point can be on the begin or end centerline endpoint. After all passes it returns to begin.

Zigzag and random require a positive width and distinct begin/end XY coordinates. Before any homing or movement, the macro validates the brush area's corners against the printer's XY limits and validates each generated point. After any homing and before the approach, it rejects X/Y shifts and Z shifts over 0.05 mm, such as shifts caused by `G92` or G-code offsets. It also checks the shifted brush and travel heights against Z travel limits. Optional patterns are limited to 2,000 generated moves per invocation.

> [!WARNING]
> The width constrains the commanded **nozzle center**, not the physical nozzle, brush mount, or other hardware. Set the begin/end points and width to a smaller, usable area that includes adequate clearance for the nozzle footprint and mount. A permitted Z shift changes the actual wipe height by up to 0.05 mm; verify the brush and approach are safe throughout that range. Travel-limit and reported-position checks cannot verify physical clearance or detect skipped steps. Check how bed mesh and other active motion transforms affect the actual wipe height.

For example, after measuring the usable area, edit the variables in the module:

```ini
variable_wipe_pattern: 'zigzag'
variable_brush_width: 5.0
variable_zigzag_segments: 8
```

The example width is illustrative; do not use it without measuring your setup. Use `'random'` instead of `'zigzag'` to select the random pattern.

## Typical Usage

```gcode
CLEAN_NOZZLE
```

With an additional label for startup or calibration context:

```gcode
CLEAN_NOZZLE LABEL="pre-calibration pass 1/2"
```

With a one-off temperature override, for example from Mainsail or Fluidd:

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

> [!WARNING]
> If `variable_brush_configured` is `0`, both wipes are skipped and print start continues. Confirm the brush setup before relying on either wipe.

```gcode
G28
CLEAN_NOZZLE LABEL="pre-probe" HOME_AFTER_WIPE=0
# Run Beacon/probe calibration and bed meshing.
M109 S{hotend_target_temp}
CLEAN_NOZZLE LABEL="pre-purge" HOME_AFTER_WIPE=0 POWERDOWN_AFTER_WIPE=0
# Run your purge macro.
```

When enabled, the first wipe helps clean the nozzle for subsequent measurements. A probe-backed `G28` may itself measure before the first wipe; account for that in the printer-specific homing flow. The second wipe helps remove ooze that may form during probing and heating. Ensure the brush material and mount are suitable for the print temperature.

## Notes

> [!WARNING]
> The wipe path coordinates are configured in the module file and should be adjusted for your printer geometry.

- During an active or paused print, the macro skips post-wipe powerdown and homing. If called, it can still heat and move the nozzle to wipe.
- Cooling before post-wipe homing only occurs when enabled and the nozzle is above `variable_cooling_temp`.
- The example coordinates are intended for an X-Series 3 workflow; verify and adjust them for your printer before use.
- For initial hardware testing, verify the full brush area and clearances, use a reduced wipe speed, and be ready to stop the printer. The macro can home, heat, and move to the configured wipe height.
