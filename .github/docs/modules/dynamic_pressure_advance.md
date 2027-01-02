# Dynamic Pressure Advance

## Table of Contents

- [Workflow](#workflow)
- [Quick Start](#quick-start)
- [Selection Rules](#selection-rules)
- [Material Defaults](#material-defaults)
- [Slicer Start Example](#slicer-start-example)
- [Test Before Printing](#test-before-printing)
- [Display Codes](#display-codes)

<details open>
<summary><strong>Module details</strong></summary>

| | |
|---|---|
| Macros | `DYNAMIC_PRESSURE_ADVANCE`, `ADAPTIVE_PRESSURE_ADVANCE` |
| Version | `1.7.3` |
| Source | [`dynamic_pressure_advance_module.cfg`](../../../modules/dynamic_pressure_advance/dynamic_pressure_advance_module.cfg) |

</details>

> [!NOTE]
> Chooses pressure advance from slicer input, nozzle size, and material defaults.

## Workflow

```mermaid
flowchart TD
    A[Get material] --> B[Find PA default]
    B --> C[Scale for nozzle]
    C --> D{Force default?}
    D -->|Yes| E[Use default]
    D -->|No| F{Slicer PA valid?}
    F -->|Yes| G[Use slicer PA]
    F -->|No| E
    E --> H[Resolve smooth time]
    G --> H
    H --> I[Set Klipper PA]
```

## Quick Start

```gcode
DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.6
```

<details>
<summary><strong>Parameters</strong></summary>

| Parameter | Default | Use |
|---|---|---|
| `MATERIAL` | `GENERIC` | Filament family |
| `NOZZLE` | `0.4` | Nozzle diameter in mm |
| `PRESSURE_ADVANCE` | None | Optional slicer value |
| `FORCE_PA` | `False` | Ignore slicer PA |
| `SMOOTH_TIME` | Material default | Optional smooth time |

</details>

## Selection Rules

| Rule | Result |
|---|---|
| `FORCE_PA=True` | Uses material default |
| Valid slicer PA | Uses slicer value |
| Invalid/low slicer PA | Uses material default |
| Smooth time | Uses valid slicer value; otherwise material default |

Valid PA range: `>0.005` to `<=0.5`.

> [!TIP]
> The compatibility macro `ADAPTIVE_PRESSURE_ADVANCE` forwards to `DYNAMIC_PRESSURE_ADVANCE`.

## Material Defaults

<details open>
<summary><strong>Pressure advance and smooth time</strong></summary>

| Material | PA | Smooth |
|---|---:|---:|
| PLA / PVA | `0.020` / `0.040` | `0.040` |
| PETG / PCTG | `0.095` | `0.045` |
| PET / PC | `0.090` | `0.045` |
| ABS / ASA / HIPS | `0.040` | `0.030` |
| TPU / TPU-AIR | `0.160` | `0.055` |
| PEBA | `0.140` | `0.050` |
| Nylon / PA | `0.110` | `0.045` |
| PPS / PP | `0.100` / `0.070` | `0.045` |
| Generic | `0.040` | `0.040` |

</details>

<details>
<summary><strong>Nozzle scaling</strong></summary>

| Nozzle | Factor |
|---|---:|
| >= `0.8` mm | `0.75` |
| >= `0.6` mm | `0.85` |
| >= `0.5` mm | `0.92` |
| > `0.3` mm | `1.00` |
| > `0.25` mm | `1.20` |
| > `0.2` mm | `1.35` |
| <= `0.2` mm | `1.50` |

</details>

These are starting values. Tune them for the printer and filament.

## Slicer Start Example

```gcode
PRINT_START MATERIAL=[filament_type] NOZZLE=[nozzle_diameter] FORCE_PA=False
```

With optional slicer PA:

```gcode
PRINT_START MATERIAL=[filament_type] NOZZLE=[nozzle_diameter] PRESSURE_ADVANCE=[pressure_advance] FORCE_PA=False
```

<details>
<summary><strong>Inside <code>PRINT_START</code></strong></summary>

```gcode
{% set pa = params.PRESSURE_ADVANCE|default(None) %}
{% set smooth = params.SMOOTH_TIME|default("")|string|trim %}

{% if pa is not none %}
    DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} PRESSURE_ADVANCE={pa} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth != "" %} SMOOTH_TIME={smooth}{% endif %}
{% else %}
    DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth != "" %} SMOOTH_TIME={smooth}{% endif %}
{% endif %}
```

</details>

> [!IMPORTANT]
> Do not default `SMOOTH_TIME` to `0.04` in `PRINT_START`; that overrides the material default.

## Test Before Printing

| Goal | Command | Expected |
|---|---|---|
| ASA, 0.6 mm | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.6` | PA `0.034`; smooth `0.030` |
| Slicer PA | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PETG PRESSURE_ADVANCE=0.05 NOZZLE=0.4` | PA `0.050` |
| Invalid PA | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PETG PRESSURE_ADVANCE=-1 NOZZLE=0.4` | Warn; use default |
| Force default | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=TPU-Aero FORCE_PA=True` | TPU-AIR default |

## Display Codes

| Code | Meaning |
|---|---|
| `S` | Slicer PA |
| `M` | Material default |
| `F` | Invalid/failed slicer PA fallback |
| `M!` | Forced material default |
