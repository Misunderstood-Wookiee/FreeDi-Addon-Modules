import ast
import configparser
import re
import unittest
from pathlib import Path
from unittest.mock import patch

from jinja2 import Environment


ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / "Modules"
ENV = Environment(variable_start_string="{", variable_end_string="}")
PURGE = MODULES / "Adapative Line Purge" / "adaptive_line_purge.module.cfg"
SOAK = MODULES / "Bed Soak" / "bed_soak_module.cfg"
CORE = MODULES / "Caselight Effects" / "caselight_effects_core_module.cfg"
SEQUENCES = MODULES / "Caselight Effects" / "caselight_effects_sequences_module.cfg"
PA = MODULES / "Dynamic Pressure Advance" / "dynamic_pressure_advance_module.cfg"
CLEAN = MODULES / "X-Series 3" / "clean_nozzle.cfg"


def load_config(path):
    config = configparser.RawConfigParser(inline_comment_prefixes=("#", ";"))
    with path.open(encoding="utf-8") as file:
        config.read_file(file)
    return config


def variables(path, macro):
    section = load_config(path)[f"gcode_macro {macro}"]
    return {
        key.removeprefix("variable_"): ast.literal_eval(value)
        for key, value in section.items()
        if key.startswith("variable_")
    }


def render(path, macro, *, params=None, printer=None, rawparams=""):
    source = load_config(path).get(f"gcode_macro {macro}", "gcode")
    messages = []

    def respond(message):
        messages.append(message)
        return ""

    def raise_error(message):
        raise ValueError(message)

    result = ENV.from_string(source).render(
        params=params or {},
        printer=printer or {},
        rawparams=rawparams,
        action_respond_info=respond,
        action_raise_error=raise_error,
    )
    return result, messages


def purge_printer(*, cross_section=5, nozzle=0.4, objects=None, firmware=False, **overrides):
    settings = variables(PURGE, "LINE_PURGE")
    settings.update(overrides)
    printer = {
        "gcode_macro LINE_PURGE": settings,
        "toolhead": {
            "max_velocity": 200,
            "axis_minimum": {"x": 0, "y": 0},
            "axis_maximum": {"x": 200, "y": 200},
        },
        "configfile": {
            "settings": {
                "extruder": {
                    "max_extrude_cross_section": cross_section,
                    "nozzle_diameter": nozzle,
                }
            }
        },
    }
    if objects is not None:
        printer["exclude_object"] = {"objects": objects}
    if firmware:
        printer["firmware_retraction"] = {}
    return printer


def clean_printer(*, state="standby", homed="xyz", temperature=180, **overrides):
    settings = variables(CLEAN, "CLEAN_NOZZLE")
    settings["brush_configured"] = 1
    settings.update(overrides)
    return {
        "gcode_macro CLEAN_NOZZLE": settings,
        "toolhead": {
            "homed_axes": homed,
            "axis_minimum": {"x": -10, "y": 0, "z": 0},
            "axis_maximum": {"x": 250, "y": 250, "z": 250},
            "position": {"x": -6.5, "y": 199, "z": 1},
        },
        "extruder": {"temperature": temperature},
        "gcode_move": {
            "position": {"x": 0, "y": 0, "z": 0},
            "gcode_position": {"x": 0, "y": 0, "z": 0},
        },
        "fan": {"speed": 0.4},
        "print_stats": {"state": state},
    }


class ConfigurationTests(unittest.TestCase):
    def test_all_macro_sections_compile_with_klipper_delimiters(self):
        paths = sorted(MODULES.rglob("*.cfg"))
        self.assertTrue(paths)
        for path in paths:
            config = load_config(path)
            for section in config.sections():
                if section.startswith("gcode_macro "):
                    with self.subTest(path=path, section=section):
                        ENV.from_string(config.get(section, "gcode"))

    def test_pressure_advance_compatibility_wrapper(self):
        output, _ = render(PA, "ADAPTIVE_PRESSURE_ADVANCE", rawparams="MATERIAL=ASA NOZZLE=0.6")
        self.assertIn("DYNAMIC_PRESSURE_ADVANCE MATERIAL=ASA NOZZLE=0.6", output)


