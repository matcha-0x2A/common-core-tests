from abc import ABC
import contextlib
import csv
import importlib
import io
import json
import os
import subprocess
import sys
import unittest


class TestNexusEx0(unittest.TestCase):
    """Unit tests for ex0/data_processor.py."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = importlib.import_module("ex0.data_processor")

    def test_abc_and_inheritance(self) -> None:
        DataProcessor = self.mod.DataProcessor
        self.assertTrue(issubclass(DataProcessor, ABC))
        with self.assertRaises(TypeError):
            DataProcessor()
        for cls_name in (
            "NumericProcessor",
            "TextProcessor",
            "LogProcessor",
        ):
            cls = getattr(self.mod, cls_name)
            self.assertTrue(issubclass(cls, DataProcessor))

    def test_numeric_processor(self) -> None:
        proc = self.mod.NumericProcessor()
        self.assertTrue(proc.validate(42))
        self.assertTrue(proc.validate(3.14))
        self.assertTrue(proc.validate([1, 2.5, -3]))
        self.assertFalse(proc.validate("42"))
        self.assertFalse(proc.validate(True))
        self.assertFalse(proc.validate([1, "two"]))
        self.assertFalse(proc.validate({"a": "b"}))

        with self.assertRaises(Exception):
            proc.ingest("foo")

        proc.ingest([1, 2.5, -3])
        proc.ingest(42)
        self.assertEqual(proc.output(), (0, "1"))
        self.assertEqual(proc.output(), (1, "2.5"))
        self.assertEqual(proc.output(), (2, "-3"))
        self.assertEqual(proc.output(), (3, "42"))
        with self.assertRaises(IndexError):
            proc.output()

    def test_text_processor(self) -> None:
        proc = self.mod.TextProcessor()
        self.assertTrue(proc.validate("hello"))
        self.assertTrue(proc.validate(["a", "b"]))
        self.assertFalse(proc.validate(42))
        self.assertFalse(proc.validate(["a", 1]))
        self.assertFalse(proc.validate({"k": "v"}))

        with self.assertRaises(Exception):
            proc.ingest(123)

        proc.ingest(["Hello", "Nexus", "World"])
        self.assertEqual(proc.output(), (0, "Hello"))
        self.assertEqual(proc.output(), (1, "Nexus"))
        self.assertEqual(proc.output(), (2, "World"))
        with self.assertRaises(IndexError):
            proc.output()

    def test_log_processor(self) -> None:
        proc = self.mod.LogProcessor()
        self.assertTrue(
            proc.validate({"log_level": "INFO", "log_message": "ok"})
        )
        self.assertTrue(
            proc.validate(
                [
                    {"log_level": "NOTICE", "log_message": "connected"},
                    {"service": "auth", "status": "up"},
                ]
            )
        )
        self.assertFalse(proc.validate("Hello"))
        self.assertFalse(proc.validate({"log_level": 1}))
        self.assertFalse(proc.validate([{"a": "b"}, "not-a-dict"]))

        with self.assertRaises(Exception):
            proc.ingest("bad-log")

        proc.ingest(
            [
                {"log_level": "NOTICE", "log_message": "Connection to server"},
                {"log_level": "ERROR", "log_message": "Unauthorized access!!"},
                {"service": "db"},
            ]
        )
        self.assertEqual(proc.output(), (0, "NOTICE: Connection to server"))
        self.assertEqual(proc.output(), (1, "ERROR: Unauthorized access!!"))
        rank, value = proc.output()
        self.assertEqual(rank, 2)
        self.assertIn("service", value)
        self.assertIn("db", value)


class TestNexusEx1(unittest.TestCase):
    """Unit tests for ex1/data_stream.py."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = importlib.import_module("ex1.data_stream")

    def test_empty_stream_stats(self) -> None:
        stream = self.mod.DataStream()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            stream.print_processors_stats()
        self.assertIn("No processor", buf.getvalue())

    def test_routing_and_error_handling(self) -> None:
        stream = self.mod.DataStream()
        num_proc = self.mod.NumericProcessor()
        stream.register_processor(num_proc)

        batch = [
            "Hello world",
            [3.14, -1, 2.71],
            [
                {"log_level": "WARNING", "log_message": "Telnet access"},
                {"log_level": "INFO", "log_message": "User connected"},
            ],
            42,
            ["Hi", "five"],
        ]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            stream.process_stream(batch)
        err_out = buf.getvalue()
        self.assertIn("Hello world", err_out)
        self.assertIn("Hi", err_out)
        self.assertEqual(num_proc.total_processed, 4)
        self.assertEqual(num_proc.remaining, 4)

        text_proc = self.mod.TextProcessor()
        log_proc = self.mod.LogProcessor()
        stream.register_processor(text_proc)
        stream.register_processor(log_proc)
        stream.process_stream(batch)

        self.assertEqual(num_proc.total_processed, 8)
        self.assertEqual(text_proc.total_processed, 3)
        self.assertEqual(log_proc.total_processed, 2)

        for _ in range(3):
            num_proc.output()
        for _ in range(2):
            text_proc.output()
        log_proc.output()

        self.assertEqual(num_proc.total_processed, 8)
        self.assertEqual(num_proc.remaining, 5)
        self.assertEqual(text_proc.remaining, 1)
        self.assertEqual(log_proc.remaining, 1)

        stats_buf = io.StringIO()
        with contextlib.redirect_stdout(stats_buf):
            stream.print_processors_stats()
        stats = stats_buf.getvalue()
        self.assertIn("8", stats)
        self.assertIn("5", stats)

    def test_faulty_processor_does_not_crash_stream(self) -> None:
        class FaultyProcessor(self.mod.DataProcessor):
            def validate(self, data):
                return data == "boom"

            def ingest(self, data):
                raise RuntimeError("boom failure")

        stream = self.mod.DataStream()
        num_proc = self.mod.NumericProcessor()
        stream.register_processor(FaultyProcessor())
        stream.register_processor(num_proc)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            stream.process_stream(["boom", 99])
        self.assertEqual(num_proc.total_processed, 1)
        self.assertEqual(num_proc.output(), (0, "99"))


