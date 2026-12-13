"""Unit test suite for 04-01-the-matrix (ex0, ex1, ex2)."""

import contextlib
import importlib
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock

from ex0 import construct
from ex1 import loading
from ex2 import oracle

PROJECT_ROOT = Path(construct.__file__).resolve().parent.parent


class TestEx0Construct(unittest.TestCase):
    """Tests for Exercise 0: Entering the Matrix (construct.py)."""

    def test_is_virtual_env_outside(self) -> None:
        with (
            mock.patch.object(sys, "prefix", "/usr"),
            mock.patch.object(sys, "base_prefix", "/usr"),
        ):
            self.assertFalse(construct.is_virtual_env())
            self.assertIsNone(construct.get_venv_name())

    def test_is_virtual_env_inside(self) -> None:
        with (
            mock.patch.object(sys, "prefix", "/tmp/matrix_env"),
            mock.patch.object(sys, "base_prefix", "/usr"),
            mock.patch.dict(
                os.environ, {"VIRTUAL_ENV": "/tmp/matrix_env"}, clear=False
            ),
        ):
            self.assertTrue(construct.is_virtual_env())
            self.assertEqual(construct.get_venv_name(), "matrix_env")

    def test_get_site_packages_returns_non_empty_list(self) -> None:
        packages = construct.get_site_packages()
        self.assertIsInstance(packages, list)
        self.assertGreater(len(packages), 0)
        self.assertTrue(all(isinstance(p, str) for p in packages))

    def test_display_outside_venv_shows_instructions(self) -> None:
        info = {
            "in_venv": False,
            "python_executable": "/usr/bin/python3",
            "venv_name": None,
            "venv_path": None,
            "site_packages": ["/usr/lib/python3/dist-packages"],
        }
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            construct.display_outside_venv(info)
        out = buf.getvalue()
        self.assertIn("None", out)
        self.assertIn("venv", out)
        self.assertIn("activate", out)

    def test_display_inside_venv_shows_details(self) -> None:
        info = {
            "in_venv": True,
            "python_executable": "/tmp/matrix_env/bin/python",
            "venv_name": "matrix_env",
            "venv_path": "/tmp/matrix_env",
            "site_packages": ["/tmp/matrix_env/lib/python3.12/site-packages"],
        }
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            construct.display_inside_venv(info)
        out = buf.getvalue()
        self.assertIn("matrix_env", out)
        self.assertIn("/tmp/matrix_env", out)
        self.assertIn("site-packages", out)

    def test_construct_cli_runs(self) -> None:
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "ex0" / "construct.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.strip())


class TestEx1Loading(unittest.TestCase):
    """Tests for Exercise 1: Loading Programs (loading.py)."""

    def test_dependency_files_exist_and_list_packages(self) -> None:
        req = PROJECT_ROOT / "ex1" / "requirements.txt"
        pyproject = PROJECT_ROOT / "ex1" / "pyproject.toml"
        self.assertTrue(req.is_file())
        self.assertTrue(pyproject.is_file())
        req_text = req.read_text(encoding="utf-8")
        pyp_text = pyproject.read_text(encoding="utf-8")
        for pkg in ("pandas", "numpy", "matplotlib", "requests"):
            self.assertIn(pkg, req_text)
            self.assertIn(pkg, pyp_text)

    def test_get_package_version_present_and_missing(self) -> None:
        self.assertIsNotNone(loading.get_package_version("json"))
        self.assertIsNone(
            loading.get_package_version("definitely_nonexistent_pkg_42")
        )

    def test_check_dependencies_and_display_status(self) -> None:
        fake_deps = {
            "pandas": "2.1.0",
            "numpy": None,
            "requests": "2.31.0",
            "matplotlib": None,
        }
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            missing = loading.display_dependency_status(fake_deps)
        out = buf.getvalue()
        self.assertEqual(missing, ["numpy", "matplotlib"])
        self.assertIn("[OK] pandas (2.1.0)", out)
        self.assertIn("[MISSING] numpy", out)
        self.assertIn("[OK] requests (2.31.0)", out)
        self.assertIn("[MISSING] matplotlib", out)

    def test_display_package_manager_comparison(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            loading.display_package_manager_comparison()
        out = buf.getvalue()
        self.assertIn("pip", out)
        self.assertIn("Poetry", out)

    def test_run_analysis_handles_missing_imports(self) -> None:
        with mock.patch.object(
            importlib, "import_module", side_effect=ImportError("missing")
        ):
            self.assertFalse(loading.run_analysis(output_path="/tmp/unused.png"))

    def test_loading_cli_handles_environment_gracefully(self) -> None:
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / "ex1" / "loading.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pandas", result.stdout)
        self.assertIn("numpy", result.stdout)
        self.assertIn("matplotlib", result.stdout)