class DynamicPressureAdvanceTests(unittest.TestCase):
    def render(self, **params):
        output, messages = render(PA, "DYNAMIC_PRESSURE_ADVANCE", params=params)
        command = re.search(r"SET_PRESSURE_ADVANCE ADVANCE=(\S+) SMOOTH_TIME=(\S+)", output)
        self.assertIsNotNone(command)
        return command.groups(), messages, output

    def test_material_defaults_and_nozzle_factors(self):
        cases = [
            ({"MATERIAL": "ASA", "NOZZLE": "0.6"}, ("0.034", "0.030")),
            ({"MATERIAL": "ASA", "NOZZLE": "0.4"}, ("0.040", "0.030")),
            ({"MATERIAL": "ASA", "NOZZLE": "0.5"}, ("0.037", "0.030")),
            ({"MATERIAL": "ASA", "NOZZLE": "0.3"}, ("0.048", "0.030")),
            ({"MATERIAL": "PLA", "NOZZLE": "0.4"}, ("0.020", "0.040")),
            ({"MATERIAL": "TPU", "NOZZLE": "0.4"}, ("0.160", "0.055")),
            ({"MATERIAL": "ASA", "NOZZLE": "0.8"}, ("0.030", "0.030")),
            ({"MATERIAL": "PLA", "NOZZLE": "0.2"}, ("0.030", "0.040")),
            ({"MATERIAL": "TPU-Aero"}, ("0.160", "0.055")),
            ({"MATERIAL": "unknown"}, ("0.040", "0.040")),
        ]
        for params, expected in cases:
            with self.subTest(params=params):
                values, messages, output = self.render(**params)
                self.assertEqual(values, expected)
                self.assertIn(f"M117 PA: {expected[0]}M ST: {expected[1]}M", output)
                self.assertTrue(any("smooth time: " + expected[1] + " source: material default" in msg for msg in messages))

    def test_generic_nozzle_factor_boundaries(self):
        cases = [
            ("0.2", "0.060"),
            ("0.201", "0.054"),
            ("0.25", "0.054"),
            ("0.251", "0.048"),
            ("0.3", "0.048"),
            ("0.301", "0.040"),
            ("0.4", "0.040"),
            ("0.499", "0.040"),
            ("0.5", "0.037"),
            ("0.599", "0.037"),
            ("0.6", "0.034"),
            ("0.799", "0.034"),
            ("0.8", "0.030"),
        ]
        for nozzle, expected in cases:
            with self.subTest(nozzle=nozzle):
                values, _, _ = self.render(MATERIAL="GENERIC", NOZZLE=nozzle)
                self.assertEqual(values, (expected, "0.040"))

    def test_all_material_defaults(self):
        groups = [
            (("PLA",), ("0.020", "0.040")),
            (("PETG", "PCTG"), ("0.095", "0.045")),
            (("PET", "PC"), ("0.090", "0.045")),
            (("ABS", "ASA", "HIPS"), ("0.040", "0.030")),
            (("TPU", "TPU-AIR"), ("0.160", "0.055")),
            (("PEBA",), ("0.140", "0.050")),
            (("NYLON", "PA6", "PA11", "PA12", "PAHT", "PPA"), ("0.110", "0.045")),
            (("PPS",), ("0.100", "0.045")),
            (("PP",), ("0.070", "0.045")),
            (("PVA", "unknown"), ("0.040", "0.040")),
        ]
        for materials, expected in groups:
            for material in materials:
                with self.subTest(material=material):
                    values, _, _ = self.render(MATERIAL=material)
                    self.assertEqual(values, expected)

    def test_smooth_time_selection(self):
        cases = [
            ("0.025", "0.025", "slicer", "Using smooth_time: 0.025 (slicer)"),
            ("0.015", "0.015", "slicer", "Using smooth_time: 0.015 (slicer)"),
            ("0.010", "0.015", "slicer clamped", "Using smooth_time: 0.015 (slicer clamped)"),
            ("0.3", "0.200", "slicer clamped", "Using smooth_time: 0.200 (slicer clamped)"),
            ("inf", "0.200", "slicer clamped", "Using smooth_time: 0.200 (slicer clamped)"),
            ("0", "0.030", "material default", "Invalid slicer smooth_time '0', using material default: 0.030"),
            ("invalid", "0.030", "material default", "Invalid slicer smooth_time 'invalid', using material default: 0.030"),
            ("nan", "0.030", "material default", "Invalid slicer smooth_time 'nan', using material default: 0.030"),
            ("", "0.030", "material default", "No slicer smooth_time, using material default: 0.030"),
        ]
        for value, expected, source, message in cases:
            with self.subTest(value=value):
                values, messages, _ = self.render(MATERIAL="ASA", SMOOTH_TIME=value)
                self.assertEqual(values, ("0.040", expected))
                self.assertTrue(any(f"smooth time: {expected} source: {source}" in msg for msg in messages))
                self.assertIn(message, messages)

    def test_slicer_precedence_and_invalid_fallback(self):
        values, _, output = self.render(MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE="0.05")
        self.assertEqual(values, ("0.050", "0.030"))
        self.assertIn("M117 PA: 0.050S ST: 0.030M", output)

        values, messages, output = self.render(
            MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE="0.05", FORCE_PA="True"
        )
        self.assertEqual(values, ("0.034", "0.030"))
        self.assertIn("M117 PA: 0.034M! ST: 0.030M", output)
        self.assertTrue(any("material default forced" in msg for msg in messages))

        for invalid in ("0", "0.005", "invalid", "nan", "0.501"):
            with self.subTest(invalid=invalid):
                values, messages, output = self.render(
                    MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE=invalid
                )
                self.assertEqual(values, ("0.034", "0.030"))
                self.assertTrue(any("from slicer" in msg and "fallback" in msg for msg in messages))
                self.assertIn("M117 PA: 0.034F ST: 0.030M", output)

        values, messages, output = self.render(
            MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE="invalid", FORCE_PA="True"
        )
        self.assertEqual(values, ("0.034", "0.030"))
        self.assertIn("M117 PA: 0.034M! ST: 0.030M", output)
        self.assertTrue(any("material default forced" in msg for msg in messages))
        self.assertFalse(any("Invalid PRESSURE_ADVANCE" in msg for msg in messages))

        values, messages, _ = self.render(MATERIAL="PLA", PRESSURE_ADVANCE="0.30")
        self.assertEqual(values, ("0.300", "0.040"))
        self.assertTrue(any("High PRESSURE_ADVANCE" in msg for msg in messages))

    def test_compact_display_sources(self):
        cases = [
            ({"MATERIAL": "ASA", "NOZZLE": "0.6"},
             "PA: 0.034M ST: 0.030M"),
            ({"PRESSURE_ADVANCE": "0.05", "SMOOTH_TIME": "0.025"},
             "PA: 0.050S ST: 0.025S"),
            ({"MATERIAL": "ASA", "PRESSURE_ADVANCE": "0", "FORCE_PA": "True"},
             "PA: 0.040M! ST: 0.030M"),
            ({"MATERIAL": "ASA", "NOZZLE": "0.6", "PRESSURE_ADVANCE": "0"},
             "PA: 0.034F ST: 0.030M"),
            ({"MATERIAL": "ASA", "SMOOTH_TIME": "0.005"},
             "PA: 0.040M ST: 0.015S"),
        ]
        for params, expected in cases:
            with self.subTest(params=params):
                _, _, output = self.render(**params)
                self.assertIn("M117 " + expected + "\n", output)
                self.assertLessEqual(len(expected), 22)

        _, messages, _ = self.render(MATERIAL="ASA", NOZZLE="0.6")
        self.assertIn(
            "Pressure Advance set to: 0.034 source: material default nozzle: 0.6; "
            "smooth time: 0.030 source: material default",
            messages,
        )


