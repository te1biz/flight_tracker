from typing import Any


class Aeroplane:
    """Класс для представления информации о самолете."""

    __slots__ = (
        "__callsign",
        "__origin_country",
        "__velocity",
        "__baro_altitude",
        "__on_ground",
    )

    def __init__(
        self,
        callsign: str | None,
        origin_country: str | None,
        velocity: float | None,
        baro_altitude: float | None,
        on_ground: bool = False,
    ) -> None:
        self.__callsign = self.__validate_str(callsign, default="UNKNOWN")
        self.__origin_country = self.__validate_str(origin_country, default="Unknown")
        self.__velocity = self.__validate_float(velocity)
        self.__baro_altitude = self.__validate_float(baro_altitude)
        self.__on_ground = bool(on_ground)

    @staticmethod
    def __validate_str(value: str | None, default: str) -> str:
        if isinstance(value, str) and value.strip():
            return value.strip()
        return default

    @staticmethod
    def __validate_float(value: float | int | None) -> float:
        if isinstance(value, (int, float)) and value >= 0:
            return float(value)
        return 0.0

    @property
    def callsign(self) -> str:
        return self.__callsign

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @property
    def velocity(self) -> float:
        return self.__velocity

    @property
    def baro_altitude(self) -> float:
        return self.__baro_altitude

    @property
    def on_ground(self) -> bool:
        return self.__on_ground

    def to_dict(self) -> dict[str, Any]:
        """Преобразует объект в словарь для сохранения в JSON."""
        return {
            "callsign": self.__callsign,
            "origin_country": self.__origin_country,
            "velocity": self.__velocity,
            "baro_altitude": self.__baro_altitude,
            "on_ground": self.__on_ground,
        }

    @classmethod
    def cast_to_object_list(cls, raw_states: list[list[Any]]) -> list["Aeroplane"]:
        """Преобразует сырой ответ OpenSky API в список объектов Aeroplane."""
        aeroplanes = []
        for state in raw_states:
            aeroplanes.append(
                cls(
                    callsign=state[1],
                    origin_country=state[2],
                    baro_altitude=state[7],
                    on_ground=state[8],
                    velocity=state[9],
                )
            )
        return aeroplanes

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__baro_altitude == other.__baro_altitude

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__baro_altitude < other.__baro_altitude

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__baro_altitude <= other.__baro_altitude

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__baro_altitude > other.__baro_altitude

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__baro_altitude >= other.__baro_altitude

    def compare_velocity(self, other: "Aeroplane") -> int:
        """Сравнение самолетов по скорости: 1 если быстрее, -1 если медленнее, 0 если равны."""
        if self.__velocity > other.__velocity:
            return 1
        elif self.__velocity < other.__velocity:
            return -1
        return 0

    def __str__(self) -> str:
        status = "На земле" if self.__on_ground else f"Высота: {self.__baro_altitude} м"
        return (
            f"Рейс: {self.__callsign} | Страна: {self.__origin_country} | "
            f"Скорость: {self.__velocity} м/с | {status}"
        )
