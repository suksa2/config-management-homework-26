"""Вычисление константных выражений перед выводом TOML."""

from typing import TypeAlias
from unicodedata import decimal

from lark import Token

from .parser import ConfigError, Declaration, Expression, Reference

Value: TypeAlias = int | tuple["Value", ...]
MAX_INTEGER = str((1 << 63) - 1)


def read_integer(token: Token) -> int:
    """Нормализовать десятичную запись и проверить диапазон TOML."""
    text = token if token.isascii() else "".join(str(decimal(d)) for d in token)
    digits = text.lstrip("0") or "0"
    length = len(digits)
    if length > len(MAX_INTEGER) or (
        length == len(MAX_INTEGER) and digits > MAX_INTEGER
    ):
        message = f"целое число превышает максимум TOML {MAX_INTEGER}"
        raise ConfigError(message, token.line, token.column)
    return int(digits)


class Evaluator:
    """Разрешить ссылки, включая ссылки на объявления ниже по тексту."""

    def __init__(self, declarations: tuple[Declaration, ...]):
        self.declarations: dict[str, Declaration] = {}
        self.resolved: dict[str, Value] = {}
        self.active: set[str] = set()
        for declaration in declarations:
            name = declaration.name
            if name in self.declarations:
                message = f"константа {str(name)!r} уже объявлена"
                raise ConfigError(message, name.line, name.column)
            self.declarations[str(name)] = declaration

    def evaluate(self, expression: Expression) -> Value:
        """Заменить ссылки значениями, в том числе внутри массивов."""
        if isinstance(expression, Token):
            return read_integer(expression)
        if isinstance(expression, Reference):
            return self.resolve_name(expression.name)
        return tuple(self.evaluate(item) for item in expression)

    def resolve_name(self, name: Token) -> Value:
        """Вычислить значение константы и сохранить его для следующих ссылок."""
        key = str(name)
        declaration = self.declarations.get(key)
        if declaration is None:
            message = f"константа {key!r} не объявлена"
            raise ConfigError(message, name.line, name.column)
        if key in self.active:
            message = f"циклическая ссылка на константу {key!r}"
            raise ConfigError(message, name.line, name.column)
        if key not in self.resolved:
            self.active.add(key)
            try:
                self.resolved[key] = self.evaluate(declaration.expression)
            finally:
                self.active.remove(key)
        return self.resolved[key]


def resolve(declarations: tuple[Declaration, ...]) -> dict[str, Value]:
    """Вычислить константы и сохранить порядок исходных объявлений."""
    evaluator = Evaluator(declarations)
    values = {}
    for declaration in declarations:
        name = declaration.name
        try:
            values[str(name)] = evaluator.resolve_name(name)
        except RecursionError:
            message = "слишком глубокая вложенность массива или цепочка ссылок"
            raise ConfigError(message, name.line, name.column) from None
    return values