class BedSoakTests(unittest.TestCase):
    def render_soak(self, params, *, temperature=20, target=60):
        return render(
            SOAK, "BED_SOAK", params=params,
            printer={"heater_bed": {"temperature": temperature, "target": target}},
        )[0]

    def test_skip_for_low_temperature_and_preheated_bed(self):
        output = self.render_soak({"MATERIAL": "PLA", "BED_TEMP": "60"})
        self.assertIn("Skipping bed soak - not required", output)
        self.assertNotIn("TEMPERATURE_WAIT", output)
        output = self.render_soak({"MATERIAL": "ASA", "BED_TEMP": "80"}, temperature=79.5)
        self.assertIn("bed already preheated", output)
        self.assertNotIn("TEMPERATURE_WAIT", output)

    def test_force_overrides_preheat_and_uses_material_time(self):
        output = self.render_soak(
            {"MATERIAL": "ASA", "BED_TEMP": "80", "FORCE_SOAK": "True"},
            temperature=80,
        )
        self.assertIn('TEMPERATURE_WAIT SENSOR="heater_bed" MINIMUM=79.5', output)
        self.assertIn("G4 P210000", output)

    def test_target_resolution_and_reinforced_material(self):
        output = self.render_soak({"MATERIAL": "PET-CF", "BED_TARGET_TEMP": "80"}, target=60)
        self.assertIn('MINIMUM=79.5', output)
        self.assertIn("G4 P180000", output)
        output = self.render_soak({"MATERIAL": "PETG"}, target=75)
        self.assertIn("MINIMUM=74.5", output)
        self.assertIn("G4 P120000", output)

    def test_foaming_tpu_alias(self):
        for material in ("TPU-Aero", "LW-TPU"):
            with self.subTest(material=material):
                output = self.render_soak({"MATERIAL": material, "BED_TEMP": "45", "FORCE_SOAK": "True"})
                self.assertIn("G4 P60000", output)

    def test_secondary_nylon_alias(self):
        output = self.render_soak({"MATERIAL": "CoPA", "BED_TEMP": "45", "FORCE_SOAK": "True"})
        self.assertIn("G4 P300000", output)

    def test_compact_display_messages_and_full_console(self):
        long_material = "VERY_LONG_MATERIAL_NAME"
        active = self.render_soak(
            {"MATERIAL": long_material, "BED_TEMP": "100", "FORCE_SOAK": "True"}
        )
        preheated = self.render_soak({"MATERIAL": "ASA", "BED_TEMP": "80"}, temperature=80)
        skipped = self.render_soak({"MATERIAL": "PLA", "BED_TEMP": "60"})
        expected = [
            (active, ["BED: Wait target", "BED: Soak 5.0m", "BED: Done"]),
            (preheated, ["BED: Preheated, skip"]),
            (skipped, ["BED: No soak needed"]),
        ]
        for output, display_messages in expected:
            with self.subTest(expected=display_messages):
                actual = re.findall(r"(?m)^\s*M117 ([^\n]+)", output)
                self.assertEqual(actual, display_messages)
                self.assertTrue(all(len(message) <= 20 for message in actual))
        self.assertIn(f'RESPOND TYPE=command MSG="Bed soaking for 5.0 minutes ({long_material})"', active)
        self.assertIn('RESPOND TYPE=command MSG="BED_SOAK skipped: bed already preheated', preheated)
        self.assertIn('RESPOND TYPE=command MSG="Skipping bed soak - not required', skipped)


