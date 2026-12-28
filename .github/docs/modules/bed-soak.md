# Bed Soak

Source file: `Bed Soak/bed_soak_module.cfg`

Module version: `1.6.2`

Download: [bed_soak_module.cfg](../../../Modules/Bed%20Soak/bed_soak_module.cfg)

## Quick Navigation

- [Macro](#macro)
- [Purpose](#purpose)
- [Parameters](#parameters)
- [Behavior Summary](#behavior-summary)
- [Typical Usage](#typical-usage)
- [Recommended PRINT_START Parameters](#recommended-print_start-parameters)
- [Slicer Examples](#slicer-examples)
- [Duration Guidance](#duration-guidance)
- [Debug and Testing (Before Printing)](#debug-and-testing-before-printing)
- [Notes](#notes)

## Macro

- `BED_SOAK`

## Purpose

When needed, waits for the bed to approach a target temperature and then waits for a material-specific soak time.

> [!WARNING]
> `BED_SOAK` does **not** turn on the bed heater or set its target. Set a suitable heater target before calling it. If the bed cannot reach the requested temperature, the wait can continue indefinitely.

## Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `MATERIAL` | String | `GENERIC` | Material profile name, such as `PLA`, `TPU AIR`, or `PETG-CF` |
| `BED_TEMP` | Integer | Heater target | Preferred explicit soak target in degrees Celsius |
| `bed_target_temp` | Integer | None | Compatibility alias for `BED_TEMP` |
| `FORCE_SOAK` | Boolean string | `False` | When `True`, force the timed soak even if the bed is preheated |

Common OrcaSlicer/Bambu-style aliases normalized by this macro include `TPU-Aero`, `LW-TPU`, `PEBAX`, `PA-CF`, `PA-GF`, `PETG HF`, `Support for PLA-PETG`, and `Support for PET-PA`.

## Behavior Summary

```mermaid
flowchart TD
    A[Resolve material and target] --> B{Soak needed?}
    B -->|No| C[Skip soak]
    B -->|Yes| D{Bed preheated?}
    D -->|Yes| E{Force soak?}
    E -->|No| C
    E -->|Yes| F[Run timed soak]
    D -->|No| G[Wait for bed]
    G --> F
```

The macro runs a soak when `FORCE_SOAK=True`, the target is at least `70` C, or the material is in a high-temperature family. Otherwise, it skips the soak. It also skips when the bed is already at or above the target minus `0.5` C, unless `FORCE_SOAK=True`.

The compact `M117` display uses the `BED: ` prefix and shows the soak duration when active. Full material and temperature details remain in the console.

## Typical Usage

```gcode
SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=75
BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False
```

If the caller omits the target, `BED_SOAK` uses the current `printer.heater_bed.target`. A target of `0` or less falls back to `60` C, but does not turn on the heater.

## Recommended PRINT_START Parameters

Add these parameters to your `PRINT_START` macro if you want to drive this module from slicer start G-code:

- `MATERIAL`: Filament/material name from the slicer.
- `BED_TEMP`: Preferred explicit soak target temperature.
- `FORCE_SOAK`: Manual override flag, usually `False`.

This module only uses `FORCE_SOAK`. It does not read `FORCE_PA`.

Set the bed heater target before calling `BED_SOAK`. For a combined example, see [Getting Started](../getting-started.md).

Typical `PRINT_START` usage inside Klipper:

```gcode
BED_SOAK MATERIAL={material} BED_TEMP={bed_target_temp} FORCE_SOAK={force_soak}
```

If your `PRINT_START` macro already sets the bed target before calling `BED_SOAK`, you may omit `BED_TEMP` and rely on the heater target fallback:

```gcode
BED_SOAK MATERIAL={material} FORCE_SOAK={force_soak}
```

If you are using both Bed Soak and Dynamic Pressure Advance in the same `PRINT_START`, keep the force flags separate and forward optional pressure advance parameters only when supplied. See the [combined example](../getting-started.md#combined-print_start-example).

## Slicer Examples

These examples show what to add in slicer start G-code so the values are available to your Klipper `PRINT_START` macro.

Of the force flags, only `FORCE_SOAK` applies to this module. Verify slicer placeholders for your version and ensure your `PRINT_START` accepts the parameters shown.

### PrusaSlicer

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] FORCE_SOAK=False
```

### OrcaSlicer

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[nozzle_temperature_initial_layer] FORCE_SOAK=False
```

### Cura

Recommended slicer start G-code call:

```gcode
PRINT_START MATERIAL={material_type} BED_TEMP={material_bed_temperature_layer_0} EXTRUDER_TEMP={material_print_temperature_layer_0} FORCE_SOAK=False
```

## Duration Guidance

Approximate soak durations from current module logic:

| Material family | Soak duration |
|---|---:|
| `TPU AIR`, `LW-TPU` | 1 minute |
| `PLA`, `TPU`, `PVA` | 1.5 minutes |
| `PETG`, `PEBA` | 2 minutes |
| `PCTG`, `PET` | 2.5 minutes |
| `HIPS` | 3 minutes |
| `ABS`, `ASA` | 3.5 minutes |
| `PP` | 4 minutes |
| `PC`, `PPA`, `PPS`, `NYLON`, `PA6`, `PA11`, `PA12`, `PAHT` | 5 minutes |

Reinforced `CF` and `GF` variants add 30 seconds unless they normalize to `PLA`, `TPU`, or `PVA`.

## Debug and Testing (Before Printing)

Set the bed heater to the requested target before running these from the Klipper console. Except for the preheated tests, start with the bed below target minus `0.5` C; otherwise the macro skips unless forced. The waits are real and block the macro.

### Minimal Test Set

Use this compact matrix to verify each decision path.

| Goal | Command | Expected |
|---|---|---|
| Force-path sanity check (low-temp material) | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=True` | Soak runs, about `1.5` minutes |
| Skip-path sanity check (low-temp material) | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=False` | Soak is skipped |
| Material timing | `BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False` | Soak runs, about `2.0` minutes |
| Reinforced material | `BED_SOAK MATERIAL=PA-CF BED_TEMP=100 FORCE_SOAK=False` | Nylon-class soak plus `30` seconds |
| Preheated skip | Preheat bed to `80` C (`SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=80`, wait to reach it) then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=False` | Soak skipped with a "bed already preheated" message even though `ABS` normally requires soak |
| Preheated but forced | Same preheat as above then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=True` | Soak still runs; `FORCE_SOAK=True` overrides the preheat skip |

### Optional Alias Spot-Checks

If you change alias logic later, use this reusable pattern instead of adding many hardcoded test blocks:

```gcode
BED_SOAK MATERIAL=<alias_under_test> BED_TEMP=<temp> FORCE_SOAK=False
```

Suggested aliases to rotate through:

- `LW-TPU`
- `PA-GF`
- `PA12-CF`
- `ABS-GF`
- `ASA-CF`
- `PETG-HF`
- `Support for PLA-PETG`
- `Support for PET-PA`

Quote material names containing spaces, for example `MATERIAL="Support for PET-PA"`. Check the console for the soak decision and duration.

## Notes

- Target order is `BED_TEMP`, `BED_TARGET_TEMP`, then `printer.heater_bed.target`. A missing or nonpositive resolved target falls back to `60` C.
- The preheat skip does not verify how long the bed has been warm. Use `FORCE_SOAK=True` when a timed soak is needed.
- This macro is blocking by design while soak is running. Console commands entered during soak are queued and execute after the macro returns.
- The wait step uses only `MINIMUM` (no `MAXIMUM`) to reduce long stalls from normal PID overshoot.
