# Clean Nozzle

## Table of Contents

- [Workflow](#workflow)
- [Brush Setup](#brush-setup)
- [Configuration](#configuration)
- [Per-run Parameters](#per-run-parameters)
- [Quick Usage](#quick-usage)
- [Wipe Patterns](#wipe-patterns)
- [PRINT_START Example](#print_start-example)
- [Troubleshooting](#troubleshooting)

<details open>
<summary><strong>Module details</strong></summary>

| | |
|---|---|
| Macro | `CLEAN_NOZZLE` |
| Version | `1.6.1` |
| Source | [`clean_nozzle.cfg`](../../../modules/x_series_3/clean_nozzle.cfg) |
| Compatible | Standard Klipper; supported X-Series 3 models |

</details>

> [!WARNING]
> Wiping is disabled until `variable_brush_configured` is set to `1`. Example coordinates are not safe for every printer.

## Workflow

```mermaid
flowchart TD
    A{Brush confirmed?}
    A -->|No| B[Skip wipe]
    A -->|Yes| C[Validate setup]
    C --> D{Printer homed?}
    D -->|No| E[Home]
    D -->|Yes| F[Check nozzle temp]
    E --> F
    F -->|Cold| G[Heat nozzle]
    F -->|Hot| H[Move to brush]
    G --> H
    H --> I[Run wipe pattern]
    I --> J{Print active?}
    J -->|Yes| K[Finish]
    J -->|No| L[Cool and/or re-home]
    L --> K
```

## Brush Setup

1. Place the brush off the bed and inside travel limits.
2. Measure the start, end, width, and safe height.
3. Set the `variable_*` values.
4. Test clearances with the printer controlled and ready to stop.
5. Set `variable_brush_configured: 1`.

> [!CAUTION]
> The macro cannot detect physical obstacles, skipped steps, or bed-mesh effects.

## Configuration

<details open>
<summary><strong>Brush and motion</strong></summary>

| Setting | Default | Use |
|---|---:|---|
| `brush_configured` | `0` | Set `1` after setup verification |
| `begin_x/y/z` | `-6.50 / 199 / 1.0` | Brush start |
| `end_x/y/z` | `-6.50 / 150 / 1.0` | Brush end |
| `passes` | `4` | Wipe cycles |
| `wipe_pattern` | `straight` | `straight`, `zigzag`, or `random` |
| `brush_width` | `0.0` mm | Required for zigzag/random |
| `zigzag_segments` | `8` | Zigzag segments |
| `safe_travel_z` | `30.0` mm | Travel height |

</details>

<details>
<summary><strong>Temperature and timing</strong></summary>

| Setting | Default | Use |
|---|---:|---|
| `wipe_temp` | `180` C | Heat target |
| `min_wipe_temp` | `150` C | Minimum wipe temperature |
| `cooling_temp` | `150` C | Post-wipe target |
| `approach_speed` | `15000` | mm/min |
| `wipe_speed` | `10000` | mm/min |
| `position_tolerance` | `0.5` mm | Reported-position check |
| `start_pause_ms` | `100` ms | Pause before wipe |
| `wipe_pause_ms` | `30` ms | Pause between passes |

</details>

<details>
<summary><strong>Post-wipe options</strong></summary>

| Setting | Default | Use |
|---|---:|---|
| `powerdown_after_wipe` | `1` | Turn off hotend when idle |
| `home_after_wipe` | `1` | Re-home when idle |

</details>

## Per-run Parameters

| Parameter | Use |
|---|---|
| `LABEL="text"` | Add status context |
| `WIPE_TEMP=200` | One-run temperature |
| `HOME_AFTER_WIPE=0` | Skip re-homing |
| `POWERDOWN_AFTER_WIPE=0` | Keep hotend powered |

## Quick Usage

```gcode
CLEAN_NOZZLE
CLEAN_NOZZLE LABEL="pre-probe" HOME_AFTER_WIPE=0
CLEAN_NOZZLE LABEL="pre-purge" HOME_AFTER_WIPE=0 POWERDOWN_AFTER_WIPE=0
```

## Wipe Patterns

| Pattern | Notes |
|---|---|
| Straight | Follows start/end centerline |
| Zigzag | Alternates across brush width |
| Random | Selects random points inside brush area |

Example zigzag setup:

```gcode
variable_wipe_pattern: 'zigzag'
variable_brush_width: 5.0
variable_zigzag_segments: 8
```

> [!CAUTION]
> `brush_width` limits nozzle-center coordinates, not the nozzle or brush mount. Allow extra physical clearance.

## PRINT_START Example

```gcode
G28
CLEAN_NOZZLE LABEL="pre-probe" HOME_AFTER_WIPE=0
# Probe and mesh
M109 S{hotend_target_temp}
CLEAN_NOZZLE LABEL="pre-purge" HOME_AFTER_WIPE=0 POWERDOWN_AFTER_WIPE=0
LINE_PURGE
```

> [!TIP]
> If `brush_configured` remains `0`, both examples skip wiping and continue.

## Troubleshooting

| Symptom | Check |
|---|---|
| Wipe skipped | Set `variable_brush_configured: 1` only after verification |
| Invalid settings | Check pass count, speed, temperature, and travel limits |
| Zigzag rejected | Set width > `0` and distinct X/Y endpoints |
| Motion shifted | Re-run homing and check G92/G-code offsets |
| Post-wipe skipped | Active/paused prints intentionally preserve printer state |
