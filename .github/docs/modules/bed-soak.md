# Bed Soak

Source file: `Bed Soak/bed_soak_module.cfg`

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

Waits for the bed to reach the resolved soak target temperature floor and then performs a material-aware soak to improve thermal stability before printing.

## Parameters

- `MATERIAL=<string>`: Material profile name, for example `PLA`, `PLA+`, `TPU AIR`, `PEBA`, `PETG-CF`, `ABS`.
- `BED_TEMP=<int>`: Preferred explicit soak target temperature in C.
- `bed_target_temp=<int>`: Optional soak target alias accepted for start macro compatibility.
- `FORCE_SOAK=<bool-string>`: `True` or `False`. Forces soak when `True`.

Common OrcaSlicer/Bambu-style aliases normalized by this macro include `TPU-Aero`, `LW-TPU`, `PEBAX`, `PA-CF`, `PA-GF`, `PETG HF`, `Support for PLA-PETG`, and `Support for PET-PA`.

## Behavior Summary

1. Normalizes material name into known families.
2. Determines if soak is required using material class, resolved soak temperature, or force override.
3. Checks the bed's current temperature against the resolved soak target. If it is already at or above target (bed was manually preheated), the soak is skipped even when it would otherwise be required, unless `FORCE_SOAK=True`.
4. Waits for the soak target floor with `TEMPERATURE_WAIT` (minimum threshold only).
5. Applies material-specific soak duration.
6. Emits status messages for operator visibility, including a distinct message when skipped due to preheat.

The compact `M117` display uses the `BED: ` prefix and shows the soak duration when active. Full material and temperature details remain in the console.

## Typical Usage

```gcode
BED_SOAK MATERIAL={material} BED_TEMP={bed_temperature} FORCE_SOAK=False
```

If the caller does not pass a soak target temperature, `BED_SOAK` falls back to the current `printer.heater_bed.target` value. This allows use in a `PRINT_START` flow where the bed target was already set earlier.

## Recommended PRINT_START Parameters

Add these parameters to your `PRINT_START` macro if you want to drive this module from slicer start G-code:

- `MATERIAL`: Filament/material name from the slicer.
- `BED_TEMP`: Preferred explicit soak target temperature.
- `FORCE_SOAK`: Manual override flag, usually `False`.

This module only uses `FORCE_SOAK`. It does not read `FORCE_PA`.

For a full `PRINT_START` example showing parameter definitions for both modules together, see [Getting Started](../getting-started.md).

Typical `PRINT_START` usage inside Klipper:

```gcode
BED_SOAK MATERIAL={material} BED_TEMP={bed_target_temp} FORCE_SOAK={force_soak}
```

If your `PRINT_START` macro already sets the bed target before calling `BED_SOAK`, you may omit `BED_TEMP` and rely on the heater target fallback:

```gcode
BED_SOAK MATERIAL={material} FORCE_SOAK={force_soak}
```

If you are using both Bed Soak and Dynamic Pressure Advance in the same `PRINT_START`, keep the force flags separate:

```gcode
DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} PRESSURE_ADVANCE={pressure_advance} NOZZLE={nozzle} FORCE_PA={force_pa} SMOOTH_TIME={smooth_time}
BED_SOAK MATERIAL={material} BED_TEMP={bed_target_temp} FORCE_SOAK={force_soak}
```

## Slicer Examples

These examples show what to add in slicer start G-code so the values are available to your Klipper `PRINT_START` macro.

For this module by itself, only `FORCE_SOAK` needs to be passed. `FORCE_PA` belongs to the Dynamic Pressure Advance module and should only be added if your `PRINT_START` also calls `DYNAMIC_PRESSURE_ADVANCE`.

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

