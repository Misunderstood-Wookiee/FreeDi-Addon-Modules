![Status](https://img.shields.io/badge/status-active-brightgreen)
![Klipper](https://img.shields.io/badge/klipper-compatible-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/blob/main/LICENSE)
[![Docs](https://img.shields.io/badge/docs-online-blueviolet)](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/tree/main/.github/docs)
![Validate Klipper Macros](https://github.com/Misunderstood-Wookiee/FreeDi-Addon-Modules/actions/workflows/klipper_config_validation.yml/badge.svg?branch=main)
# FreeDi-Addon-Modules

Collection of Klipper add-on modules designed to work alongside FreeDi machine configurations.

## Compatibility Requirements

- Caselight Effects requires FreeDi Firmware and FreeDi base machine configuration files.
- Dynamic Pressure Advance, Adaptive Line Purge, Clean Nozzle and Bed Soak are designed for FreeDi workflows but may also work on standard mainline Klipper/Kalico firmware depending on printer configuration.

For non-FreeDi stacks, treat these modules as use-at-your-own-risk and validate behavior before production prints.

## Repository Overview

This repository contains reusable configuration modules that extend printer behavior with optional quality-of-life features and effects.

Current modules include:

- Dynamic Pressure Advance
- Adaptive Line Purge
- Bed Soak
- Caselight Effects
- Clean Nozzle

## Documentation

Full project documentation is provided in the GitHub docs pages in this repository:

- [GitHub Docs Home](.github/docs/README.md)
- [Repository Overview](.github/docs/RepositoryOverview.md)
- [Getting Started](.github/docs/getting-started.md)
- [Dynamic Pressure Advance](.github/docs/modules/dynamic-pressure-advance.md)
- [Adaptive Line Purge](.github/docs/modules/adaptive-line-purge.md)
- [Bed Soak](.github/docs/modules/bed-soak.md)
- [Caselight Effects](.github/docs/modules/caselight-effects.md)
- [Clean Nozzle](.github/docs/modules/clean-nozzle.md)

As new modules are added or existing modules are updated, corresponding documentation updates will be published in these GitHub docs pages.

## Offline Tests

The GitHub Actions workflow runs template compilation and behavior tests for all modules on configuration and test changes. Run them locally with Python 3 and Jinja2:

```shell
python -m pip install jinja2
python -m unittest discover -s tests -v
```

These tests render macros with simulated printer state; they do not run Klipper, execute G-code, or verify printer hardware. Validate configuration and motion on your printer before use.
