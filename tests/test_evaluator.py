"""Проверки вычисления ссылок на этапе трансляции."""

import unittest

from src.config26.evaluator import resolve
from src.config26.parser import ConfigError, parse


class EvaluatorTest(unittest.TestCase):
    """Проверить свёртку выражений и ошибки разрешения имён."""

    def test_forward_reference_and_nested_arrays(self):
        config = resolve(parse(
            "const full = (!{data}, (!{limit}, ()));\n"
            "const data = (1, !{limit});\n"
            "const limit = 00007;\n"
            "const alias = !{full};"
        ))
        self.assertEqual(list(config), ["full", "data", "limit", "alias"])
        self.assertEqual(config["full"], ((1, 7), (7, ())))
        self.assertEqual(config["alias"], config["full"])

    def test_unknown_reference(self):
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 13"):
            resolve(parse("const a = 1;\nconst b = !{A};"))

    def test_duplicate_declaration(self):
        pattern = "строка 2, столбец 7: константа 'x' уже объявлена"
        with self.assertRaisesRegex(ConfigError, pattern):
            resolve(parse("const x = 0;\nconst x = 1;"))

    def test_direct_and_indirect_cycles(self):
        documents = ("const x = !{x};", "const x = (!{y}); const y = !{x};")
        for source in documents:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "циклическая ссылка"):
                    resolve(parse(source))

    def test_decimal_normalization_and_toml_limit(self):
        source = "const max = 09223372036854775807; const digit = ٣;"
        self.assertEqual(resolve(parse(source)), {"max": 9223372036854775807,
                                                  "digit": 3})
        with self.assertRaisesRegex(ConfigError, "число превышает максимум"):
            resolve(parse("const tooBig = 9223372036854775808;"))
