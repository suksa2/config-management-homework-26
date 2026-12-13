"""Проверки синтаксиса варианта 26."""

import unittest

from src.config26.parser import ConfigError, Reference, parse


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

    def test_comments_and_nested_reference(self):
        source = (
            "  REM в начале строки\r\n"
            "#[ многострочный\r\nкомментарий ]#\r\n"
            "const REM = 1; REM после объявления\r\n"
            "const REM_name = (0, (\r\n  REM внутри массива\r\n"
            "#[ перед ссылкой ]#!{REM}), 2);"
        )
        first, second = parse(source)
        self.assertEqual(first.name, "REM")
        self.assertEqual(second.name, "REM_name")
        value = second.expression[1][0]
        self.assertIsInstance(value, Reference)
        self.assertEqual(value.name, "REM")
        self.assertEqual(value.name.line, 7)

    def test_comment_only_document(self):
        self.assertEqual(parse("  REM\n#[ x ]#\nREM конец"), ())

    def test_unclosed_comment_and_malformed_reference(self):
        pattern = "строка 2, столбец 2: незакрытый многострочный комментарий"
        with self.assertRaisesRegex(ConfigError, pattern):
            parse("\n #[ open")
        for expression in ("!{x", "!{}", "!{9abc}", "!x"):
            with self.subTest(expression=expression):
                with self.assertRaises(ConfigError):
                    parse(f"const x = {expression};")
