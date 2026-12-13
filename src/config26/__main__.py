"""Командная строка транслятора."""

import sys

from .evaluator import resolve
from .parser import ConfigError, parse


def main() -> int:
    """Проверить документ из стандартного ввода и вычислить константы."""
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        resolve(parse(source))
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print("Ошибка: исходный текст должен быть в UTF-8", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
