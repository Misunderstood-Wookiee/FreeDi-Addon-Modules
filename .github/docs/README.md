# FreeDi Add-on Modules

Reusable Klipper modules for FreeDi printers and compatible systems.

<details open>
<summary><strong>Choose a module</strong></summary>

| Module | Documentation |
|---|---|
| Pressure advance | [Dynamic Pressure Advance](modules/dynamic_pressure_advance.md) |
| Purge line | [Adaptive Line Purge](modules/adaptive_line_purge.md) |
| Bed soak | [Bed Soak](modules/bed_soak.md) |
| Caselight | [Caselight Effects](modules/caselight_effects.md) |
| Nozzle wipe | [Clean Nozzle](modules/clean_nozzle.md) |

</details>

## Compatibility

| Module | Compatibility |
|---|---|
| Caselight Effects | FreeDi Firmware/config required |
| Dynamic Pressure Advance | FreeDi; will work in Klipper/Kalico |
| Adaptive Line Purge | FreeDi; will work in Klipper/Kalico |
| Bed Soak | FreeDi; will work in Klipper/Kalico |
| Clean Nozzle | Klipper; supported X-Series |

> [!WARNING]
> Test non-FreeDi installs before a production print.

## Documentation

| Topic | Guide |
|---|---|
| Install | [Getting Started](getting_started.md) |
| Repository | [Repository Overview](repository_overview.md) |

## Repository Layout

| Module | Source |
|---|---|
| Pressure advance | `modules/dynamic_pressure_advance/dynamic_pressure_advance_module.cfg` |
| Purge line | `modules/adaptive_line_purge/adaptive_line_purge.module.cfg` |
| Bed soak | `modules/bed_soak/bed_soak_module.cfg` |
| Caselight | `modules/caselight_effects/*.cfg` |
| Nozzle wipe | `modules/x_series_3/clean_nozzle.cfg` |
