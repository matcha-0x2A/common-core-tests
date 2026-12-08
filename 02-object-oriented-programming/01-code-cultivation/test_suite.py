import contextlib
import io
import runpy
import unittest


class TestCodeCultivation(unittest.TestCase):
    """Suite de tests unitaires pour 01-code-cultivation."""

    def test_ex0_garden_intro(self):
        """Vérifie l'exécution et l'affichage de ex0.ft_garden_intro."""
        captured = io.StringIO()
        try:
            with contextlib.redirect_stdout(captured):
                runpy.run_module("ex0.ft_garden_intro", run_name="__main__")
        except ModuleNotFoundError:
            self.skipTest("ex0.ft_garden_intro not yet implemented")

        output = captured.getvalue()
        self.assertIn("=== Welcome to My Garden ===", output)
        self.assertIn("=== End of Program ===", output)
        self.assertIn("Plant:", output)
        self.assertIn("Height:", output)
        self.assertIn("Age:", output)

    def test_ex1_garden_data(self):
        """Vérifie la classe Plant et l'affichage de ex1.ft_garden_data."""
        captured = io.StringIO()
        try:
            with contextlib.redirect_stdout(captured):
                ns = runpy.run_module("ex1.ft_garden_data", run_name="__main__")
        except ModuleNotFoundError:
            self.skipTest("ex1.ft_garden_data not yet implemented")

        plant_cls = ns.get("Plant")
        self.assertIsNotNone(plant_cls, "Le module doit exposer 'Plant'")
        plant = plant_cls("rose", 25, 30)
        self.assertEqual(str(plant), "Rose: 25cm, 30 days old")

        output = captured.getvalue()
        self.assertIn("=== Garden Plant Registry ===", output)
        self.assertIn("Rose: 25cm, 30 days old", output)
        self.assertIn("Sunflower: 80cm, 45 days old", output)
        self.assertIn("Cactus: 15cm, 120 days old", output)


if __name__ == '__main__':
    unittest.main()
