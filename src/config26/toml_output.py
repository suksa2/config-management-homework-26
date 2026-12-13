"""Вывод чисел и массивов в формате TOML."""

from .evaluator import Value


def format_value(value: Value) -> str:
    """Записать число или вложенный массив без рекурсии форматирования."""
    parts = []
    pending: list[Value | str] = [value]
    while pending:
        item = pending.pop()
        if isinstance(item, tuple):
            parts.append("[")
            pending.append("]")
            for index in reversed(range(len(item))):
                pending.append(item[index])
                if index:
                    pending.append(", ")
        else:
            parts.append(str(item))
    return "".join(parts)


def format_toml(values: dict[str, Value]) -> str:
    """Вывести объявления как пары ключ–значение на верхнем уровне."""
    return "".join(
        f"{name} = {format_value(value)}\n" for name, value in values.items()
    )
