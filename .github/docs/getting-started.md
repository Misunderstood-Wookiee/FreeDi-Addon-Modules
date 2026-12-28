# Getting Started

## Prerequisites

| Requirement | Applies to |
|---|---|
| FreeDi Firmware and FreeDi base machine configuration | Caselight Effects |
| FreeDi-compatible workflow or validated standard Klipper/Kalico setup | Dynamic Pressure Advance, Adaptive Line Purge, Bed Soak |
| Standard Klipper or supported X-Series printer configuration | Clean Nozzle |

Klipper must be able to find each module through the configuration include path.

## Installation

1. Copy this repository into your Klipper config storage location.
2. Include the module file(s) you want in your main printer configuration.
3. Update your macros with the module parameters when necessary.
4. Restart Klipper after adding includes.
5. Test each macro manually before wiring it into slicer automation.

## Recommended Validation Flow

| Step | Action |
|---:|---|
| 1 | Review setup and safety notes; verify clearances and heater targets |
| 2 | Run the macro manually from the console |
| 3 | Confirm that no unknown-command errors occur |
| 4 | Confirm expected `RESPOND` and display messages |
| 5 | Add the macro to slicer start G-code only after manual verification |

```mermaid
flowchart LR
    A[Install module includes] --> B[Review setup and safety]
    B --> C[Test from console]
    C --> D[Verify output and motion]
    D --> E[Add to PRINT_START]
```

## Slicer Integration Notes

| Convention | Example |
|---|---|
| Boolean strings | `True` or `False` |
| Parameter names | Uppercase and exact, such as `SMOOTH_TIME` |
| Missing slicer variables | Use fixed values or omit optional parameters |

## Combined PRINT_START Example

If you are using both Dynamic Pressure Advance and Bed Soak, your `PRINT_START` macro should explicitly define the parameters those modules expect before calling them.

The following `PRINT_START` fragment starts the bed heater before `BED_SOAK`; the soak macro does not control the heater itself:

```gcode
[gcode_macro PRINT_START]
gcode:
    # Set bed soak and dynamic pressure advance variables
    {% set material = params.MATERIAL|default("PLA")|string %}
    {% set bed_target_temp = params.BED_TEMP|default(60)|int %}
    {% set pa = params.PRESSURE_ADVANCE|default(None) %}
    {% set nozzle = params.NOZZLE|default(0.4)|float %}
    {% set force_soak = params.FORCE_SOAK|default("False")|lower == "true" %}
    {% set force_pa = params.FORCE_PA|default("False")|lower == "true" %}
    {% set smooth_time = params.SMOOTH_TIME|default("")|string|trim %}

    {% if bed_target_temp <= 0 %}
        {action_raise_error("PRINT_START: Set BED_TEMP above 0 before using BED_SOAK.")}
    {% endif %}
    M140 S{bed_target_temp}
    BED_SOAK MATERIAL={material} BED_TEMP={bed_target_temp} FORCE_SOAK={force_soak}

    {% if pa is not none %}
        DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} PRESSURE_ADVANCE={pa} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth_time != "" %} SMOOTH_TIME={smooth_time}{% endif %}
    {% else %}
        DYNAMIC_PRESSURE_ADVANCE MATERIAL={material} NOZZLE={nozzle} FORCE_PA={force_pa}{% if smooth_time != "" %} SMOOTH_TIME={smooth_time}{% endif %}
    {% endif %}
```

This example keeps the force flags separate:

- `FORCE_SOAK` is only used by `BED_SOAK`.
- `FORCE_PA` is only used by `DYNAMIC_PRESSURE_ADVANCE`.
- Omitting `SMOOTH_TIME` allows Dynamic Pressure Advance to use its material default.

If your printer config already sets the bed target before `BED_SOAK`, you may omit `BED_TEMP` from the `BED_SOAK` call and rely on `printer.heater_bed.target` as the module fallback.

## Slicer to PRINT_START Examples

These examples show parameters to pass when both modules are enabled. Slicer placeholders vary by version and profile; verify they exist and that your `PRINT_START` accepts them.

### PrusaSlicer

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] NOZZLE=[nozzle_diameter] FORCE_PA=False FORCE_SOAK=False
```

If you maintain a slicer-side pressure advance variable in your profile:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[first_layer_temperature] NOZZLE=[nozzle_diameter] PRESSURE_ADVANCE=[pressure_advance] FORCE_PA=False FORCE_SOAK=False
```

### OrcaSlicer

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[nozzle_temperature_initial_layer] NOZZLE=[nozzle_diameter] FORCE_PA=False FORCE_SOAK=False
```

If you maintain a slicer-side pressure advance variable in your profile:

```gcode
PRINT_START MATERIAL=[filament_type] BED_TEMP=[first_layer_bed_temperature] EXTRUDER_TEMP=[nozzle_temperature_initial_layer] NOZZLE=[nozzle_diameter] PRESSURE_ADVANCE=[pressure_advance] FORCE_PA=False FORCE_SOAK=False
```

### Cura

```gcode
PRINT_START MATERIAL={material_type} BED_TEMP={material_bed_temperature_layer_0} EXTRUDER_TEMP={material_print_temperature_layer_0} NOZZLE={machine_nozzle_size} FORCE_PA=False FORCE_SOAK=False
```

In Cura, pressure advance is typically better left to the Klipper module unless you already maintain a custom variable for it.

## Documentation Conventions

- Parameter names use uppercase to match macro usage.
- Times are listed in milliseconds for `G4 P...` contexts.
- Example snippets are intended to be copy/paste friendly.
