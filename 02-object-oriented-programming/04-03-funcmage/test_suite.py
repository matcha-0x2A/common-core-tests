import contextlib
import importlib
import io
import unittest


class TestLambdaSpells(unittest.TestCase):
    """Tests for ex0/lambda_spells.py."""

    @classmethod
    def setUpClass(cls):
        cls.mod = importlib.import_module("ex0.lambda_spells")

    def test_artifact_sorter_descending(self):
        artifacts = [
            {"name": "Crystal Orb", "power": 85, "type": "focus"},
            {"name": "Fire Staff", "power": 92, "type": "weapon"},
            {"name": "Shadow Cloak", "power": 64, "type": "armor"},
        ]
        result = self.mod.artifact_sorter(artifacts)
        self.assertEqual(
            [a["name"] for a in result],
            ["Fire Staff", "Crystal Orb", "Shadow Cloak"],
        )
        # Original list should not be mutated in place
        self.assertEqual(artifacts[0]["name"], "Crystal Orb")

    def test_artifact_sorter_empty(self):
        self.assertEqual(self.mod.artifact_sorter([]), [])

    def test_power_filter(self):
        mages = [
            {"name": "Alex", "power": 78, "element": "fire"},
            {"name": "Jordan", "power": 95, "element": "lightning"},
            {"name": "Riley", "power": 52, "element": "ice"},
        ]
        filtered = self.mod.power_filter(mages, 78)
        self.assertEqual([m["name"] for m in filtered], ["Alex", "Jordan"])
        self.assertEqual(self.mod.power_filter(mages, 100), [])

    def test_spell_transformer(self):
        spells = ["fireball", "heal", "shield"]
        self.assertEqual(
            self.mod.spell_transformer(spells),
            ["* fireball *", "* heal *", "* shield *"],
        )
        self.assertEqual(self.mod.spell_transformer([]), [])

    def test_mage_stats(self):
        mages = [
            {"name": "A", "power": 10, "element": "fire"},
            {"name": "B", "power": 25, "element": "water"},
            {"name": "C", "power": 40, "element": "earth"},
        ]
        stats = self.mod.mage_stats(mages)
        self.assertEqual(stats["max_power"], 40)
        self.assertEqual(stats["min_power"], 10)
        self.assertEqual(stats["avg_power"], 25.0)

    def test_mage_stats_rounding(self):
        mages = [
            {"name": "A", "power": 1, "element": "fire"},
            {"name": "B", "power": 2, "element": "water"},
            {"name": "C", "power": 2, "element": "earth"},
        ]
        stats = self.mod.mage_stats(mages)
        self.assertEqual(stats["avg_power"], 1.67)

    def test_mage_stats_empty(self):
        stats = self.mod.mage_stats([])
        self.assertEqual(
            stats,
            {"max_power": 0, "min_power": 0, "avg_power": 0.0},
        )


class TestHigherMagic(unittest.TestCase):
    """Tests for ex1/higher_magic.py."""

    @classmethod
    def setUpClass(cls):
        cls.mod = importlib.import_module("ex1.higher_magic")

    @staticmethod
    def _fireball(target: str, power: int) -> str:
        return f"Fireball hits {target} for {power}"

    @staticmethod
    def _heal(target: str, power: int) -> str:
        return f"Heal restores {target} for {power}"

    def test_spell_combiner(self):
        combined = self.mod.spell_combiner(self._fireball, self._heal)
        self.assertTrue(callable(combined))
        result = combined("Dragon", 10)
        self.assertIsInstance(result, tuple)
        self.assertEqual(
            result,
            ("Fireball hits Dragon for 10", "Heal restores Dragon for 10"),
        )

    def test_power_amplifier(self):
        mega = self.mod.power_amplifier(self._fireball, 3)
        self.assertEqual(mega("Dragon", 10), "Fireball hits Dragon for 30")

    def test_conditional_caster_true_and_false(self):
        def enough(target: str, power: int) -> bool:
            return power >= 10

        safe = self.mod.conditional_caster(enough, self._fireball)
        self.assertEqual(safe("Goblin", 15), "Fireball hits Goblin for 15")
        self.assertEqual(safe("Goblin", 5), "Spell fizzled")

    def test_spell_sequence(self):
        seq = self.mod.spell_sequence([self._fireball, self._heal])
        self.assertEqual(
            seq("Hero", 12),
            ["Fireball hits Hero for 12", "Heal restores Hero for 12"],
        )
        empty_seq = self.mod.spell_sequence([])
        self.assertEqual(empty_seq("Hero", 12), [])

    def test_non_callable_raises_type_error(self):
        with self.assertRaises(TypeError):
            self.mod.spell_combiner("not_callable", self._heal)
        with self.assertRaises(TypeError):
            self.mod.power_amplifier(123, 2)
        with self.assertRaises(TypeError):
            self.mod.conditional_caster(None, self._heal)
        with self.assertRaises(TypeError):
            self.mod.spell_sequence([self._fireball, "bad"])


