# Dynamic Pressure Advance

Source file: `Dynamic Pressure Advance/dynamic_pressure_advance_module.cfg`

Download: [dynamic_pressure_advance_module.cfg](../../../Modules/Dynamic%20Pressure%20Advance/dynamic_pressure_advance_module.cfg)

## Quick Navigation

- [Macro](#macro)
- [Purpose](#purpose)
- [Parameters](#parameters)
- [Behavior Summary](#behavior-summary)
- [Start G-code Example](#start-g-code-example)
- [Recommended PRINT_START Parameters](#recommended-print_start-parameters)
- [Slicer Examples](#slicer-examples)
- [Debug and Testing (Before Printing)](#debug-and-testing-before-printing)
- [Notes](#notes)

## Macro

- `DYNAMIC_PRESSURE_ADVANCE`
- `ADAPTIVE_PRESSURE_ADVANCE` compatibility wrapper

## Purpose

Selects a pressure advance value using slicer input, material defaults, nozzle scaling, and a force override.

## Parameters

- `PRESSURE_ADVANCE=<float>`: Optional slicer-provided pressure advance.
- `MATERIAL=<string>`: Material profile name, for example `PLA`, `PETG-CF`, `PA12-CF`, `PPS-CF`, `TPU-Aero`.
- `NOZZLE=<float>`: Nozzle diameter in mm. Default is `0.4`.
- `FORCE_PA=<bool-string>`: `True` or `False`. When `True`, ignores slicer pressure advance and uses module defaults.
- `SMOOTH_TIME=<float>`: Optional pressure advance smooth time. When omitted, the material default is used.

## Behavior Summary

1. Normalizes material family from `MATERIAL`.
2. Supports Bed Soak-aligned families and aliases, including `PCTG`, `PET`, `PP`, `PEBA`, `TPU_AIR`, `PPA`, `PPS`, `PA6`, `PA11`, `PA12`, and `PAHT`.
3. Selects base default pressure advance by material.
4. Applies nozzle-based scaling factor.
5. Chooses slicer value unless `FORCE_PA=True`.
6. Validates pressure advance with a strict safe range of `> 0.005` and `<= 0.5`.
7. If slicer pressure advance is valid but high (`> 0.25`), it is accepted and a warning is emitted for visibility.
8. If slicer pressure advance is invalid (nonnumeric, `<= 0.005`, or `> 0.5`), logs a warning with `action_respond_info` and falls back to the detected material default (including nozzle scaling), unless `FORCE_PA=True`.
9. If the material-derived fallback is out of safe range, an emergency fallback of `0.042` is used.
10. If any computed pressure advance still ends up out of range, it is reset to the material-derived fallback with a warning.
11. Uses the material smooth time when omitted, nonnumeric, or nonpositive; invalid supplied values are reported. Positive overrides are clamped to `0.015`–`0.2`, with the source and any clamp reported.
12. Applies values via `SET_PRESSURE_ADVANCE`.

The `M117` display uses compact source tags: `S` for slicer, `M` for material default, and `F` for PA fallback, with spaces after the `PA:` and `ST:` labels. An additional `!` after the PA tag indicates `FORCE_PA=True`. A clamped slicer smooth time retains the `S` tag; full details remain in the console.

For smooth time, the `slicer` source and `S` tag mean that a valid `SMOOTH_TIME` parameter reached this macro. They do not distinguish a slicer value from one added by `PRINT_START`. `FORCE_PA` does not override smooth time.

## Material Default Buckets

Current default pressure advance map (before nozzle scaling):

- `PLA`: `0.020`
- `PETG`, `PCTG`: `0.095`
- `PET`, `PC/POLYCARBONATE`: `0.090`
- `ABS`, `ASA`, `PVA`, `HIPS`: `0.040`
- `TPU`, `TPU_AIR`: `0.160`
- `PEBA`: `0.140`
- `NYLON`, `PA6`, `PA11`, `PA12`, `PAHT`, `PPA`: `0.110`
- `PPS`: `0.100`
- `PP`: `0.070`
- `GENERIC`: `0.040`

Nozzle scaling factors (diameters in mm):

| Diameter | Factor |
|---|---:|
| >= `0.8` | `0.75` |
| >= `0.6` and < `0.8` | `0.85` |
| >= `0.5` and < `0.6` | `0.92` |
| > `0.3` and < `0.5` | `1.00` |
| > `0.25` and <= `0.3` | `1.20` |
| > `0.2` and <= `0.25` | `1.35` |
| <= `0.2` | `1.50` |

Material smooth time defaults:

- `ABS`, `ASA`, `HIPS`: `0.030`
- `PLA`, `PVA`, `GENERIC`: `0.040`
- `PETG`, `PCTG`, `PET`, `NYLON`, `PA6`, `PA11`, `PA12`, `PAHT`, `PPA`, `PPS`, `PC/POLYCARBONATE`, `PP`: `0.045`
- `PEBA`: `0.050`
- `TPU`, `TPU_AIR`: `0.055`

Note: these values are machine-dependent safe defaults and should be tuned for your printer/extruder.

## Start G-code Example

```gcode
DYNAMIC_PRESSURE_ADVANCE MATERIAL=[filament_type] PRESSURE_ADVANCE=[pressure_advance] NOZZLE=[nozzle_diameter] FORCE_PA=[force_pa] SMOOTH_TIME=[smooth_time]
```

If your slicer does not expose a smooth time variable:

```gcode
DYNAMIC_PRESSURE_ADVANCE MATERIAL=[filament_type] PRESSURE_ADVANCE=[pressure_advance] NOZZLE=[nozzle_diameter] FORCE_PA=[force_pa]
```

## Recommended PRINT_START Parameters

Add these parameters to your `PRINT_START` macro if you want to drive this module from slicer start G-code:

- `MATERIAL`: Filament/material name from the slicer.
- `NOZZLE`: Nozzle diameter passed through from the slicer.
- `FORCE_PA`: Manual override flag, usually `False`.
- `SMOOTH_TIME`: Optional smoothing override. Omit it to use the material default; ensure `PRINT_START` also omits it when unset.
- `PRESSURE_ADVANCE`: Optional. Pass this only if your slicer/profile already exposes a pressure advance variable. Otherwise omit it and let the module use its material-aware default.

This module only uses `FORCE_PA`. It does not read `FORCE_SOAK`.

For a full `PRINT_START` example showing parameter definitions for both modules together, see [Getting Started](../getting-started.md).

Inside `PRINT_START`, pass optional parameters only when they were supplied.
For example, after defining `material`, `nozzle`, and `force_pa`:

```gcode
{% set pa = params.PRESSURE_ADVANCE|default(None) %}
{% set smooth_time = params.SMOOTH_TIME|default("")|string|trim %}

{% if pa is not none %}
    DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} PRESSURE_ADVANCE={pa} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth_time != "" %} SMOOTH_TIME={smooth_time}{% endif %}
{% else %}
    DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth_time != "" %} SMOOTH_TIME={smooth_time}{% endif %}
{% endif %}
```

Do not default `smooth_time` to a number such as `0.04` in `PRINT_START`: passing that value overrides the material default even when the slicer omitted it. If you also use Bed Soak, keep `FORCE_PA` and `FORCE_SOAK` separate as shown in the combined example.

## Slicer Examples

These examples show what to add in slicer start G-code so the values are available to your Klipper `PRINT_START` macro.

For this module by itself, only `FORCE_PA` needs to be passed. `FORCE_SOAK` belongs to the Bed Soak module and should only be added if your `PRINT_START` also calls `BED_SOAK`.

### PrusaSlicer

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] NOZZLE=[nozzle_diameter] FORCE_PA=False
```

If you maintain a slicer-side pressure advance variable in your profile, add it explicitly:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] NOZZLE=[nozzle_diameter] PRESSURE_ADVANCE=[pressure_advance] FORCE_PA=False
```

### OrcaSlicer

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[nozzle_temperature_initial_layer] NOZZLE=[nozzle_diameter] FORCE_PA=False
```

If you have a profile variable for pressure advance, pass it through explicitly:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[nozzle_temperature_initial_layer] NOZZLE=[nozzle_diameter] PRESSURE_ADVANCE=[pressure_advance] FORCE_PA=False
```

### Cura

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL={material_type} BED_TEMP={material_bed_temperature_layer_0} EXTRUDER_TEMP={material_print_temperature_layer_0} NOZZLE={machine_nozzle_size} FORCE_PA=False
```

In Cura, pressure advance is usually better left to the Klipper module unless you already maintain a custom slicer variable for it.

## Debug and Testing (Before Printing)

Run these from the Klipper console (Mainsail/Fluidd) to validate pressure advance inputs and fallback behavior before launching a real print.

### Compatibility Test Matrix

Use this matrix to validate material compatibility with Bed Soak families, alias mapping, wrapper compatibility, and safety paths.

| Goal | Command | Expected |
|---|---|---|
| Material defaults and nozzle scaling | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.6` | PA `0.034`, smooth time `0.030` |
| Larger nozzle | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.8` | PA `0.030`, smooth time `0.030` |
| Medium nozzle | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.5` | PA `0.037`, smooth time `0.030` |
| Smaller nozzle | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.3` | PA `0.048`, smooth time `0.030` |
| Material smooth time override | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=TPU NOZZLE=0.4 SMOOTH_TIME=0.020` | PA `0.160`, smooth time `0.020` |
| Baseline default path | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PLA NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Uses PLA default bucket and nozzle scaling |
| Slicer passthrough in range | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PETG PRESSURE_ADVANCE=0.05 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.04` | Uses slicer value |
| Invalid low slicer PA fallback | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PETG PRESSURE_ADVANCE=-1 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.04` | Warns and falls back to material default |
| High-but-allowed slicer PA warning | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PLA PRESSURE_ADVANCE=0.30 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.04` | Accepts value and warns about high PA |
| Smooth-time upper clamp | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ABS PRESSURE_ADVANCE=0.06 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=1.0` | Clamps to `0.2` |
| Smooth-time lower clamp | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=ABS PRESSURE_ADVANCE=0.06 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.005` | Clamps to `0.015` |
| Bed Soak parity: PCTG family | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PCTG NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `PCTG` bucket |
| Bed Soak parity: PET family alias | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PET-CF NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `PET` bucket |
| Bed Soak parity: foaming TPU alias | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=TPU-Aero NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `TPU_AIR` bucket |
| Bed Soak parity: PEBA alias | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PEBAX NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `PEBA` bucket |
| Bed Soak parity: nylon composite alias | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=PA12-CF NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `PA12` bucket |
| Bed Soak parity: support blend alias | `DYNAMIC_PRESSURE_ADVANCE MATERIAL=Support for PET-PA NOZZLE=0.4 FORCE_PA=True SMOOTH_TIME=0.04` | Maps to `NYLON` bucket |
| Compatibility wrapper pass-through | `ADAPTIVE_PRESSURE_ADVANCE MATERIAL=PETG PRESSURE_ADVANCE=0.05 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.04` | Produces same result as direct macro call |
| PRINT_START integration path | `PRINT_START MATERIAL=PLA BED_TEMP=60 EXTRUDER_TEMP=210 NOZZLE=0.4 FORCE_PA=False SMOOTH_TIME=0.04` | No unknown-parameter errors |

Tip: Use `FORCE_PA=True` while validating material bucket mapping so slicer values do not mask classification behavior.

If the log reports `smooth time: 0.040 source: slicer` when no smooth time was sent by the slicer, check that `PRINT_START` does not supply a default value and only forwards `SMOOTH_TIME` when present. For example, with `MATERIAL=ASA NOZZLE=0.6` and no smooth-time override, the module should report `0.030 source: material default`.

## Notes

- Keep slicer variable names aligned with your slicer profile.
- `ADAPTIVE_PRESSURE_ADVANCE` remains available as a compatibility wrapper for existing start macros.
- `FORCE_PA=True` is useful for enforcing printer-tuned defaults.
- Tune material defaults in the module file for your machine and filament.
- Invalid slicer PA values no longer hard-stop the macro; they are handled safely with warning messages and material-aware fallback.
