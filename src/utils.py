from src.models import Aeroplane


def filter_aeroplanes(
    aeroplanes: list[Aeroplane], countries: list[str]
) -> list[Aeroplane]:
    """Фильтрует самолеты по списку стран регистрации."""
    if not countries:
        return aeroplanes
    normalized = {c.lower() for c in countries}
    return [a for a in aeroplanes if a.origin_country.lower() in normalized]


def get_aeroplanes_by_altitude(
    aeroplanes: list[Aeroplane], altitude_range: str
) -> list[Aeroplane]:
    """Фильтрует самолеты по диапазону высот (формат ввода: 'min - max')."""
    if not altitude_range.strip():
        return aeroplanes
    try:
        min_alt, max_alt = map(float, altitude_range.replace(" ", "").split("-"))
    except ValueError:
        print("Некорректный формат диапазона. Фильтр по высоте пропущен.")
        return aeroplanes
    return [a for a in aeroplanes if min_alt <= a.baro_altitude <= max_alt]


def sort_aeroplanes(aeroplanes: list[Aeroplane]) -> list[Aeroplane]:
    """Сортирует самолеты по убыванию высоты полета."""
    return sorted(aeroplanes, reverse=True)


def get_top_aeroplanes(aeroplanes: list[Aeroplane], top_n: int) -> list[Aeroplane]:
    """Возвращает топ N самолетов."""
    return aeroplanes[:top_n]


def print_aeroplanes(aeroplanes: list[Aeroplane]) -> None:
    """Выводит список самолетов в консоль."""
    if not aeroplanes:
        print("Самолеты по заданным критериям не найдены.")
        return
    for idx, aero in enumerate(aeroplanes, start=1):
        print(f"{idx}. {aero}")
