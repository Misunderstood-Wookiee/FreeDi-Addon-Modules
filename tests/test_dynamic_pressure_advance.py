import re
import unittest
from pathlib import Path

from jinja2 import Environment


ROOT = Path(__file__).resolve().parents[1]
MACRO = ROOT / "Modules" / "Dynamic Pressure Advance" / "dynamic_pressure_advance_module.cfg"


class DynamicPressureAdvanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = MACRO.read_text(encoding="utf-8")
        source = source.split("[gcode_macro DYNAMIC_PRESSURE_ADVANCE]", 1)[1]
        source = source.split("[gcode_macro ADAPTIVE_PRESSURE_ADVANCE]", 1)[0]
        cls.template = Environment(
            variable_start_string="{", variable_end_string="}"
        ).from_string(source)

    def render(self, **params):
        messages = []
        output = self.template.render(params=params, action_respond_info=messages.append)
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
                self.assertIn(f"M117 PA:{expected[0]}M ST:{expected[1]}M", output)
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
        self.assertIn("M117 PA:0.050S ST:0.030M", output)

        values, messages, output = self.render(
            MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE="0.05", FORCE_PA="True"
        )
        self.assertEqual(values, ("0.034", "0.030"))
        self.assertIn("M117 PA:0.034M! ST:0.030M", output)
        self.assertTrue(any("material default forced" in msg for msg in messages))

        for invalid in ("0", "0.005", "invalid", "nan", "0.501"):
            with self.subTest(invalid=invalid):
                values, messages, output = self.render(
                    MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE=invalid
                )
                self.assertEqual(values, ("0.034", "0.030"))
                self.assertTrue(any("from slicer" in msg and "fallback" in msg for msg in messages))
                self.assertIn("M117 PA:0.034F ST:0.030M", output)

        values, messages, output = self.render(
            MATERIAL="ASA", NOZZLE="0.6", PRESSURE_ADVANCE="invalid", FORCE_PA="True"
        )
        self.assertEqual(values, ("0.034", "0.030"))
        self.assertIn("M117 PA:0.034M! ST:0.030M", output)
        self.assertTrue(any("material default forced" in msg for msg in messages))
        self.assertFalse(any("Invalid PRESSURE_ADVANCE" in msg for msg in messages))

        values, messages, _ = self.render(MATERIAL="PLA", PRESSURE_ADVANCE="0.30")
        self.assertEqual(values, ("0.300", "0.040"))
        self.assertTrue(any("High PRESSURE_ADVANCE" in msg for msg in messages))

    def test_compact_display_sources(self):
        cases = [
            ({"MATERIAL": "ASA", "NOZZLE": "0.6"},
             "PA:0.034M ST:0.030M"),
            ({"PRESSURE_ADVANCE": "0.05", "SMOOTH_TIME": "0.025"},
             "PA:0.050S ST:0.025S"),
            ({"MATERIAL": "ASA", "PRESSURE_ADVANCE": "0", "FORCE_PA": "True"},
             "PA:0.040M! ST:0.030M"),
            ({"MATERIAL": "ASA", "NOZZLE": "0.6", "PRESSURE_ADVANCE": "0"},
             "PA:0.034F ST:0.030M"),
            ({"MATERIAL": "ASA", "SMOOTH_TIME": "0.005"},
             "PA:0.040M ST:0.015S"),
        ]
        for params, expected in cases:
            with self.subTest(params=params):
                _, _, output = self.render(**params)
                self.assertIn("M117 " + expected + "\n", output)
                self.assertLessEqual(len(expected), 20)

        _, messages, _ = self.render(MATERIAL="ASA", NOZZLE="0.6")
        self.assertIn(
            "Pressure Advance set to: 0.034 source: material default nozzle: 0.6; "
            "smooth time: 0.030 source: material default",
            messages,
        )


if __name__ == "__main__":
    unittest.main()