class LinePurgeTests(unittest.TestCase):
    def test_cross_section_guard_skips_all_motion(self):
        output, messages = render(PURGE, "LINE_PURGE", printer=purge_printer(cross_section=4))
        self.assertNotIn("SAVE_GCODE_STATE", output)
        self.assertTrue(any("Purge skipped" in message for message in messages))

    def test_object_aware_straight_line_and_manual_retract(self):
        objects = [{"polygon": [[50, 60], [100, 60], [100, 100], [50, 100]]}]
        output, _ = render(PURGE, "LINE_PURGE", printer=purge_printer(objects=objects))
        self.assertIn("G0 X50.0 Y45.0", output)
        self.assertIn("G1 X100.0 E50.0", output)
        self.assertIn("G1 E-0.5000 F2100", output)
        self.assertIn("RESTORE_GCODE_STATE NAME=Prepurge_State", output)

    def test_zigzag_without_objects(self):
        output, _ = render(PURGE, "LINE_PURGE", printer=purge_printer(purge_pattern="zigzag"))
        self.assertGreater(len(re.findall(r"^\s*G1 X.* Y.* E", output, re.MULTILINE)), 1)
        self.assertIn("RESTORE_GCODE_STATE NAME=Prepurge_State", output)

    def test_firmware_retraction_emits_g10(self):
        output, _ = render(PURGE, "LINE_PURGE", printer=purge_printer(firmware=True))
        self.assertRegex(output, r"(?m)^\s*G10(?:\s|$)")

    def test_purge_motion_stays_inside_bed_edges(self):
        small_bed = purge_printer()
        small_bed["toolhead"]["axis_maximum"]["y"] = 45
        cases = [
            purge_printer(objects=[{"polygon": [[195, 60], [200, 100]]}]),
            small_bed,
            purge_printer(purge_pattern="zigzag"),
            purge_printer(objects=[{"polygon": [[60, 15], [100, 50]]}], purge_pattern="zigzag"),
            purge_printer(
                objects=[{"polygon": [[60, 200], [100, 220]]}],
                purge_pattern="zigzag", purge_margin=-1,
            ),
            purge_printer(objects=[{"polygon": [[250, 250], [260, 260]]}]),
        ]
        for printer in cases:
            with self.subTest(printer=printer):
                output, _ = render(PURGE, "LINE_PURGE", printer=printer)
                for line in output.splitlines():
                    if re.match(r"\s*G[01]\s", line):
                        for axis, value in re.findall(r"\b([XY])(-?\d+(?:\.\d+)?)", line):
                            lower = printer["toolhead"]["axis_minimum"][axis.lower()]
                            upper = printer["toolhead"]["axis_maximum"][axis.lower()]
                            self.assertGreaterEqual(float(value), lower, line)
                            self.assertLessEqual(float(value), upper, line)

    def test_purge_skips_when_line_has_no_room(self):
        printer = purge_printer(objects=[{"polygon": [[250, 250], [260, 260]]}])
        output, messages = render(PURGE, "LINE_PURGE", printer=printer)
        self.assertNotIn("SAVE_GCODE_STATE", output)
        self.assertTrue(any("No safe purge line space" in message for message in messages))


