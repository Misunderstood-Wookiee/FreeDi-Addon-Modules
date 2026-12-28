# FreeDi Add-on Modules Docs

This documentation describes the modules, their requirements, and their use in slicer start G-code and manual macro calls.

## Compatibility

| Module | Compatibility |
|---|---|
| Caselight Effects | Requires FreeDi Firmware and the FreeDi base machine configuration |
| Dynamic Pressure Advance | Designed for FreeDi; may work with standard Klipper or Kalico |
| Adaptive Line Purge | Designed for FreeDi; may work with standard Klipper or Kalico |
| Bed Soak | Designed for FreeDi; may work with standard Klipper or Kalico |
| Clean Nozzle | Designed for general Klipper; also suitable for supported X-Series printers |

For non-FreeDi systems, validate every module before using it for a production print.

## Documentation

| Topic | Documentation |
|---|---|
| Installation and slicer integration | [Getting Started](getting-started.md) |
| Repository structure | [Repository Overview](RepositoryOverview.md) |
| Pressure advance | [Dynamic Pressure Advance](modules/dynamic-pressure-advance.md) |
| Purge-line placement | [Adaptive Line Purge](modules/adaptive-line-purge.md) |
| Bed soak timing | [Bed Soak](modules/bed-soak.md) |
| Lighting effects | [Caselight Effects](modules/caselight-effects.md) |
| Nozzle wiping | [Clean Nozzle](modules/clean-nozzle.md) |

## Repository Layout

| Module | Source files |
|---|---|
| Dynamic Pressure Advance | `Modules/Dynamic Pressure Advance/dynamic_pressure_advance_module.cfg` |
| Adaptive Line Purge | `Modules/Adapative Line Purge/adaptive_line_purge.module.cfg` |
| Bed Soak | `Modules/Bed Soak/bed_soak_module.cfg` |
| Caselight Effects | `Modules/Caselight Effects/caselight_effects_core_module.cfg`<br>`Modules/Caselight Effects/caselight_effects_sequences_module.cfg` |
| Clean Nozzle | `Modules/X-Series 3/clean_nozzle.cfg` |

The documentation in this folder is maintained alongside module updates.

These docs are the canonical GitHub documentation for this repository and will be continuously expanded as modules evolve.
