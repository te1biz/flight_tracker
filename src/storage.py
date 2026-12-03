import json
import os
from abc import ABC, abstractmethod
from typing import Any

from src.models import Aeroplane


class BaseStorage(ABC):
    """Абстрактный класс для работы с хранилищем данных."""

    @abstractmethod
    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        pass

    @abstractmethod
    def get_aeroplanes(self, **criteria: Any) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        pass


class JSONSaver(BaseStorage):
    """Класс для сохранения информации о самолетах в JSON-файл."""

    def __init__(self, filename: str = "data/aeroplanes.json") -> None:
        self.__filename = filename
        directory = os.path.dirname(self.__filename)
        if directory:
            os.makedirs(directory, exist_ok=True)
        if not os.path.exists(self.__filename):
            with open(self.__filename, "w", encoding="utf-8") as file:
                json.dump([], file)

    def __read_file(self) -> list[dict[str, Any]]:
        with open(self.__filename, "r", encoding="utf-8") as file:
            try:
                data: list[dict[str, Any]] = json.load(file)
                return data
            except json.JSONDecodeError:
                return []

    def __write_file(self, data: list[dict[str, Any]]) -> None:
        with open(self.__filename, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)

    def add_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Добавляет самолет в файл, исключая дубликаты по позывному."""
        data = self.__read_file()
        aero_dict = aeroplane.to_dict()
        if not any(item["callsign"] == aero_dict["callsign"] for item in data):
            data.append(aero_dict)
            self.__write_file(data)

    def get_aeroplanes(self, **criteria: Any) -> list[dict[str, Any]]:
        """Возвращает записи из файла, соответствующие переданным критериям."""
        data = self.__read_file()
        if not criteria:
            return data
        return [item for item in data if all(item.get(key) == value for key, value in criteria.items())]

    def delete_aeroplane(self, aeroplane: Aeroplane) -> None:
        """Удаляет самолет из файла по его позывному."""
        data = self.__read_file()
        updated_data = [item for item in data if item["callsign"] != aeroplane.callsign]
        self.__write_file(updated_data)
