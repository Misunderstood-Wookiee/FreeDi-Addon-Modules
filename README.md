![Status](https://img.shields.io/badge/status-active-brightgreen)
![Klipper](https://img.shields.io/badge/klipper-compatible-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/blob/main/LICENSE)
[![Docs](https://img.shields.io/badge/docs-online-blueviolet)](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/tree/main/.github/docs)
![Validate Klipper Macros](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/actions/workflows/klipper_config_validation.yml/badge.svg?branch=main)

# FreeDi-Addon-Modules

Reusable Klipper add-on modules for FreeDi-based printer configurations.

## Compatibility

| Module | Compatibility |
|---|---|
| Caselight Effects | Requires FreeDi Firmware and the FreeDi base machine configuration |
| Dynamic Pressure Advance | Designed for FreeDi; will work with standard Klipper or Kalico |
| Adaptive Line Purge | Designed for FreeDi; will work with standard Klipper or Kalico |
| Bed Soak | Designed for FreeDi; will work with standard Klipper or Kalico |
| Clean Nozzle | Designed for general Klipper; also suitable for supported X-Series printers |

For non-FreeDi systems, validate every module before using it for a production print.

## Modules

| Module | Purpose |
|---|---|
| [Dynamic Pressure Advance](.github/docs/modules/dynamic_pressure_advance.md) | Select material-aware pressure advance and smooth-time values |
| [Adaptive Line Purge](.github/docs/modules/adaptive_line_purge.md) | Place a purge line near the print area |
| [Bed Soak](.github/docs/modules/bed_soak.md) | Wait for bed temperature and material-specific soak time |
| [Caselight Effects](.github/docs/modules/caselight_effects.md) | Run lighting effects and predefined sequences |
| [Clean Nozzle](.github/docs/modules/clean_nozzle.md) | Wipe the nozzle using a configured brush path |

## Documentation

- [Documentation home](.github/docs/README.md)
- [Repository overview](.github/docs/repository_overview.md)
- [Getting started](.github/docs/getting_started.md)

## Offline Tests

The GitHub Actions workflow validates all module configurations and behavior. Run the same tests locally with Python 3 and Jinja2:

```shell
python -m pip install jinja2
python -m unittest discover -s tests -v
```

These tests render macros with simulated printer state. They do not run Klipper, execute G-code, or verify printer hardware. Validate configuration and motion on the printer before use.
