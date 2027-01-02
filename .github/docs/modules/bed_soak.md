# Bed Soak

## Table of Contents

- [Workflow](#workflow)
- [Quick Start](#quick-start)
- [Selection Rules](#selection-rules)
- [Soak Times](#soak-times)
- [Slicer Start Example](#slicer-start-example)
- [Test Before Printing](#test-before-printing)

<details open>
<summary><strong>Module details</strong></summary>

| | |
|---|---|
| Macro | `BED_SOAK` |
| Version | `1.6.2` |
| Source | [`bed_soak_module.cfg`](../../../modules/bed_soak/bed_soak_module.cfg) |

</details>

> [!WARNING]
> `BED_SOAK` does not heat or set the bed heater. Set a target first. A missed temperature target can wait indefinitely.

## Workflow

```mermaid
flowchart TD
    A[Resolve material] --> B[Resolve bed target]
    B --> C{Soak needed?}
    C -->|No| D[Skip]
    C -->|Yes| E{Bed preheated?}
    E -->|Yes| F{Force soak?}
    F -->|No| D
    F -->|Yes| G[Timed soak]
    E -->|No| H[Wait for bed]
    H --> G
```

## Quick Start

```gcode
SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=75
BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False
```

<details>
<summary><strong>Parameters</strong></summary>

| Parameter | Default | Use |
|---|---|---|
| `MATERIAL` | `GENERIC` | Filament family |
| `BED_TEMP` | Heater target | Soak target in C |
| `BED_TARGET_TEMP` | None | Compatibility alias |
| `FORCE_SOAK` | `False` | Ignore preheat skip |

</details>

## Selection Rules

The macro skips low-temperature jobs unless `FORCE_SOAK=True`.

| Bed condition | Result |
|---|---|
| Target >= `70` C | Timed soak can run |
| Bed reaches target minus `0.5` C | Preheated skip |
| `FORCE_SOAK=True` | Timed soak always runs |

## Soak Times

| Material | Time |
|---|---:|
| TPU-AIR / LW-TPU | `1.0` min |
| PLA / TPU / PVA | `1.5` min |
| PETG / PEBA | `2.0` min |
| PCTG / PET | `2.5` min |
| HIPS | `3.0` min |
| ABS / ASA | `3.5` min |
| PP | `4.0` min |
| Nylon / PA / PC / PPA / PPS | `5.0` min |

`CF` and `GF` variants add 30 seconds, except PLA, TPU, and PVA variants.

## Slicer Start Example

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] FORCE_SOAK=False
```

<details>
<summary><strong>Inside <code>PRINT_START</code></strong></summary>

Set the bed heater first:

```gcode
M140 S{bed_target_temp}
BED_SOAK MATERIAL={material} BED_TEMP={bed_target_temp} FORCE_SOAK={force_soak}
```

Or use the active heater target:

```gcode
BED_SOAK MATERIAL={material} FORCE_SOAK={force_soak}
```

</details>

<details>
<summary><strong>Common aliases</strong></summary>

The macro accepts names such as `TPU-Aero`, `LW-TPU`, `PEBAX`, `PA-CF`, `PA-GF`, `PETG HF`, `Support for PLA-PETG`, and `Support for PET-PA`.

</details>

## Test Before Printing

| Goal | Command |
|---|---|
| Low-temp force | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=True` |
| Low-temp skip | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=False` |
| PETG timing | `BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False` |
| Reinforced nylon | `BED_SOAK MATERIAL=PA-CF BED_TEMP=100 FORCE_SOAK=False` |
| Preheated skip | Preheat to `80` C, then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=False` |
| Preheated force | Preheat to `80` C, then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=True` |

> [!IMPORTANT]
> The wait and soak are blocking. Console commands remain queued until the macro finishes.