class CaselightTests(unittest.TestCase):
    def test_core_effects_generate_valid_levels_and_restore_brightness(self):
        for macro in (
            "HEARTBEAT_CASELIGHT", "FADE_CASELIGHT", "WAVE_CASELIGHT",
            "WAVE_SMOOTH_CASELIGHT", "PULSE_CASELIGHT",
        ):
            with self.subTest(macro=macro):
                output, _ = render(CORE, macro, params={"PULSES": "1", "BEATS": "1", "DURATION": "1000"})
                levels = [float(value) for value in re.findall(r"SET_PIN PIN=caselight VALUE=([0-9.]+)", output)]
                self.assertGreater(len(levels), 1)
                self.assertTrue(all(0 <= level <= 1 for level in levels))
                self.assertEqual(levels[-1], 1)

    def test_all_sequences_reference_known_effects_and_finish_at_expected_level(self):
        core_names = {section.removeprefix("gcode_macro ") for section in load_config(CORE).sections()}
        for section in load_config(SEQUENCES).sections():
            macro = section.removeprefix("gcode_macro ")
            with self.subTest(macro=macro):
                output, _ = render(SEQUENCES, macro)
                calls = re.findall(r"(?m)^\s*([A-Z_]+_CASELIGHT)\b", output)
                self.assertTrue(calls)
                self.assertTrue(set(calls) <= core_names)
                levels = re.findall(r"SET_PIN PIN=caselight VALUE=([0-9.]+)", output)
                self.assertEqual(float(levels[-1]), 0.2 if macro == "WIND_DOWN_LIGHTS" else 1)


