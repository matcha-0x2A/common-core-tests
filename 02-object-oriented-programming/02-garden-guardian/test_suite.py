import contextlib
import importlib
import io
import unittest


class TestGardenGuardian(unittest.TestCase):
    """Unit test suite for 02-garden-guardian."""

    def test_ex0_input_temperature(self):
        m = importlib.import_module("ex0.ft_first_exception")
        self.assertEqual(m.input_temperature("25"), 25)
        self.assertEqual(m.input_temperature("0"), 0)
        self.assertEqual(m.input_temperature("-10"), -10)
        with self.assertRaises(ValueError):
            m.input_temperature("abc")

    def test_ex0_test_temperature_runs(self):
        m = importlib.import_module("ex0.ft_first_exception")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.test_temperature()
        out = buf.getvalue()
        self.assertIn("25", out)
        self.assertIn("abc", out)

    def test_ex1_input_temperature_bounds(self):
        m = importlib.import_module("ex1.ft_raise_exception")
        self.assertEqual(m.input_temperature("0"), 0)
        self.assertEqual(m.input_temperature("25"), 25)
        self.assertEqual(m.input_temperature("40"), 40)
        for bad in ("abc", "41", "100", "-1", "-50"):
            with self.assertRaises(ValueError):
                m.input_temperature(bad)

    def test_ex1_test_temperature_runs(self):
        m = importlib.import_module("ex1.ft_raise_exception")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.test_temperature()
        out = buf.getvalue()
        for token in ("25", "abc", "100", "-50"):
            self.assertIn(token, out)

    def test_ex2_garden_operations(self):
        m = importlib.import_module("ex2.ft_different_errors")
        with self.assertRaises(ValueError):
            m.garden_operations(0)
        with self.assertRaises(ZeroDivisionError):
            m.garden_operations(1)
        with self.assertRaises(FileNotFoundError):
            m.garden_operations(2)
        with self.assertRaises(TypeError):
            m.garden_operations(3)
        self.assertIsNone(m.garden_operations(4))
        self.assertIsNone(m.garden_operations(99))

    def test_ex2_test_error_types_runs(self):
        m = importlib.import_module("ex2.ft_different_errors")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.test_error_types()
        out = buf.getvalue()
        for err_name in (
            "ValueError",
            "ZeroDivisionError",
            "FileNotFoundError",
            "TypeError",
        ):
            self.assertIn(err_name, out)

    def test_ex3_custom_exception_hierarchy(self):
        m = importlib.import_module("ex3.ft_custom_errors")
        self.assertTrue(issubclass(m.GardenError, Exception))
        self.assertTrue(issubclass(m.PlantError, m.GardenError))
        self.assertTrue(issubclass(m.WaterError, m.GardenError))

        for cls in (m.GardenError, m.PlantError, m.WaterError):
            self.assertTrue(str(cls()))
            self.assertEqual(str(cls("custom msg")), "custom msg")

        with self.assertRaises(m.PlantError):
            m.raise_plant_error()
        with self.assertRaises(m.GardenError):
            m.raise_plant_error()
        with self.assertRaises(m.WaterError):
            m.raise_water_error()
        with self.assertRaises(m.GardenError):
            m.raise_water_error()

    def test_ex3_demo_runs(self):
        m = importlib.import_module("ex3.ft_custom_errors")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.test_custom_errors()
        out = buf.getvalue()
        self.assertIn("PlantError", out)
        self.assertIn("WaterError", out)
        self.assertIn("GardenError", out)

    def test_ex4_water_plant(self):
        m = importlib.import_module("ex4.ft_finally_block")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.water_plant("Tomato")
        self.assertIn("Tomato", buf.getvalue())

        for invalid in ("lettuce", "", "TOMATO"):
            with self.assertRaises(m.PlantError):
                m.water_plant(invalid)

    def test_ex4_finally_cleanup_valid_and_invalid(self):
        m = importlib.import_module("ex4.ft_finally_block")

        valid_buf = io.StringIO()
        with contextlib.redirect_stdout(valid_buf):
            m.test_watering_system(["Tomato", "Lettuce"])
        valid_out = valid_buf.getvalue()
        self.assertIn("Opening", valid_out)
        self.assertIn("Tomato", valid_out)
        self.assertIn("Lettuce", valid_out)
        self.assertIn("Closing", valid_out)

        invalid_buf = io.StringIO()
        with contextlib.redirect_stdout(invalid_buf):
            m.test_watering_system(["Tomato", "lettuce", "Carrots"])
        invalid_out = invalid_buf.getvalue()
        self.assertIn("Opening", invalid_out)
        self.assertIn("Tomato", invalid_out)
        self.assertIn("lettuce", invalid_out)
        self.assertNotIn("Watering Carrots", invalid_out)
        self.assertIn("Closing", invalid_out)

        default_buf = io.StringIO()
        with contextlib.redirect_stdout(default_buf):
            m.test_watering_system()
        default_out = default_buf.getvalue()
        self.assertIn("Opening", default_out)
        self.assertIn("Closing", default_out)


if __name__ == "__main__":
    unittest.main()