class TestScopeMysteries(unittest.TestCase):
    """Tests for ex2/scope_mysteries.py."""

    @classmethod
    def setUpClass(cls):
        cls.mod = importlib.import_module("ex2.scope_mysteries")

    def test_mage_counter_independent_state(self):
        c1 = self.mod.mage_counter()
        c2 = self.mod.mage_counter()
        self.assertEqual(c1(), 1)
        self.assertEqual(c1(), 2)
        self.assertEqual(c2(), 1)
        self.assertEqual(c1(), 3)
        self.assertEqual(c2(), 2)

    def test_spell_accumulator(self):
        acc = self.mod.spell_accumulator(100)
        self.assertEqual(acc(20), 120)
        self.assertEqual(acc(30), 150)
        self.assertEqual(acc(-50), 100)

        acc_other = self.mod.spell_accumulator(10)
        self.assertEqual(acc_other(5), 15)

    def test_enchantment_factory(self):
        flaming = self.mod.enchantment_factory("Flaming")
        frozen = self.mod.enchantment_factory("Frozen")
        self.assertEqual(flaming("Sword"), "Flaming Sword")
        self.assertEqual(frozen("Shield"), "Frozen Shield")

    def test_memory_vault(self):
        vault = self.mod.memory_vault()
        self.assertIn("store", vault)
        self.assertIn("recall", vault)
        self.assertEqual(vault["recall"]("missing"), "Memory not found")
        vault["store"]("secret", 42)
        self.assertEqual(vault["recall"]("secret"), 42)
        vault["store"]("secret", 99)
        self.assertEqual(vault["recall"]("secret"), 99)

        vault2 = self.mod.memory_vault()
        self.assertEqual(vault2["recall"]("secret"), "Memory not found")


class TestFunctoolsArtifacts(unittest.TestCase):
    """Tests for ex3/functools_artifacts.py."""

    @classmethod
    def setUpClass(cls):
        cls.mod = importlib.import_module("ex3.functools_artifacts")

    def test_spell_reducer_operations(self):
        spells = [10, 20, 30, 40]
        self.assertEqual(self.mod.spell_reducer(spells, "add"), 100)
        self.assertEqual(self.mod.spell_reducer(spells, "multiply"), 240000)
        self.assertEqual(self.mod.spell_reducer(spells, "max"), 40)
        self.assertEqual(self.mod.spell_reducer(spells, "min"), 10)

    def test_spell_reducer_empty_and_unknown(self):
        self.assertEqual(self.mod.spell_reducer([], "add"), 0)
        with self.assertRaises(ValueError):
            self.mod.spell_reducer([1, 2], "divide")

    def test_partial_enchanter(self):
        def base(power: int, element: str, target: str) -> str:
            return f"{power}:{element}:{target}"

        enchanters = self.mod.partial_enchanter(base)
        self.assertEqual(len(enchanters), 3)
        for name, fn in enchanters.items():
            res = fn("Sword")
            self.assertTrue(res.startswith("50:"), msg=name)
            self.assertTrue(res.endswith(":Sword"), msg=name)

    def test_memoized_fibonacci(self):
        self.mod.memoized_fibonacci.cache_clear()
        self.assertEqual(self.mod.memoized_fibonacci(0), 0)
        self.assertEqual(self.mod.memoized_fibonacci(1), 1)
        self.assertEqual(self.mod.memoized_fibonacci(10), 55)
        self.assertEqual(self.mod.memoized_fibonacci(15), 610)
        info = self.mod.memoized_fibonacci.cache_info()
        self.assertGreater(info.hits, 0)
        # Repeat call should hit cache
        hits_before = info.hits
        self.assertEqual(self.mod.memoized_fibonacci(10), 55)
        self.assertGreater(
            self.mod.memoized_fibonacci.cache_info().hits,
            hits_before,
        )

    def test_memoized_fibonacci_negative(self):
        with self.assertRaises(ValueError):
            self.mod.memoized_fibonacci(-1)

    def test_spell_dispatcher(self):
        dispatch = self.mod.spell_dispatcher()
        self.assertEqual(dispatch(42), "Damage spell: 42 damage")
        self.assertEqual(dispatch("fireball"), "Enchantment: fireball")
        self.assertEqual(dispatch(["a", "b", "c"]), "Multi-cast: 3 spells")
        self.assertEqual(dispatch(3.14), "Unknown spell type")


