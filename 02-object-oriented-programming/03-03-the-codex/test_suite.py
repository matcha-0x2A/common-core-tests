from pathlib import Path
import subprocess
import sys
import unittest

import alchemy
import alchemy.elements
import alchemy.grimoire
import alchemy.potions
import alchemy.transmutation
import alchemy.transmutation.recipes
import elements

TARGET_DIR = Path(alchemy.__file__).resolve().parent.parent


class TestTheCodex(unittest.TestCase):
    """Suite de tests unitaires pour 03-03-the-codex."""

    def _run_script(self, script_name: str) -> subprocess.CompletedProcess[str]:
        script_path = TARGET_DIR / script_name
        return subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(TARGET_DIR),
            capture_output=True,
            text=True,
        )

    def test_root_elements(self) -> None:
        self.assertEqual(elements.create_fire(), "Fire element created")
        self.assertEqual(elements.create_water(), "Water element created")

    def test_alchemy_elements(self) -> None:
        self.assertEqual(alchemy.elements.create_earth(), "Earth element created")
        self.assertEqual(alchemy.elements.create_air(), "Air element created")

    def test_alchemy_package_interface(self) -> None:
        self.assertEqual(alchemy.create_air(), "Air element created")
        self.assertFalse(hasattr(alchemy, "create_earth"))
        with self.assertRaises(AttributeError):
            getattr(alchemy, "create_earth")

    def test_potions_and_heal_alias(self) -> None:
        healing = alchemy.potions.healing_potion()
        strength = alchemy.potions.strength_potion()
        self.assertIn("Earth element created", healing)
        self.assertIn("Air element created", healing)
        self.assertIn("Fire element created", strength)
        self.assertIn("Water element created", strength)
        self.assertEqual(alchemy.heal(), healing)
        self.assertEqual(alchemy.strength_potion(), strength)

    def test_transmutation_recipes(self) -> None:
        expected = alchemy.transmutation.recipes.lead_to_gold()
        self.assertIn("Air element created", expected)
        self.assertIn("Fire element created", expected)
        self.assertIn("Water element created", expected)
        self.assertEqual(alchemy.transmutation.lead_to_gold(), expected)

    def test_light_grimoire(self) -> None:
        allowed = alchemy.grimoire.light_spell_allowed_ingredients()
        for elem in ("earth", "air", "fire", "water"):
            self.assertIn(elem, allowed)

        valid = alchemy.grimoire.validate_ingredients("Earth, wind and fire")
        self.assertIn("VALID", valid)
        self.assertNotIn("INVALID", valid)

        invalid = alchemy.grimoire.validate_ingredients("shadow, dust")
        self.assertIn("INVALID", invalid)

        recorded = alchemy.grimoire.light_spell_record(
            "Fantasy",
            "Earth, wind and fire",
        )
        self.assertIn("recorded", recorded.lower())
        self.assertIn("Fantasy", recorded)
        self.assertIn("VALID", recorded)

        rejected = alchemy.grimoire.light_spell_record("Void", "shadow, dust")
        self.assertIn("rejected", rejected.lower())
        self.assertIn("Void", rejected)
        self.assertIn("INVALID", rejected)

    def test_dark_grimoire_circular_import(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-c",
                "from alchemy.grimoire.dark_spellbook import dark_spell_record",
            ],
            cwd=str(TARGET_DIR),
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("ImportError", proc.stderr)
        self.assertIn("circular import", proc.stderr.lower())

    def test_scripts_succeed(self) -> None:
        expectations = {
            "ft_alembic_0.py": ["Fire element created"],
            "ft_alembic_1.py": ["Water element created"],
            "ft_alembic_2.py": ["Earth element created"],
            "ft_alembic_3.py": ["Air element created"],
            "ft_alembic_4.py": ["Air element created", "AttributeError"],
            "ft_alembic_5.py": ["Air element created"],
            "ft_distillation_0.py": [
                "Strength potion",
                "Healing potion",
            ],
            "ft_distillation_1.py": [
                "Strength potion",
                "Healing potion",
            ],
            "ft_transmutation_0.py": ["Lead to Gold"],
            "ft_transmutation_1.py": ["Lead to Gold"],
            "ft_transmutation_2.py": ["Lead to Gold"],
            "ft_kaboom_0.py": ["Fantasy", "VALID"],
        }
        for script_name, markers in expectations.items():
            with self.subTest(script=script_name):
                proc = self._run_script(script_name)
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)
                for marker in markers:
                    self.assertIn(marker, proc.stdout)

    def test_kaboom_1_raises_circular_import(self) -> None:
        proc = self._run_script("ft_kaboom_1.py")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("ImportError", proc.stderr)
        self.assertIn("circular import", proc.stderr.lower())


if __name__ == "__main__":
    unittest.main()
