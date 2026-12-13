"""Проверки синтаксиса варианта 26."""

import unittest

from src.config26.parser import ConfigError, parse


class ParserTest(unittest.TestCase):
    """Проверить дерево и первую синтаксическую ошибку."""

    def test_literals_and_nested_arrays(self):
        source = "const A_0 = 007; const data = (1, (0, (42)), (), 2);"
        first, second = parse(source)
        self.assertEqual((first.name, first.expression), ("A_0", "007"))
        self.assertEqual(second.name, "data")
        self.assertEqual(second.expression, ("1", ("0", ("42",)), (), "2"))

    def test_blank_document(self):
        self.assertEqual(parse("\n \t"), ())

    def test_malformed_constructions(self):
        cases = (
            "const _x = 0;", "const 1x = 0;", "const a = -1;",
            "const a = 1.2;", "const a = (1 2);", "const a = (1,);",
            "consta = 1;", "const a = (1, (2);", "const a = 1",
        )
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "строка 1, столбец"):
                    parse(source)

    def test_position_after_newline(self):
        with self.assertRaisesRegex(ConfigError, "строка 2, столбец 11"):
            parse("const x = 1;\nconst y = ?;")
