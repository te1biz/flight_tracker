from src.api import AeroplanesAPI
from src.models import Aeroplane
from src.storage import JSONSaver
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_top_aeroplanes,
    print_aeroplanes,
    sort_aeroplanes,
)


def user_interaction() -> None:
    api = AeroplanesAPI()
    json_saver = JSONSaver()

    country = input(
        "Введите название страны для поиска (например, Spain или Russia): "
    ).strip()
    try:
        raw_data = api.get_aeroplanes(country)
    except Exception as e:
        print(f"Ошибка при получении данных: {e}")
        return

    aeroplanes = Aeroplane.cast_to_object_list(raw_data)
    print(f"Найдено самолетов в воздушном пространстве: {len(aeroplanes)}")

    for aero in aeroplanes:
        json_saver.add_aeroplane(aero)

    try:
        top_n = int(input("Введите количество самолетов для вывода в топ N: "))
    except ValueError:
        top_n = 10
        print("Введено не число, установлено значение по умолчанию: 10.")

    filter_words = input(
        "Введите страны регистрации для фильтрации через пробел (или Enter для пропуска): "
    ).split()
    altitude_range = input(
        "Введите диапазон высот в метрах (например, 5000 - 12000, или Enter для пропуска): "
    )

    filtered = filter_aeroplanes(aeroplanes, filter_words)
    ranged = get_aeroplanes_by_altitude(filtered, altitude_range)
    sorted_aeros = sort_aeroplanes(ranged)
    top_aeros = get_top_aeroplanes(sorted_aeros, top_n)

    print("\n--- Результаты поиска ---")
    print_aeroplanes(top_aeros)


if __name__ == "__main__":
    user_interaction()
