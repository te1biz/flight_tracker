from abc import ABC, abstractmethod
from typing import Any
import requests


class BaseAPI(ABC):
    @abstractmethod
    def _connect(self, url: str, params: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        pass


class AeroplanesAPI(BaseAPI):
    def __init__(self) -> None:
        self.__nominatim_url = "https://" + "nominatim.openstreetmap.org/search"
        self.__opensky_url = "https://" + "opensky-network.org/api/states/all"
        self.__headers = {"User-Agent": "FlightTrackerStudentApp/1.0"}

    def _connect(self, url: str, params: dict[str, Any], headers: dict[str, str] | None = None) -> Any:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        return response.json()

    def __get_country_boundingbox(self, country: str) -> list[str]:
        params = {"q": country, "format": "json", "limit": 1}
        data = self._connect(self.__nominatim_url, params=params, headers=self.__headers)
        if not data:
            raise ValueError(f"Страна '{country}' не найдена.")
        return data[0]["boundingbox"]

    def get_aeroplanes(self, country: str) -> list[list[Any]]:
        bbox = self.__get_country_boundingbox(country)
        params = {
            "lamin": float(bbox[0]),
            "lamax": float(bbox[1]),
            "lomin": float(bbox[2]),
            "lomax": float(bbox[3]),
        }
        data = self._connect(self.__opensky_url, params=params)
        return data.get("states") or []
