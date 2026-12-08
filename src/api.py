from abc import ABC, abstractmethod
from typing import Any

import requests


class BaseAPI(ABC):
    """Абстрактный класс для работы с внешними API."""

    @abstractmethod
    def _connect(self, url: str, params: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
        """Приватный метод для отправки HTTP-запроса и проверки статуса."""
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        """Метод для получения данных о самолетах по названию страны."""
        pass


class AeroplanesAPI(BaseAPI):
    """Класс для интеграции с Nominatim и OpenSky Network."""

    def __init__(self) -> None:
        self.__nominatim_url = "https://" + "nominatim.openstreetmap.org/search"
        self.__opensky_url = "https://" + "opensky-network.org/api/states/all"
        self.__headers = {"User-Agent": "FlightTrackerStudentApp/1.0"}

    def _connect(self, url: str, params: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json()

    def __get_country_boundingbox(self, country: str) -> list[str]:
        """Получает координаты границ страны [min_lat, max_lat, min_lon, max_lon]."""
        params = {"q": country, "format": "json", "limit": 1}
        data = self._connect(self.__nominatim_url, params=params, headers=self.__headers)
        if not data:
            raise ValueError(f"Страна '{country}' не найдена.")
        return list(data[0]["boundingbox"])

    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        """Получает список векторов состояний самолетов в воздушном пространстве страны."""
        bbox = self.__get_country_boundingbox(country)
        params = {
            "lamin": float(bbox[0]),
            "lamax": float(bbox[1]),
            "lomin": float(bbox[2]),
            "lomax": float(bbox[3]),
        }
        data = self._connect(self.__opensky_url, params=params)
        return list(data.get("states") or [])
