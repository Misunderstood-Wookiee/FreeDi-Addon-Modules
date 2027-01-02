# Repository Overview

FreeDi-Addon-Modules contains reusable Klipper configuration modules for FreeDi-based printers.

## Modules

| Module | Source file | Primary function |
|---|---|---|
| Dynamic Pressure Advance | `modules/dynamic_pressure_advance/dynamic_pressure_advance_module.cfg` | Material-aware pressure advance |
| Adaptive Line Purge | `modules/adaptive_line_purge/adaptive_line_purge.module.cfg` | Print-area-aware purge placement |
| Bed Soak | `modules/bed_soak/bed_soak_module.cfg` | Temperature and timing-based bed soak |
| Caselight Effects | `modules/caselight_effects/*.cfg` | Lighting effects and sequences |
| Clean Nozzle | `modules/x_series_3/clean_nozzle.cfg` | Configurable nozzle wiping |

## Compatibility

| Stack | Guidance |
|---|---|
| FreeDi | Provides the required context for Caselight Effects |
| Standard Klipper or Kalico | Dynamic Pressure Advance, Adaptive Line Purge, Clean Nozzle, and Bed Soak may work, but behavior must be validated |

> [!WARNING]
> Caselight Effects requires FreeDi Firmware and FreeDi base machine configuration files. For any non-FreeDi system, validate module behavior before production use.

## Documentation Maintenance

This documentation set is maintained alongside module updates.
