"""Offline import checks. Run with python -m unittest discover -s tests."""
import builtins
import io
import runpy
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


class ImportTests(unittest.TestCase):
    source = Path(__file__).resolve().parents[1] / 'mpp' / '__init__.py'

    def run_import(self, error=None, install_error=None):
        real_import = builtins.__import__
        failures = [error] if error else []

        def load(name, *args, **kwargs):
            if name != 'numpy':
                return real_import(name, *args, **kwargs)
            if failures:
                raise failures.pop()
            return SimpleNamespace(array=lambda data: {(0, 1): data[0][1]})

        with patch.object(sys, 'path', sys.path.copy()), patch.object(sys, 'executable', 'My Python'), \
                patch('os.system', return_value=1) as shell, \
                patch('subprocess.run', side_effect=install_error) as install, \
                patch.object(builtins, '__import__', load), redirect_stdout(io.StringIO()):
            self.install = install
            runpy.run_path(str(self.source))
            shell.assert_not_called()

    def test_first_run_passes_each_path_as_one_argument(self):
        self.run_import(ModuleNotFoundError(name='numpy'))
        self.install.assert_called_once_with(
            ['My Python', '-m', 'pip', 'install', '--target', str(self.source.parent / 'lib'), 'numpy'],
            check=True,
        )

    def test_usable_numpy_needs_no_installer(self):
        self.run_import()
        self.install.assert_not_called()

    def test_internal_import_failure_does_not_trigger_install(self):
        with self.assertRaises(ModuleNotFoundError):
            self.run_import(ModuleNotFoundError(name='missing_numpy_dependency'))
        self.install.assert_not_called()

    def test_failed_install_is_reported(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_import(ModuleNotFoundError(name='numpy'), subprocess.CalledProcessError(1, 'pip'))
