# Caselight Effects

## Table of Contents

- [Workflow](#workflow)
- [Core Effects](#core-effects)
- [Sequences](#sequences)
- [Custom Sequence](#custom-sequence)
- [Notes](#notes)

<details open>
<summary><strong>Module details</strong></summary>

| | |
|---|---|
| Macros | Core effects + predefined sequences |
| Version | `1.1` |
| Sources | [`core module`](../../../modules/caselight_effects/caselight_effects_core_module.cfg)<br>[`sequence module`](../../../modules/caselight_effects/caselight_effects_sequences_module.cfg) |
| Output | `caselight` output pin |

</details>

> [!WARNING]
> `EMERGENCY_STOP_LIGHTS` is only a lighting sequence. It does not stop the printer.

## Workflow

```mermaid
flowchart LR
    A[Printer config] --> B[Core module]
    B --> C[Sequence module]
    C --> D[Effect/sequence]
    D --> E[SET_PIN]
```

Load the core module before the sequence module.

## Core Effects

| Macro | Parameter | Default |
|---|---|---:|
| `HEARTBEAT_CASELIGHT` | `BEATS` | `5` |
| `FADE_CASELIGHT` | `PULSES` | `2` |
| `WAVE_CASELIGHT` | `PULSES` | `3` |
| `WAVE_SMOOTH_CASELIGHT` | `PULSES` | `3` |
| `PULSE_CASELIGHT` | `PULSES DURATION` | `3` / `1000` ms |

```gcode
HEARTBEAT_CASELIGHT BEATS=3
FADE_CASELIGHT PULSES=1
WAVE_SMOOTH_CASELIGHT PULSES=5
PULSE_CASELIGHT PULSES=5 DURATION=1500
```

## Sequences

| Sequence | Use |
|---|---|
| `PRINT_START_LIGHTS` | Printer start |
| `PRINT_DONE_CELEBRATION` | Successful print |
| `ERROR_ALERT` | Error |
| `NOTIFICATION_SUBTLE` | Soft notice |
| `ATTENTION_NEEDED` | Request attention |
| `AMBIENT_CALM` | Calm lighting |
| `EMERGENCY_STOP_LIGHTS` | Visual emergency-style alert |
| `PREHEAT_DONE` | Preheat complete |
| `AMBIENT_LONG` | Extended ambient effect |
| `STARTUP_LIGHTS` | Controller start |
| `WIND_DOWN_LIGHTS` | Session end |

```gcode
PRINT_START_LIGHTS
ERROR_ALERT
WIND_DOWN_LIGHTS
```

## Custom Sequence

```gcode
[gcode_macro MY_LIGHT_SEQUENCE]
description: Custom lighting sequence
gcode:
  RESPOND TYPE=echo MSG="My Light Sequence! Lighting..."
  HEARTBEAT_CASELIGHT BEATS=2
  G4 P300
  WAVE_SMOOTH_CASELIGHT PULSES=3
  SET_PIN PIN=caselight VALUE=1
  RESPOND TYPE=echo MSG="My Light Sequence! Done"
```

<details>
<summary><strong>Response convention</strong></summary>

Use a short start message, optional progress messages, and a final `Done` message:

```gcode
RESPOND TYPE=echo MSG="Print Complete! Lighting..."
RESPOND TYPE=echo MSG="Print Complete! Done"
```

</details>

## Notes

- Effects block while delays run.
- Start with low pulse counts.
- End custom sequences at a known brightness.
- Keep chains short if a sequence exceeds 30 seconds.
