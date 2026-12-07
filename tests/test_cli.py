"""Проверки консольного запуска транслятора."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / 'src' / 'main.py'

class CliTests(unittest.TestCase):
    """Проверить преобразование через консоль. 4-5"""

    def run_translator(self, source):
        """Запустить программу с временным YAML-файлом. 4-5"""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'result.yaml'
            result = subprocess.run(
                [sys.executable, str(MAIN), '--output', str(output)],
                input=source,
                text=True,
                capture_output=True,
                cwd=ROOT,
                timeout=15
            )
            data = None
            if output.exists():
                data = yaml.safe_load(output.read_text(encoding='utf-8'))
            return result, data

    def check_example(self, filename, expected):
        """Проверить готовый пример конфигурации. 5"""
        source = (ROOT / 'examples' / filename).read_text(
            encoding='utf-8'
        )
        result, data = self.run_translator(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(data, expected)

    def test_server(self):
        """Проверить конфигурацию сервера. 5"""
        expected = {
            'server': {'port': 8080, 'workers': 4},
            'timeout': 30
        }
        self.check_example('server.txt', expected)

    def test_network(self):
        """Проверить конфигурацию сети. 5"""
        expected = {
            'network': {
                'gateway': 1,
                'ports': {'http': 80, 'https': 443}
            }
        }
        self.check_example('network.txt', expected)

    def test_database(self):
        """Проверить конфигурацию базы данных. 5"""
        expected = {
            'database': {
                'port': 5432,
                'pool': {'maximum': 100, 'minimum': 5}
            },
            'backup': {'interval': 24, 'copies': 7}
        }
        self.check_example('database.txt', expected)

    def test_invalid_syntax(self):
        """Проверить сообщение о синтаксической ошибке. 5"""
        result, data = self.run_translator('@{port = 8080}')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Ошибка:', result.stderr)
        self.assertIsNone(data)

    def test_unknown_constant(self):
        """Проверить обращение к неизвестной константе. 5"""
        result, data = self.run_translator('@{port = $missing$;}')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Неизвестная константа', result.stderr)
        self.assertIsNone(data)

if __name__ == '__main__':
    unittest.main()
