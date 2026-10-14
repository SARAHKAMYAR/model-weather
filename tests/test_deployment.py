"""Guard deployment selection, hash coverage and safe local startup."""
import importlib.util
import json
from pathlib import Path
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

class DeploymentChecks(unittest.TestCase):
    def test_cloud_selects_complete_hashed_lock(self):
        requirements = (ROOT / 'requirements.txt').read_text()
        self.assertIn('--require-hashes', requirements)
        self.assertIn('-r requirements-demo.lock.txt', requirements)
        uv_config = tomllib.loads((ROOT / 'uv.toml').read_text())
        self.assertTrue(uv_config['pip']['require-hashes'])
        lock = (ROOT / 'requirements-demo.lock.txt').read_text()
        records = lock.replace('\\\n', '').splitlines()
        packages = [line for line in records if line and not line.startswith(('#', ' ', '-', '\\'))]
        for package in packages:
            self.assertIn('==', package)
            self.assertIn('--hash=sha256:', package)
        self.assertTrue(any(line.startswith('watchdog==') for line in packages))
        self.assertTrue(any(line.startswith('streamlit==1.66.0') for line in packages))

    def test_hosted_config_and_loopback_launcher(self):
        config = tomllib.loads((ROOT / '.streamlit/config.toml').read_text())
        self.assertEqual(config['server']['address'], '0.0.0.0')
        self.assertTrue(config['server']['enableCORS'])
        self.assertTrue(config['server']['enableXsrfProtection'])
        self.assertFalse(config['client']['showErrorDetails'])
        spec = importlib.util.spec_from_file_location('local_launcher', ROOT / 'scripts/run_demo.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.object(module.subprocess, 'call', return_value=0) as call:
            self.assertEqual(module.main(), 0)
            self.assertIn('--server.address=127.0.0.1', call.call_args.args[0])
            self.assertEqual(call.call_args.kwargs['cwd'], ROOT)
            self.assertNotIn('shell', call.call_args.kwargs)

    def test_notebook_does_not_install_dependencies(self):
        notebook = json.loads((ROOT / 'notebooks/experiment.ipynb').read_text())
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code':
                self.assertNotIn('%pip', ''.join(cell['source']))
                self.assertNotIn('pip install', ''.join(cell['source']))
