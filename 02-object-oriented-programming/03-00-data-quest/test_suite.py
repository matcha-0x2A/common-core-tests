import ast
import importlib
import inspect
import math
import pathlib
import subprocess
import sys
import unittest
from unittest.mock import patch

def _resolve_root_dir() -> pathlib.Path:
    for entry in sys.path:
        if entry:
            candidate = pathlib.Path(entry)
            if (candidate / "ex0").is_dir():
                return candidate
    for parent in pathlib.Path(__file__).resolve().parents:
        if (parent / "03-00-data-quest" / "ex0").is_dir():
            return parent / "03-00-data-quest"
    return (
        pathlib.Path(__file__).resolve().parents[3]
        / "object-oriented-programming"
        / "03-00-data-quest"
    )


ROOT_DIR = _resolve_root_dir()


def run_script(rel_path: str, args: list[str] | None = None,
               stdin_text: str | None = None) -> subprocess.CompletedProcess:
    """Execute an exercise script via subprocess and capture output."""
    script_path = ROOT_DIR / rel_path
    cmd = [sys.executable, str(script_path)] + (args or [])
    return subprocess.run(
        cmd,
        input=stdin_text,
        text=True,
        capture_output=True,
        timeout=10,
        check=False,
    )


class TestDataQuest(unittest.TestCase):
    """Comprehensive unit and CLI tests for 03-00-data-quest."""

    # --- ex0: ft_command_quest ---
    def test_ex0_no_args(self) -> None:
        res = run_script("ex0/ft_command_quest.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("ft_command_quest.py", res.stdout)
        self.assertIn("No arguments", res.stdout)
        self.assertIn("1", res.stdout)

    def test_ex0_multiple_args(self) -> None:
        res = run_script("ex0/ft_command_quest.py", ["hello", "world", "42"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("3", res.stdout)
        self.assertIn("hello", res.stdout)
        self.assertIn("world", res.stdout)
        self.assertIn("42", res.stdout)
        self.assertIn("4", res.stdout)

    def test_ex0_quoted_arg(self) -> None:
        res = run_script("ex0/ft_command_quest.py", ["Data Quest"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Data Quest", res.stdout)
        self.assertIn("2", res.stdout)

    # --- ex1: ft_score_analytics ---
    def test_ex1_valid_scores(self) -> None:
        res = run_script(
            "ex1/ft_score_analytics.py",
            ["1500", "2300", "1800", "2100", "1950"],
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("5", res.stdout)
        self.assertIn("9650", res.stdout)
        self.assertIn("1930.0", res.stdout)
        self.assertIn("2300", res.stdout)
        self.assertIn("1500", res.stdout)
        self.assertIn("800", res.stdout)

    def test_ex1_no_args(self) -> None:
        res = run_script("ex1/ft_score_analytics.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("No scores", res.stdout)

    def test_ex1_all_invalid_args(self) -> None:
        res = run_script("ex1/ft_score_analytics.py", ["ab", "ac"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("ab", res.stdout)
        self.assertIn("ac", res.stdout)
        self.assertIn("No scores", res.stdout)

    def test_ex1_mixed_valid_and_invalid(self) -> None:
        res = run_script("ex1/ft_score_analytics.py", ["10", "oops", "30"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("oops", res.stdout)
        self.assertIn("40", res.stdout)
        self.assertIn("20.0", res.stdout)
        self.assertIn("20", res.stdout)

    # --- ex2: ft_coordinate_system ---
    def test_ex2_get_player_pos_retries(self) -> None:
        mod = importlib.import_module("ex2.ft_coordinate_system")
        with patch(
            "builtins.input",
            side_effect=["hello world", "4,abc,5", "1.0 , 2.5, 3.0"],
        ):
            pos = mod.get_player_pos()
        self.assertIsInstance(pos, tuple)
        self.assertEqual(pos, (1.0, 2.5, 3.0))

    def test_ex2_cli_distance_calculations(self) -> None:
        stdin_data = "hello world\n1.0 , 2.5, 3.0\n4,abc,5\n4,5,6\n"
        res = run_script("ex2/ft_coordinate_system.py", stdin_text=stdin_data)
        self.assertEqual(res.returncode, 0, res.stderr)
        expected_origin = round(math.sqrt(1.0**2 + 2.5**2 + 3.0**2), 4)
        expected_between = round(
            math.sqrt((4 - 1.0) ** 2 + (5 - 2.5) ** 2 + (6 - 3.0) ** 2),
            4,
        )
        self.assertIn("(1.0, 2.5, 3.0)", res.stdout)
        self.assertIn(str(expected_origin), res.stdout)
        self.assertIn(str(expected_between), res.stdout)

    # --- ex3: ft_achievement_tracker ---
    def test_ex3_gen_player_achievements(self) -> None:
        mod = importlib.import_module("ex3.ft_achievement_tracker")
        ach = mod.gen_player_achievements()
        self.assertIsInstance(ach, set)
        self.assertGreater(len(ach), 0)
        for item in ach:
            self.assertIsInstance(item, str)

    def test_ex3_cli_output(self) -> None:
        res = run_script("ex3/ft_achievement_tracker.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        player_lines = [
            line for line in res.stdout.splitlines()
            if line.startswith("Player ")
        ]
        self.assertGreaterEqual(len(player_lines), 4)
        self.assertIn("All distinct", res.stdout)
        self.assertIn("Common", res.stdout)
        self.assertIn("missing", res.stdout.lower())

    # --- ex4: ft_inventory_system ---
    def test_ex4_cli_full_analysis(self) -> None:
        args = [
            "sword:1", "potion:5", "shield:2", "armor:3",
            "helmet:1", "sword:2", "hello", "key:value",
        ]
        res = run_script("ex4/ft_inventory_system.py", args)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("sword", res.stdout)
        self.assertIn("hello", res.stdout)
        self.assertIn("key", res.stdout)
        self.assertIn("12", res.stdout)
        self.assertIn("41.7", res.stdout)
        self.assertIn("potion", res.stdout)
        # Updated inventory should contain at least 6 keys (magic_item added)
        updated_lines = [
            line for line in res.stdout.splitlines()
            if line.startswith("Updated inventory:")
        ]
        self.assertEqual(len(updated_lines), 1)
        updated_dict = ast.literal_eval(
            updated_lines[0].split("Updated inventory:", 1)[1].strip()
        )
        self.assertEqual(len(updated_dict), 6)
        self.assertEqual(updated_dict["sword"], 1)
        self.assertEqual(updated_dict["potion"], 5)

    def test_ex4_empty_args(self) -> None:
        res = run_script("ex4/ft_inventory_system.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("{}", res.stdout)

    # --- ex5: ft_data_stream ---
    def test_ex5_generators(self) -> None:
        mod = importlib.import_module("ex5.ft_data_stream")
        self.assertTrue(inspect.isgeneratorfunction(mod.gen_event))
        self.assertTrue(inspect.isgeneratorfunction(mod.consume_event))

        stream = mod.gen_event()
        events = [next(stream) for _ in range(10)]
        self.assertEqual(len(events), 10)
        for event in events:
            self.assertIsInstance(event, tuple)
            self.assertEqual(len(event), 2)

        original = list(events)
        consumed = list(mod.consume_event(events))
        self.assertEqual(events, [])
        self.assertCountEqual(consumed, original)

    def test_ex5_cli_output(self) -> None:
        res = run_script("ex5/ft_data_stream.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Event 0:", res.stdout)
        self.assertIn("Event 999:", res.stdout)
        self.assertIn("Remains in list: []", res.stdout)

    # --- ex6: ft_data_alchemist ---
    def test_ex6_cli_comprehensions(self) -> None:
        res = run_script("ex6/ft_data_alchemist.py")
        self.assertEqual(res.returncode, 0, res.stderr)

        lines = {}
        for line in res.stdout.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                lines[key.strip()] = val.strip()

        initial = ast.literal_eval(lines["Initial list of players"])
        all_cap = ast.literal_eval(lines["New list with all names capitalized"])
        cap_only = ast.literal_eval(lines["New list of capitalized names only"])
        scores = ast.literal_eval(lines["Score dict"])
        high_scores = ast.literal_eval(lines["High scores"])

        self.assertEqual(all_cap, [name.capitalize() for name in initial])
        self.assertEqual(
            cap_only,
            [name for name in initial if name[0].isupper()],
        )
        self.assertEqual(set(scores.keys()), set(all_cap))
        avg = sum(scores.values()) / len(scores)
        self.assertEqual(
            high_scores,
            {k: v for k, v in scores.items() if v > avg},
        )


if __name__ == "__main__":
    unittest.main()
