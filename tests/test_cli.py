"""Проверки настоящего запуска через стандартные потоки."""

import codecs
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = (sys.executable, "-X", "utf8", "-m", "src.config26")


def translate(source: bytes) -> subprocess.CompletedProcess:
    """Передать байты в stdin и получить оба выходных потока."""
    return subprocess.run(CLI, input=source, cwd=ROOT, capture_output=True)


class CommandLineTest(unittest.TestCase):
    """Проверить TOML, сообщения и код завершения программы."""

    def test_utf8_input_and_valid_toml(self):
        source = "REM Проверка\nconst selected = (!{sizes}, (), 05, (1));\n"
        source += "const sizes = (1, (4, 8));"
        result = translate(codecs.BOM_UTF8 + source.encode("utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        text = result.stdout.decode("utf-8")
        self.assertEqual(tomllib.loads(text), {
            "selected": [[1, [4, 8]], [], 5, [1]], "sizes": [1, [4, 8]],
        })

    def test_bad_input_leaves_stdout_empty(self):
        cases = {
            b"const good = 1;\nconst bad = (5,);": "строка 2, столбец 16",
            b"const good = 1;\nconst bad = !{unknown};": "не объявлена",
            b"\xfe": "UTF-8",
        }
        for source, message in cases.items():
            with self.subTest(source=source):
                result = translate(source)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b"")
                self.assertIn(message, result.stderr.decode("utf-8"))

    def test_empty_document_is_valid_toml(self):
        result = translate(b"REM only a comment")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(tomllib.loads(result.stdout.decode("utf-8")), {})
