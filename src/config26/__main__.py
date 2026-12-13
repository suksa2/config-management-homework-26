"""Командная строка транслятора."""

import sys

from .evaluator import resolve
from .parser import ConfigError, parse
from .toml_output import format_toml


def main() -> int:
    """Прочитать учебный язык из stdin и записать TOML в stdout."""
    try:
        source = sys.stdin.buffer.read().decode("utf-8-sig")
        values = resolve(parse(source))
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print("Ошибка: исходный текст должен быть в UTF-8", file=sys.stderr)
        return 1
    sys.stdout.write(format_toml(values))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