class TestEx2Oracle(unittest.TestCase):
    """Tests for Exercise 2: Accessing the Mainframe (oracle.py)."""

    def test_env_example_and_gitignore(self) -> None:
        env_example = PROJECT_ROOT / "ex2" / ".env.example"
        gitignore = PROJECT_ROOT / "ex2" / ".gitignore"
        self.assertTrue(env_example.is_file())
        self.assertTrue(gitignore.is_file())
        env_text = env_example.read_text(encoding="utf-8")
        for key in oracle.REQUIRED_VARS:
            self.assertIn(key, env_text)
        self.assertIn(".env", gitignore.read_text(encoding="utf-8"))

    def test_load_configuration_reads_env_vars(self) -> None:
        env = {
            "MATRIX_MODE": "production",
            "DATABASE_URL": "postgresql://host/db",
            "API_KEY": "super_secret_value",
            "LOG_LEVEL": "INFO",
            "ZION_ENDPOINT": "https://zion.example/api",
        }
        with mock.patch.dict(os.environ, env, clear=True):
            cfg = oracle.load_configuration()
        self.assertEqual(cfg, env)
        self.assertEqual(oracle.validate_configuration(cfg), [])

    def test_validate_configuration_detects_missing_and_invalid(self) -> None:
        warnings = oracle.validate_configuration(
            {
                "MATRIX_MODE": "staging",
                "DATABASE_URL": None,
                "API_KEY": "",
                "LOG_LEVEL": None,
                "ZION_ENDPOINT": None,
            }
        )
        joined = "\n".join(warnings)
        self.assertIn("DATABASE_URL", joined)
        self.assertIn("API_KEY", joined)
        self.assertIn("LOG_LEVEL", joined)
        self.assertIn("ZION_ENDPOINT", joined)
        self.assertIn("Invalid MATRIX_MODE", joined)

    def test_load_env_file_handles_missing_dotenv_or_file(self) -> None:
        with mock.patch.object(oracle, "load_dotenv", None):
            self.assertFalse(oracle.load_env_file("/tmp/does_not_exist.env"))
        self.assertFalse(oracle.load_env_file("/tmp/does_not_exist_42.env"))

    def test_display_configuration_masks_secret_and_shows_modes(self) -> None:
        secret = "do-not-print-this-api-key-999"
        dev_cfg = {
            "MATRIX_MODE": "development",
            "DATABASE_URL": "sqlite:///dev.db",
            "API_KEY": secret,
            "LOG_LEVEL": "DEBUG",
            "ZION_ENDPOINT": "http://localhost:8080",
        }
        prod_cfg = dict(dev_cfg, MATRIX_MODE="production", LOG_LEVEL="INFO")

        dev_buf = io.StringIO()
        with contextlib.redirect_stdout(dev_buf):
            oracle.display_configuration(dev_cfg, [], env_loaded=True)
        dev_out = dev_buf.getvalue()

        prod_buf = io.StringIO()
        with contextlib.redirect_stdout(prod_buf):
            oracle.display_configuration(prod_cfg, [], env_loaded=False)
        prod_out = prod_buf.getvalue()

        self.assertIn("development", dev_out)
        self.assertIn("production", prod_out)
        self.assertNotEqual(dev_out, prod_out)
        self.assertNotIn(secret, dev_out)
        self.assertNotIn(secret, prod_out)

    def test_oracle_cli_without_and_with_env(self) -> None:
        script = str(PROJECT_ROOT / "ex2" / "oracle.py")
        clean_env = {"PATH": os.environ.get("PATH", "")}
        missing_res = subprocess.run(
            [sys.executable, script],
            env=clean_env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(missing_res.returncode, 0, missing_res.stderr)
        self.assertIn("WARNING", missing_res.stdout)

        prod_env = {
            "PATH": os.environ.get("PATH", ""),
            "MATRIX_MODE": "production",
            "DATABASE_URL": "postgresql://prod/matrix",
            "API_KEY": "secret_cli_test_key",
            "LOG_LEVEL": "INFO",
            "ZION_ENDPOINT": "https://zion.example",
        }
        prod_res = subprocess.run(
            [sys.executable, script],
            env=prod_env,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(prod_res.returncode, 0, prod_res.stderr)
        self.assertIn("production", prod_res.stdout)
        self.assertNotIn("secret_cli_test_key", prod_res.stdout)


if __name__ == "__main__":
    unittest.main()
