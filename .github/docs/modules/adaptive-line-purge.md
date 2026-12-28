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

Places a straight or zigzag purge line near the print area using `exclude_object` polygons when available. It saves and restores G-code settings, not the previous toolhead position.

> [!WARNING]
> Home the printer and heat the nozzle before running this macro. Check the purge path, height, and travel clearance for your printer. The macro uses configured XY travel limits, which may not match the physical bed and do not guarantee clearance from the print or other obstacles.

## Parameters

Edit these `variable_*` entries in the module; they are not per-run `LINE_PURGE` parameters.

| Variable | Default | Description |
|---|---:|---|
| `variable_purge_height` | `0.8` mm | Purge height |
| `variable_tip_distance` | `-4.0` mm | Filament tip move before purging |
| `variable_purge_margin` | `15` mm | Margin from the print area used for placement |
| `variable_purge_amount` | `50` mm | Requested purge length and nominal filament amount |
| `variable_flow_rate` | `15` mm³/s | Requested flow used to calculate move speed |
| `variable_purge_pattern` | `straight` | Purge style: `straight` or `zigzag` |
| `variable_purge_wave_amplitude` | `0.6` mm | Maximum sideways zigzag offset |
| `variable_purge_wave_spacing` | `1.0` mm | Distance between zigzag points |
| `variable_fallback_retract_dist` | `-1` | Manual retract when firmware retraction is unavailable |
| `variable_verbose_enable` | `0` | Set to `1` to emit extra status messages |

Example presets:
- Visible zigzag: `variable_purge_wave_amplitude: 3.0` and `variable_purge_wave_spacing: 1.0`
- Prusa Core One style: `variable_purge_wave_amplitude: 0.6` and `variable_purge_wave_spacing: 0.5`

## Behavior Summary

1. Uses `exclude_object` polygons when available; otherwise places the line near the coordinate origin, subject to XY travel limits.
2. Chooses a direction and limits XY purge, zigzag, and string-breaking positions to configured travel bounds.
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