class TestNexusEx2(unittest.TestCase):
    """Unit tests for ex2/data_pipeline.py."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.mod = importlib.import_module("ex2.data_pipeline")

    def test_protocol_and_duck_typed_plugin(self) -> None:
        self.assertTrue(getattr(self.mod.ExportPlugin, "_is_protocol", False))

        captured = []

        class MemoryPlugin:
            def process_output(self, data):
                captured.append(data)

        stream = self.mod.DataStream()
        stream.register_processor(self.mod.NumericProcessor())
        stream.register_processor(self.mod.TextProcessor())
        stream.process_stream([[1, 2, 3, 4], "alpha"])
        stream.output_pipeline(2, MemoryPlugin())

        self.assertEqual(
            captured,
            [[(0, "1"), (1, "2")], [(0, "alpha")]],
        )

    def test_csv_export_plugin(self) -> None:
        plugin = self.mod.CSVExportPlugin()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            plugin.process_output([(0, "3.14"), (1, "-1"), (2, "a,b")])
        lines = [
            line for line in buf.getvalue().splitlines() if line.strip()
        ]
        self.assertGreaterEqual(len(lines), 2)
        parsed = list(csv.reader([lines[-1]]))[0]
        self.assertEqual(parsed, ["3.14", "-1", "a,b"])

    def test_json_export_plugin(self) -> None:
        plugin = self.mod.JSONExportPlugin()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            plugin.process_output(
                [(3, "42"), (4, 'say "hi"'), (5, "line1\nline2")]
            )
        lines = [
            line for line in buf.getvalue().splitlines() if line.strip()
        ]
        self.assertGreaterEqual(len(lines), 2)
        parsed = json.loads(lines[-1])
        self.assertEqual(
            parsed,
            {"item_3": "42", "item_4": 'say "hi"', "item_5": "line1\nline2"},
        )

    def test_full_pipeline_batches(self) -> None:
        stream = self.mod.DataStream()
        num_proc = self.mod.NumericProcessor()
        text_proc = self.mod.TextProcessor()
        log_proc = self.mod.LogProcessor()
        stream.register_processor(num_proc)
        stream.register_processor(text_proc)
        stream.register_processor(log_proc)

        first_batch = [
            "Hello world",
            [3.14, -1, 2.71],
            [
                {
                    "log_level": "WARNING",
                    "log_message": "Telnet access! Use ssh instead",
                },
                {"log_level": "INFO", "log_message": "User wil is connected"},
            ],
            42,
            ["Hi", "five"],
        ]
        stream.process_stream(first_batch)

        csv_buf = io.StringIO()
        with contextlib.redirect_stdout(csv_buf):
            stream.output_pipeline(3, self.mod.CSVExportPlugin())
        csv_out = csv_buf.getvalue()
        self.assertIn("3.14,-1,2.71", csv_out)
        self.assertIn("Hello world,Hi,five", csv_out)
        self.assertEqual(num_proc.remaining, 1)
        self.assertEqual(text_proc.remaining, 0)
        self.assertEqual(log_proc.remaining, 0)

        second_batch = [
            21,
            ["I love AI", "LLMs are wonderful", "Stay healthy"],
            [
                {"log_level": "ERROR", "log_message": "500 server crash"},
                {
                    "log_level": "NOTICE",
                    "log_message": "Certificate expires in 10 days",
                },
            ],
            [32, 42, 64, 84, 128, 168],
            "World hello",
        ]
        stream.process_stream(second_batch)

        json_buf = io.StringIO()
        with contextlib.redirect_stdout(json_buf):
            stream.output_pipeline(5, self.mod.JSONExportPlugin())
        json_lines = [
            line.strip()
            for line in json_buf.getvalue().splitlines()
            if line.strip().startswith("{")
        ]
        self.assertEqual(len(json_lines), 3)
        self.assertEqual(
            json.loads(json_lines[0]),
            {
                "item_3": "42",
                "item_4": "21",
                "item_5": "32",
                "item_6": "42",
                "item_7": "64",
            },
        )
        self.assertEqual(num_proc.remaining, 3)
        self.assertEqual(text_proc.remaining, 0)
        self.assertEqual(log_proc.remaining, 0)

    def test_scripts_run_standalone(self) -> None:
        base_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(self.mod.__file__))
        )
        for rel in (
            "ex0/data_processor.py",
            "ex1/data_stream.py",
            "ex2/data_pipeline.py",
        ):
            res = subprocess.run(
                [sys.executable, os.path.join(base_dir, rel)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr)


if __name__ == "__main__":
    unittest.main()
