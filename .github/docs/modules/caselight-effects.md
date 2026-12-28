# Caselight Effects

Source files:

- `Caselight Effects/caselight_effects_core_module.cfg`
- `Caselight Effects/caselight_effects_sequences_module.cfg`

Download:

- [caselight_effects_core_module.cfg](../../../Modules/Caselight%20Effects/caselight_effects_core_module.cfg)
- [caselight_effects_sequences_module.cfg](../../../Modules/Caselight%20Effects/caselight_effects_sequences_module.cfg)

Both modules are version `1.1`.

## Quick Navigation

- [Dependency Order](#dependency-order)
- [Core Effect Macros](#core-effect-macros)
- [Predefined Sequence Macros](#predefined-sequence-macros)
- [Quick Usage Examples](#quick-usage-examples)
- [RESPOND Message Convention](#respond-message-convention)
- [Building Custom Sequences](#building-custom-sequences)
- [Notes](#notes)

## Dependency Order

The sequences module depends on the core module. Both use a configured output pin named `caselight`; sequence messages also require `RESPOND` support.

Load order requirement:

```mermaid
flowchart LR
    A[Printer configuration] --> B[caselight_effects_core_module.cfg]
    B --> C[caselight_effects_sequences_module.cfg]
    C --> D[Sequence macros]
```

## Core Effect Macros

These are reusable building blocks that can be called directly or chained together in custom sequences.

| Macro | Parameters | Defaults |
|---|---|---|
| `HEARTBEAT_CASELIGHT` | `BEATS=<count>` | `BEATS=5` |
| `FADE_CASELIGHT` | `PULSES=<count>` | `PULSES=2` |
| `WAVE_CASELIGHT` | `PULSES=<count>` | `PULSES=3` |
| `WAVE_SMOOTH_CASELIGHT` | `PULSES=<count>` | `PULSES=3` |
| `PULSE_CASELIGHT` | `PULSES=<count> DURATION=<ms>` | `PULSES=3 DURATION=1000` |

The pulse cycle includes additional hold periods.

## Predefined Sequence Macros

| Sequence | Typical use |
|---|---|
| `PRINT_START_LIGHTS` | Printer start |
| `PRINT_DONE_CELEBRATION` | Successful print completion |
| `ERROR_ALERT` | Error notification |
| `NOTIFICATION_SUBTLE` | Low-intensity notification |
| `ATTENTION_NEEDED` | Request operator attention |
| `AMBIENT_CALM` | Calm ambient effect |
| `EMERGENCY_STOP_LIGHTS` | Emergency-style lighting indication |
| `PREHEAT_DONE` | Preheat completion |
| `AMBIENT_LONG` | Extended ambient effect |
| `STARTUP_LIGHTS` | Controller startup |
| `WIND_DOWN_LIGHTS` | End-of-session effect |

> [!WARNING]
> `EMERGENCY_STOP_LIGHTS` is a lighting sequence, not an emergency stop. Do not rely on it to stop the printer or to run after an emergency shutdown.

## Quick Usage Examples

```gcode
PRINT_START_LIGHTS
ERROR_ALERT
AMBIENT_LONG
```

## RESPOND Message Convention

For custom sequences, the module suggests this message pattern:

- Start: `<Sequence Name>! Lighting Sequence...`
- Progress: `<Sequence Name>! Lighting Sequence... <Status>`
- End: `<Sequence Name>! Lighting Sequence... Done`

Example:

```gcode
RESPOND TYPE=echo MSG="Print Complete! Lighting Sequence..."
RESPOND TYPE=echo MSG="Print Complete! Lighting Sequence... Done"
```

Built-in sequence messages vary and do not all use this pattern.

## Building Custom Sequences

Use core effects to build your own high-level macro:

```gcode
[gcode_macro MY_CUSTOM_LIGHT_SEQUENCE]
description: Custom lighting sequence
gcode:
  RESPOND TYPE=echo MSG="My Custom Light Sequence! Lighting Sequence..."
  HEARTBEAT_CASELIGHT BEATS=2
  G4 P300
  WAVE_SMOOTH_CASELIGHT PULSES=3
  G4 P300
  PULSE_CASELIGHT PULSES=2 DURATION=1200
  SET_PIN PIN=caselight VALUE=1
  RESPOND TYPE=echo MSG="My Custom Light Sequence! Lighting Sequence... Done"
```

## Notes

- Effects and sequences are blocking: their delays can pause a print if called during it.
- Keep pulse counts conservative.
- End custom sequences with a known brightness state.
- End custom sequences with a final `Done` RESPOND message when possible.