class CleanNozzleTests(unittest.TestCase):
    def test_unconfirmed_brush_skips_wipe_with_message(self):
        printer = clean_printer(homed="", temperature=20)
        printer["gcode_macro CLEAN_NOZZLE"] = variables(CLEAN, "CLEAN_NOZZLE")
        printer["gcode_macro CLEAN_NOZZLE"]["passes"] = 0
        output, messages = render(CLEAN, "CLEAN_NOZZLE", printer=printer)
        self.assertEqual(output.strip(), "")
        self.assertEqual(len(messages), 1)
        self.assertIn("Wipe skipped", messages[0])
        self.assertIn("variable_brush_configured", messages[0])

    def test_invalid_brush_confirmation_is_rejected(self):
        for value in (2, "yes"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "variable_brush_configured"):
                    render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(brush_configured=value))

    def test_compact_display_messages_and_full_console(self):
        output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(homed="", temperature=20))
        cooling, _ = render(CLEAN, "_CLEAN_NOZZLE_COOL", printer=clean_printer(temperature=180))
        self.assertEqual(
            re.findall(r"(?m)^\s*M117 ([^\n]+)", output),
            ["WIPE: Home before", "WIPE: Heating", "WIPE: Wiping", "WIPE: Home after", "WIPE: Done"],
        )
        self.assertEqual(re.findall(r"(?m)^\s*M117 ([^\n]+)", cooling), ["WIPE: Cooling"])
        for message in re.findall(r"(?m)^\s*M117 ([^\n]+)", output + cooling):
            self.assertLessEqual(len(message), 20)
        self.assertIn('RESPOND MSG="CLEAN_NOZZLE: Heating nozzle to 180.0 C"', output)
        self.assertIn('RESPOND MSG="CLEAN_NOZZLE: Wipe complete"', output)
        self.assertIn('RESPOND MSG="CLEAN_NOZZLE: Cooling nozzle to 150.0 C"', cooling)

    def test_cold_unhomed_printer_checks_before_wiping(self):
        output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(homed="", temperature=20))
        self.assertIn("G28", output)
        self.assertIn("M109 S180.0", output)
        self.assertIn("_CLEAN_NOZZLE_CHECK_HOMED", output)
        self.assertIn("_CLEAN_NOZZLE_CHECK_TEMP", output)
        self.assertIn("_CLEAN_NOZZLE_CHECK_POSITION", output)
        self.assertIn("RESTORE_GCODE_STATE NAME=CLEAN_NOZZLE_STATE", output)

    def test_each_pass_returns_to_begin_before_cleanup(self):
        for passes, state in ((1, "standby"), (4, "paused")):
            with self.subTest(passes=passes, state=state):
                printer = clean_printer(
                    passes=passes, state=state, begin_z=1.5, end_z=2.0
                )
                output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=printer)
                wipe = output.split("_CLEAN_NOZZLE_CHECK_POSITION", 1)[1]
                wipe = wipe.split("M104 S0", 1)[0]
                wipe = wipe.split('RESPOND MSG="CLEAN_NOZZLE: Wipe complete"', 1)[0]
                moves = re.findall(r"(?m)^\s*(G1 X[^\n]+)", wipe)
                self.assertEqual(
                    moves,
                    ["G1 X-6.5 Y150 Z2.0 F10000", "G1 X-6.5 Y199.0 Z1.5 F10000"] * passes,
                )

    def test_optional_patterns_stay_inside_brush_and_return_to_begin(self):
        paths = (
            (-6.5, 199, -6.5, 150),
            (30, 50, 80, 50),
            (80, 100, 30, 50),
        )
        for pattern in ("zigzag", "random"):
            for begin_x, begin_y, end_x, end_y in paths:
                with self.subTest(pattern=pattern, path=(begin_x, begin_y, end_x, end_y)):
                    printer = clean_printer(
                        wipe_pattern=pattern, brush_width=6, zigzag_segments=8,
                        passes=3 if pattern == "random" else 2,
                        begin_x=begin_x, begin_y=begin_y, begin_z=1,
                        end_x=end_x, end_y=end_y, end_z=3,
                    )
                    choices = [0, -999, 1000, 999, 1000, -999, 0, 999, 23, -999, 777, 999]
                    with patch("jinja2.filters.random.choice", side_effect=choices):
                        output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=printer)
                    self.assertLess(output.index("_CLEAN_NOZZLE_CHECK_FRAME"), output.index("G1 Z"))
                    wipe = output.split("_CLEAN_NOZZLE_CHECK_POSITION", 1)[1]
                    wipe = wipe.split("M104 S0", 1)[0]
                    points = [
                        tuple(map(float, match))
                        for match in re.findall(r"(?m)^\s*G1 X(\S+) Y(\S+) Z(\S+) F", wipe)
                    ]
                    self.assertEqual(len(points), 32 if pattern == "zigzag" else 7)
                    dx, dy = end_x - begin_x, end_y - begin_y
                    length_sq = dx * dx + dy * dy
                    length = length_sq ** 0.5
                    for x, y, z in points:
                        along = ((x - begin_x) * dx + (y - begin_y) * dy) / length_sq
                        across = ((x - begin_x) * -dy + (y - begin_y) * dx) / length
                        self.assertGreaterEqual(along, -1e-9)
                        self.assertLessEqual(along, 1 + 1e-9)
                        self.assertLessEqual(abs(across), 3 + 1e-9)
                        self.assertAlmostEqual(z, 1 + 2 * along, places=7)
                        self.assertTrue(-10 <= x <= 250 and 0 <= y <= 250 and 0 <= z <= 250)
                    self.assertEqual(points[-1], (begin_x, begin_y, 1))
                    if pattern == "random":
                        self.assertLess(points[0][2], points[1][2])
                        self.assertGreater(points[2][2], points[3][2])
                        self.assertTrue(1 < points[4][2] < points[5][2] < 3)
                    else:
                        self.assertEqual(len(re.findall(r"(?m)^\s*G4 P30", wipe)), 3)

    def test_optional_pattern_configuration_is_validated(self):
        cases = (
            {"wipe_pattern": "unknown"},
            {"brush_width": -1},
            {"brush_width": float("nan")},
            {"brush_width": float("inf")},
            {"brush_width": "invalid"},
            {"wipe_pattern": "random", "brush_width": 0},
            {"wipe_pattern": "random", "brush_width": 8},
            {"wipe_pattern": "random", "brush_width": 2, "end_y": 199},
            {"wipe_pattern": "zigzag", "brush_width": 2, "zigzag_segments": 1},
            {"wipe_pattern": "zigzag", "brush_width": 2, "zigzag_segments": 8.5},
            {"wipe_pattern": "zigzag", "brush_width": 2, "zigzag_segments": 101},
            {"wipe_pattern": "zigzag", "brush_width": 2, "zigzag_segments": 100, "passes": 11},
        )
        for overrides in cases:
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(**overrides))

    def test_optional_patterns_reject_shifted_gcode_frame(self):
        printer = clean_printer()
        render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        for axis in ("x", "y", "z"):
            with self.subTest(axis=axis):
                printer = clean_printer()
                printer["gcode_move"]["gcode_position"][axis] = 0.1
                with self.assertRaisesRegex(ValueError, "positions are shifted"):
                    render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        printer = clean_printer()
        printer["gcode_move"]["gcode_position"]["x"] = float("nan")
        with self.assertRaisesRegex(ValueError, "positions are shifted"):
            render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer())
        self.assertNotIn("_CLEAN_NOZZLE_CHECK_FRAME", output)

    def test_optional_patterns_allow_small_z_shifts_only_within_travel_limits(self):
        for shift in (-0.05, -0.04, 0.04, 0.05):
            with self.subTest(shift=shift):
                printer = clean_printer()
                printer["gcode_move"]["position"]["z"] = 64.08
                printer["gcode_move"]["gcode_position"]["z"] = 64.08 - shift
                render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        for shift in (-0.0501, 0.0501):
            with self.subTest(shift=shift):
                printer = clean_printer()
                printer["gcode_move"]["position"]["z"] = shift
                with self.assertRaisesRegex(ValueError, "positions are shifted"):
                    render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        for axis in ("x", "y"):
            with self.subTest(axis=axis):
                printer = clean_printer()
                printer["gcode_move"]["position"][axis] = 0.04
                with self.assertRaisesRegex(ValueError, "positions are shifted"):
                    render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)
        for settings, shift in (
            ({"begin_z": 0}, -0.04),
            ({"end_z": 0}, -0.04),
            ({"safe_travel_z": 250}, 0.04),
        ):
            with self.subTest(settings=settings, shift=shift):
                printer = clean_printer(**settings)
                printer["gcode_move"]["position"]["z"] = shift
                with self.assertRaisesRegex(ValueError, "outside the printer's travel limits"):
                    render(CLEAN, "_CLEAN_NOZZLE_CHECK_FRAME", printer=printer)

    def test_active_print_skips_powerdown_and_homing(self):
        for state in ("printing", "paused"):
            with self.subTest(state=state):
                output, _ = render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(state=state))
                self.assertNotIn("M104 S0", output)
                self.assertNotIn("_CLEAN_NOZZLE_COOL", output)
                self.assertNotIn("\nG28", output)

    def test_rejects_unsafe_inputs(self):
        for overrides in ({"passes": 0}, {"safe_travel_z": 300}, {"position_tolerance": 0}):
            with self.subTest(overrides=overrides):
                with self.assertRaises(ValueError):
                    render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(**overrides))

    def test_low_wipe_temperature_error_shows_temperatures(self):
        with self.assertRaisesRegex(ValueError, r"140\.0 C.*150\.0 C.*WIPE_TEMP"):
            render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(), params={"WIPE_TEMP": "140"})
        with self.assertRaisesRegex(ValueError, r"140\.0 C.*150\.0 C.*variable_wipe_temp"):
            render(CLEAN, "CLEAN_NOZZLE", printer=clean_printer(wipe_temp=140))

    def test_verification_helpers_reject_incomplete_operations(self):
        printer = clean_printer(homed="", temperature=20)
        for macro, params in (
            ("_CLEAN_NOZZLE_CHECK_HOMED", {}),
            ("_CLEAN_NOZZLE_CHECK_TEMP", {"MIN": "150"}),
            ("_CLEAN_NOZZLE_CHECK_POSITION", {"X": "0", "Y": "0", "Z": "0", "TOLERANCE": "0.5"}),
        ):
            with self.subTest(macro=macro):
                with self.assertRaises(ValueError):
                    render(CLEAN, macro, printer=printer, params=params)

    def test_cooling_preserves_fan_and_optional_heater_target(self):
        output, _ = render(
            CLEAN, "_CLEAN_NOZZLE_COOL",
            printer=clean_printer(temperature=180), params={"POWERDOWN_AFTER_WIPE": "0"},
        )
        self.assertIn("M104 S150.0", output)
        self.assertIn("TEMPERATURE_WAIT SENSOR=extruder MAXIMUM=150.0", output)
        self.assertIn("M106 S102", output)


if __name__ == "__main__":
    unittest.main()