- `TPU AIR`, `LW-TPU`: 1 minute
- `PLA`, `TPU`, `PVA`: 1.5 minutes
- `PETG`, `PEBA`: 2 minutes
- `PCTG`, `PET`: 2.5 minutes
- `HIPS`: 3 minutes
- `ABS`, `ASA`: 3.5 minutes
- `PP`: 4 minutes
- `PC`, `PPA`, `PPS`, `NYLON`, `PA6`, `PA11`, `PA12`, `PAHT`: 5 minutes

Reinforced `CF` and `GF` variants add 30 seconds unless they normalize to `PLA`, `TPU`, or `PVA`.

## Debug and Testing (Before Printing)

Run these from the Klipper console (Mainsail/Fluidd) to validate parameter flow and macro behavior before launching a real print.

### Minimal Test Set

Use this compact matrix to verify each decision path.

| Goal | Command | Expected |
|---|---|---|
| Force-path sanity check (low-temp material) | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=True` | Soak runs, about `1.5` minutes |
| Skip-path sanity check (low-temp material) | `BED_SOAK MATERIAL=PLA BED_TEMP=60 FORCE_SOAK=False` | Soak is skipped |
| Mid-temp family timing | `BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False` | Soak runs, about `2.0` minutes |
| Engineering family timing | `BED_SOAK MATERIAL=NYLON BED_TEMP=90 FORCE_SOAK=False` | Soak runs, about `5.0` minutes |
| Foaming TPU alias normalization | `BED_SOAK MATERIAL=TPU-Aero BED_TEMP=45 FORCE_SOAK=True` | Maps to `TPU_AIR`, about `1.0` minute |
| PEBA alias normalization | `BED_SOAK MATERIAL=PEBAX BED_TEMP=70 FORCE_SOAK=False` | Maps to `PEBA`, about `2.0` minutes |
| Reinforced blend penalty | `BED_SOAK MATERIAL=PA-CF BED_TEMP=100 FORCE_SOAK=False` | Nylon-class soak plus `+30s` (`~5.5` min) |
| PET-family alias behavior | `BED_SOAK MATERIAL=PET-CF BED_TEMP=80 FORCE_SOAK=False` | `PET` timing (`2.5` min) plus `+30s` (`~3.0` min) |
| Bed target fallback | `SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=60` then `BED_SOAK MATERIAL=PLA FORCE_SOAK=False` | Uses `heater_bed.target` when `BED_TEMP` is omitted |
| Explicit target override | `BED_SOAK MATERIAL=PETG BED_TEMP=75 FORCE_SOAK=False` | Wait floor is based on `75` C, not previous target |
| Preheated skip | Preheat bed to `80` C (`SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=80`, wait to reach it) then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=False` | Soak skipped with a "bed already preheated" message even though `ABS` normally requires soak |
| Preheated but forced | Same preheat as above then `BED_SOAK MATERIAL=ABS BED_TEMP=80 FORCE_SOAK=True` | Soak still runs; `FORCE_SOAK=True` overrides the preheat skip |
| PRINT_START parameter pass-through | `PRINT_START MATERIAL=PLA BED_TEMP=60 EXTRUDER_TEMP=210 FORCE_SOAK=False` | No unknown-parameter errors |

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

Tip: watch the first `BED_SOAK active/skipped` line and the later `Bed soaking for ... minutes` line. Together they confirm alias matching, soak decision, and final duration.

## Notes

- Soak temperature resolution order is `BED_TEMP` -> `bed_target_temp` -> `printer.heater_bed.target` -> `60` C.
- Soak may be skipped when conditions do not require it.
- Soak is also skipped when the bed's current temperature is already at or above the resolved soak target (within `0.5` C), since manually preheating the bed ahead of time already satisfies the thermal stabilization this macro provides. Set `FORCE_SOAK=True` to soak anyway.
- This macro is blocking by design while soak is running. Console commands entered during soak are queued and execute after the macro returns.
- The wait step uses only `MINIMUM` (no `MAXIMUM`) to reduce long stalls from normal PID overshoot.