class TestDecoratorMastery(unittest.TestCase):
    """Tests for ex4/decorator_mastery.py."""

    @classmethod
    def setUpClass(cls):
        cls.mod = importlib.import_module("ex4.decorator_mastery")

    def test_spell_timer_wraps_and_prints(self):
        @self.mod.spell_timer
        def sample_spell(x: int) -> int:
            """Sample docstring."""
            return x * 2

        self.assertEqual(sample_spell.__name__, "sample_spell")
        self.assertEqual(sample_spell.__doc__, "Sample docstring.")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            res = sample_spell(21)
        out = buf.getvalue()
        self.assertEqual(res, 42)
        self.assertIn("Casting sample_spell...", out)
        self.assertIn("Spell completed in ", out)
        self.assertIn(" seconds", out)

    def test_power_validator_standalone(self):
        @self.mod.power_validator(min_power=10)
        def cast(power: int) -> str:
            """Cast doc."""
            return f"Cast with {power}"

        self.assertEqual(cast.__name__, "cast")
        self.assertEqual(cast.__doc__, "Cast doc.")
        self.assertEqual(cast(10), "Cast with 10")
        self.assertEqual(cast(15), "Cast with 15")
        self.assertEqual(cast(9), "Insufficient power for this spell")

    def test_retry_spell_eventual_success(self):
        calls = {"count": 0}

        @self.mod.retry_spell(max_attempts=3)
        def flaky() -> str:
            calls["count"] += 1
            if calls["count"] < 3:
                raise RuntimeError("fail")
            return "ok"

        self.assertEqual(flaky.__name__, "flaky")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            res = flaky()
        out = buf.getvalue()
        self.assertEqual(res, "ok")
        self.assertEqual(calls["count"], 3)
        self.assertIn("attempt 1/3", out)
        self.assertIn("attempt 2/3", out)

    def test_retry_spell_all_fail(self):
        @self.mod.retry_spell(max_attempts=3)
        def always_fail() -> str:
            raise ValueError("boom")

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            res = always_fail()
        self.assertEqual(res, "Spell casting failed after 3 attempts")

    def test_mage_guild_validate_name(self):
        validate = self.mod.MageGuild.validate_mage_name
        self.assertTrue(validate("Alex"))
        self.assertTrue(validate("Alex Jordan"))
        self.assertFalse(validate("Al"))
        self.assertFalse(validate("Mage123"))
        self.assertFalse(validate("   "))

    def test_mage_guild_cast_spell(self):
        guild = self.mod.MageGuild()
        self.assertEqual(
            guild.cast_spell("Lightning", 15),
            "Successfully cast Lightning with 15 power",
        )
        self.assertEqual(
            guild.cast_spell("Spark", 5),
            "Insufficient power for this spell",
        )


if __name__ == "__main__":
    unittest.main()
