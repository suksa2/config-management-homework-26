"""Синтаксический разбор исходной конфигурации с помощью Lark."""

from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

from lark import Lark, Token
from lark.exceptions import UnexpectedInput
from lark.visitors import Transformer_NonRecursive

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", maybe_placeholders=False)


class ConfigError(ValueError):
    """Ошибка исходного текста с указанием строки и столбца."""

    def __init__(self, message: str, line: int, column: int):
        super().__init__(f"строка {line}, столбец {column}: {message}")


@dataclass(frozen=True)
class Reference:
    """Ссылка на значение константы с координатами имени."""

    name: Token


Expression: TypeAlias = Token | Reference | tuple["Expression", ...]


@dataclass(frozen=True)
class Declaration:
    """Имя константы и выражение справа от знака равенства."""

    name: Token
    expression: Expression


class SyntaxTree(Transformer_NonRecursive):
    """Преобразовать дерево Lark в объявления и вложенные выражения."""

    def start(self, children: list[Declaration]) -> tuple[Declaration, ...]:
        """Сохранить объявления в порядке исходного текста."""
        return tuple(children)

    def declaration(self, children: list) -> Declaration:
        """Сохранить имя с координатами и его выражение."""
        name, expression = children
        return Declaration(name, expression)

    def array(self, children: list[Expression]) -> tuple[Expression, ...]:
        """Сохранить элементы массива."""
        return tuple(children)

    def reference(self, children: list[Token]) -> Reference:
        """Сохранить имя в выражении !{имя}."""
        return Reference(children[0])


def syntax_error(source: str, error: UnexpectedInput) -> ConfigError:
    """Подготовить сообщение о неожиданном символе или конце ввода."""
    token = getattr(error, "token", None)
    if token is not None and token.type == "$END":
        line = source.count("\n") + 1
        column = len(source.rsplit("\n", 1)[-1]) + 1
        return ConfigError("неожиданный конец ввода", line, column)
    if source.startswith("#[", error.pos_in_stream):
        message = "незакрытый многострочный комментарий"
        return ConfigError(message, error.line, error.column)
    unexpected = str(token) if token is not None else error.char
    message = f"неожиданный элемент {unexpected!r}"
    return ConfigError(message, error.line, error.column)


def parse(source: str) -> tuple[Declaration, ...]:
    """Разобрать весь документ или сообщить о первой синтаксической ошибке."""
    try:
        tree = PARSER.parse(source)
    except UnexpectedInput as error:
        raise syntax_error(source, error) from None
    return SyntaxTree().transform(tree)
