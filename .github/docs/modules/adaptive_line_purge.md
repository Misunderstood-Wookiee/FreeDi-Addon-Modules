# Adaptive Line Purge

## Table of Contents

- [Workflow](#workflow)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Example `PRINT_START`](#example-print_start)
- [Troubleshooting](#troubleshooting)
- [Notes](#notes)

<details open>
<summary><strong>Module details</strong></summary>

| | |
|---|---|
| Macro | `LINE_PURGE` |
| Version | `1.4.1` |
| Source | [`adaptive_line_purge.module.cfg`](../../../modules/adaptive_line_purge/adaptive_line_purge.module.cfg) |

</details>

> [!NOTE]
> Places a purge line near the print area. It is safest when the slicer sends `exclude_object` data.

> [!WARNING]
> Home and heat the nozzle first. Verify the path, height, and clearance. Configured travel limits do not prove a physical path is clear.

## Workflow

```mermaid
flowchart TD
    A[Get printer limits] --> B{Max cross-section >= 5?}
    B -->|No| C[Skip purge]
    B -->|Yes| D{Object polygons found?}
    D -->|Yes| E[Place near print]
    D -->|No| F[Use fallback position]
    E --> G[Choose clear direction]
    F --> G
    G --> H{Line fits?}
    H -->|No| C
    H -->|Yes| I[Retract]
    I --> J[Purge]
    J --> K[Retract and move away]
```

## Quick Start

1. Enable `exclude_object` in the slicer.
2. Set the purge variables below.
3. Home and heat the nozzle.
4. Run `LINE_PURGE`.

```gcode
LINE_PURGE
```

## Configuration

Edit `variable_*` values in the module. These are not per-run parameters.

| Setting | Default | Use |
|---|---:|---|
| `purge_height` | `0.8` mm | Nozzle height |
| `tip_distance` | `-4.0` mm | Tip move before purge |
| `purge_margin` | `15` mm | Gap from print area |
| `purge_amount` | `50` mm | Purge length |
| `flow_rate` | `15` mm³/s | Purge flow |
| `purge_pattern` | `straight` | `straight` or `zigzag` |
| `purge_wave_amplitude` | `0.6` mm | Zigzag offset |
| `purge_wave_spacing` | `1.0` mm | Zigzag spacing |
| `fallback_retract_dist` | `-1` | `-1` scales to nozzle; or set fixed mm |
| `verbose_enable` | `0` | Extra messages |

<details>
<summary><strong>Zigzag presets</strong></summary>

| Style | Amplitude | Spacing |
|---|---:|---:|
| Visible | `3.0` mm | `1.0` mm |
| Core One | `0.6` mm | `0.5` mm |

</details>

## Example `PRINT_START`

Place this in your slicer start call after setting `MATERIAL`, `BED_TEMP`, and `EXTRUDER_TEMP`.

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature]
```

Example Klipper macro:

```gcode
[gcode_macro PRINT_START]
gcode:
    {% set bed = params.BED_TEMP|default(60)|float %}
    {% set extruder = params.EXTRUDER_TEMP|default(200)|float %}

    G28
    M140 S{bed}
    M190 S{bed}
    M104 S{extruder}
    M109 S{extruder}
    LINE_PURGE
```

> [!TIP]
> Use `EXCLUDE_OBJECT_DEFINE` or your slicer’s exclude-object output before the purge, if supported. Add the purge after nozzle heating and before the first print line.

## Troubleshooting

| Symptom | Check |
|---|---|
| Purge skipped | Extruder cross-section is below `5` |
| Line has no room | Increase usable bed area or reduce `purge_amount`/margin |
| Line hits print | Increase `purge_margin` |
| Line is too thin | Increase `purge_amount` or `flow_rate` |
| Nozzle hits bed | Increase `purge_height` |

## Notes

- The macro blocks while moving and extruding.
- It saves/restores G-code state, not a previous toolhead position.
- Firmware retraction uses `G10`; otherwise it uses manual retraction.
