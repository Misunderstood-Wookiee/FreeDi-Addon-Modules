# Adaptive Line Purge

Source file: `Adapative Line Purge/adaptive_line_purge.module.cfg`

Module version: `1.4.1`

Download: [adaptive_line_purge.module.cfg](../../../Modules/Adapative%20Line%20Purge/adaptive_line_purge.module.cfg)

## Quick Navigation

- [Macro](#macro)
- [Purpose](#purpose)
- [Parameters](#parameters)
- [Behavior Summary](#behavior-summary)
- [Typical Usage](#typical-usage)
- [Notes](#notes)

## Macro

- `LINE_PURGE`

## Purpose

Places a straight or zig-zag purge line near the print area using `exclude_object` polygons when available. It saves and restores G-code settings, not the previous toolhead position.

> [!WARNING]
> Home the printer and heat the nozzle before running this macro. Check the purge path, height, and travel clearance for your printer. The macro uses configured XY travel limits, which may not match the physical bed and do not guarantee clearance from the print or other obstacles.

## Parameters

Edit these `variable_*` entries in the module; they are not per-run `LINE_PURGE` parameters.

- `variable_purge_height`: Purge height in mm. Default: `0.8`.
- `variable_tip_distance`: Filament tip move in mm before purging. Default: `-4.0`.
- `variable_purge_margin`: Margin in mm from the print area used for placement. Default: `15`.
- `variable_purge_amount`: Requested purge length and nominal filament amount in mm. The available line may be shorter; zig-zag extrusion is calculated per segment. Default: `50`.
- `variable_flow_rate`: Requested flow in mm3/s, used to calculate move speed. Default: `15`.
- `variable_purge_pattern`: `'straight'` or `'zigzag'`. Default: `'straight'`.
- `variable_purge_wave_amplitude`: Maximum sideways offset in mm for zig-zag. Default: `0.6`; the offset is limited by XY travel bounds.
- `variable_purge_wave_spacing`: Zig-zag spacing setting in mm. Default: `1.0`; the macro uses at least `0.25` and at least six segments.
- `variable_fallback_retract_dist`: Manual retract distance in mm when firmware retraction is unavailable. Default `-1` uses 1.25 times the nozzle diameter. Values above `1.2` use `0.5` mm instead, with a warning.
- `variable_verbose_enable`: Set to `1` for extra status messages. Default: `0`.

Example presets:
- Visible zig-zag: `variable_purge_wave_amplitude: 3.0` and `variable_purge_wave_spacing: 1.0`
- Prusa Core One style: `variable_purge_wave_amplitude: 0.6` and `variable_purge_wave_spacing: 0.5`

## Behavior Summary

1. Uses `exclude_object` polygons when available; otherwise places the line near the coordinate origin, subject to XY travel limits.
2. Chooses a direction and limits XY purge, zig-zag, and string-breaking positions to configured travel bounds.
3. Skips with a message if the calculated line has no length or `max_extrude_cross_section` is below `5`.
4. Uses firmware retraction (`G10`) if configured; otherwise uses a manual retract. The macro saves and restores G-code state around the purge.

## Typical Usage

```gcode
LINE_PURGE
```

## Notes

- Best results require slicer output with `exclude_object` data enabled.
- If no objects are present, check the fallback location before use; it may be on the print area.
- Set `variable_purge_pattern: "zigzag"` for a wave-like path.
- This macro is blocking while purge moves and extrusion are running.
