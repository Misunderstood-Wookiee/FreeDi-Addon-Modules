# Repository Overview

FreeDi-Addon-Modules contains reusable Klipper configuration modules for FreeDi-based printers.

## Modules

| Module | Source file | Primary function |
|---|---|---|
| Dynamic Pressure Advance | `Modules/Dynamic Pressure Advance/dynamic_pressure_advance_module.cfg` | Material-aware pressure advance |
| Adaptive Line Purge | `Modules/Adapative Line Purge/adaptive_line_purge.module.cfg` | Print-area-aware purge placement |
| Bed Soak | `Modules/Bed Soak/bed_soak_module.cfg` | Temperature and timing-based bed soak |
| Caselight Effects | `Modules/Caselight Effects/*.cfg` | Lighting effects and sequences |
| Clean Nozzle | `Modules/X-Series 3/clean_nozzle.cfg` | Configurable nozzle wiping |

## Compatibility

| Stack | Guidance |
|---|---|
| FreeDi | Provides the required context for Caselight Effects |
| Standard Klipper or Kalico | Dynamic Pressure Advance, Adaptive Line Purge, Clean Nozzle, and Bed Soak may work, but behavior must be validated |

> [!WARNING]
> Caselight Effects requires FreeDi Firmware and FreeDi base machine configuration files. For any non-FreeDi system, validate module behavior before production use.

## Documentation Maintenance

This documentation set is maintained alongside module updates.
