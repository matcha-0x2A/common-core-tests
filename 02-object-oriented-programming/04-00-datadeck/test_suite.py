import contextlib
import io
import unittest

import battle
import capacitor
import ex0
import ex1
import ex2
import tournament
from ex0.creatures import Creature
from ex0.factories import CreatureFactory
from ex1.capabilities import HealCapability, TransformCapability
from ex2.strategies import (
    AggressiveStrategy,
    BattleStrategy,
    DefensiveStrategy,
    InvalidStrategyError,
    NormalStrategy,
)


class TestEx0Factories(unittest.TestCase):
    """Tests for ex0 abstract creatures, factories, and battle script."""

    def test_ex0_exposes_only_factories(self):
        self.assertIn("FlameFactory", ex0.__all__)
        self.assertIn("AquaFactory", ex0.__all__)
        for hidden in ("Flameling", "Pyrodon", "Aquabub", "Torragon"):
            self.assertNotIn(hidden, ex0.__all__)
            self.assertFalse(hasattr(ex0, hidden))

    def test_abstract_classes_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Creature("Test", "Normal")  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            CreatureFactory()  # type: ignore[abstract]

    def test_flame_factory_creatures(self):
        factory = ex0.FlameFactory()
        self.assertIsInstance(factory, CreatureFactory)

        base = factory.create_base()
        evolved = factory.create_evolved()

        self.assertIsInstance(base, Creature)
        self.assertIsInstance(evolved, Creature)
        self.assertEqual(base.name, "Flameling")
        self.assertEqual(evolved.name, "Pyrodon")
        self.assertIn("Flameling", base.describe())
        self.assertIn("Fire", base.describe())
        self.assertIn("Pyrodon", evolved.describe())
        self.assertTrue(base.attack())
        self.assertTrue(evolved.attack())

    def test_aqua_factory_creatures(self):
        factory = ex0.AquaFactory()
        self.assertIsInstance(factory, CreatureFactory)

        base = factory.create_base()
        evolved = factory.create_evolved()

        self.assertIsInstance(base, Creature)
        self.assertIsInstance(evolved, Creature)
        self.assertEqual(base.name, "Aquabub")
        self.assertEqual(evolved.name, "Torragon")
        self.assertIn("Aquabub", base.describe())
        self.assertIn("Water", base.describe())
        self.assertIn("Torragon", evolved.describe())
        self.assertTrue(base.attack())
        self.assertTrue(evolved.attack())

    def test_battle_script_runs(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            battle.main()
        output = buf.getvalue()
        for name in ("Flameling", "Pyrodon", "Aquabub", "Torragon"):
            self.assertIn(name, output)


class TestEx1Capabilities(unittest.TestCase):
    """Tests for ex1 capabilities, creatures, factories, and capacitor."""

    def test_ex1_exposes_only_factories(self):
        self.assertIn("HealingCreatureFactory", ex1.__all__)
        self.assertIn("TransformCreatureFactory", ex1.__all__)
        for hidden in ("Sproutling", "Bloomelle", "Shiftling", "Morphagon"):
            self.assertNotIn(hidden, ex1.__all__)
            self.assertFalse(hasattr(ex1, hidden))

    def test_capabilities_do_not_inherit_creature(self):
        self.assertFalse(issubclass(HealCapability, Creature))
        self.assertFalse(issubclass(TransformCapability, Creature))
        with self.assertRaises(TypeError):
            HealCapability()  # type: ignore[abstract]
        with self.assertRaises(TypeError):
            TransformCapability()  # type: ignore[abstract]

    def test_healing_factory_creatures(self):
        factory = ex1.HealingCreatureFactory()
        self.assertIsInstance(factory, CreatureFactory)

        for creature, expected_name in (
            (factory.create_base(), "Sproutling"),
            (factory.create_evolved(), "Bloomelle"),
        ):
            self.assertIsInstance(creature, Creature)
            self.assertIsInstance(creature, HealCapability)
            self.assertEqual(creature.name, expected_name)
            self.assertIn(expected_name, creature.describe())
            self.assertTrue(creature.attack())
            self.assertTrue(creature.heal())

    def test_transform_factory_state_and_attack(self):
        factory = ex1.TransformCreatureFactory()
        self.assertIsInstance(factory, CreatureFactory)

        for creature, expected_name in (
            (factory.create_base(), "Shiftling"),
            (factory.create_evolved(), "Morphagon"),
        ):
            self.assertIsInstance(creature, Creature)
            self.assertIsInstance(creature, TransformCapability)
            self.assertEqual(creature.name, expected_name)
            self.assertFalse(creature.transformed)

            normal_attack = creature.attack()
            transform_msg = creature.transform()
            self.assertTrue(creature.transformed)
            self.assertTrue(transform_msg)

            transformed_attack = creature.attack()
            self.assertNotEqual(normal_attack, transformed_attack)

            revert_msg = creature.revert()
            self.assertFalse(creature.transformed)
            self.assertTrue(revert_msg)
            self.assertEqual(creature.attack(), normal_attack)

    def test_capacitor_script_runs(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            capacitor.main()
        output = buf.getvalue()
        for name in ("Sproutling", "Bloomelle", "Shiftling", "Morphagon"):
            self.assertIn(name, output)


class TestEx2Strategies(unittest.TestCase):
    """Tests for ex2 battle strategies and tournament script."""

    def setUp(self):
        self.flame = ex0.FlameFactory().create_base()
        self.aqua = ex0.AquaFactory().create_base()
        self.healer = ex1.HealingCreatureFactory().create_base()
        self.transformer = ex1.TransformCreatureFactory().create_base()
        self.normal = NormalStrategy()
        self.aggressive = AggressiveStrategy()
        self.defensive = DefensiveStrategy()

    def test_strategy_abstract_and_exports(self):
        self.assertIn("BattleStrategy", ex2.__all__)
        self.assertIn("NormalStrategy", ex2.__all__)
        self.assertIn("AggressiveStrategy", ex2.__all__)
        self.assertIn("DefensiveStrategy", ex2.__all__)
        with self.assertRaises(TypeError):
            BattleStrategy()  # type: ignore[abstract]

    def test_normal_strategy(self):
        for creature in (self.flame, self.aqua, self.healer, self.transformer):
            self.assertTrue(self.normal.is_valid(creature))
            actions = self.normal.act(creature)
            self.assertEqual(len(actions), 1)
            self.assertIn(creature.name, actions[0])

    def test_aggressive_strategy_validation_and_actions(self):
        self.assertTrue(self.aggressive.is_valid(self.transformer))
        self.assertFalse(self.aggressive.is_valid(self.flame))
        self.assertFalse(self.aggressive.is_valid(self.healer))

        actions = self.aggressive.act(self.transformer)
        self.assertEqual(len(actions), 3)
        self.assertFalse(self.transformer.transformed)

        with self.assertRaises(InvalidStrategyError):
            self.aggressive.act(self.flame)
        with self.assertRaises(InvalidStrategyError):
            self.aggressive.act(self.healer)

    def test_defensive_strategy_validation_and_actions(self):
        self.assertTrue(self.defensive.is_valid(self.healer))
        self.assertFalse(self.defensive.is_valid(self.flame))
        self.assertFalse(self.defensive.is_valid(self.transformer))

        actions = self.defensive.act(self.healer)
        self.assertEqual(len(actions), 2)

        with self.assertRaises(InvalidStrategyError):
            self.defensive.act(self.flame)
        with self.assertRaises(InvalidStrategyError):
            self.defensive.act(self.transformer)

    def test_tournament_round_robin_and_error_handling(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tournament.battle([
                (ex0.FlameFactory(), self.normal),
                (ex1.HealingCreatureFactory(), self.defensive),
            ])
        out_ok = buf.getvalue()
        self.assertIn("Flameling", out_ok)
        self.assertIn("Sproutling", out_ok)
        self.assertNotIn("error", out_ok.lower())

        buf_err = io.StringIO()
        with contextlib.redirect_stdout(buf_err):
            tournament.battle([
                (ex0.FlameFactory(), self.aggressive),
                (ex1.HealingCreatureFactory(), self.defensive),
            ])
        out_err = buf_err.getvalue()
        self.assertIn("Flameling", out_err)
        self.assertIn("abort", out_err.lower())

    def test_tournament_script_runs(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tournament.main()
        output = buf.getvalue()
        for name in ("Flameling", "Aquabub", "Sproutling", "Shiftling"):
            self.assertIn(name, output)


if __name__ == "__main__":
    unittest.main()
