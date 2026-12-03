from unittest.mock import MagicMock, patch

import pytest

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


def test_aeroplane_validation_and_properties() -> None:
    a1 = Aeroplane("  AFL123 ", "Russia", 250.5, 10000.0, on_ground=False)
    a2 = Aeroplane(None, None, None, -50, on_ground=True)

    assert a1.callsign == "AFL123"
    assert a1.origin_country == "Russia"
    assert a1.velocity == 250.5
    assert a1.baro_altitude == 10000.0
    assert a1.on_ground is False
    assert "Высота: 10000.0 м" in str(a1)

    assert a2.callsign == "UNKNOWN"
    assert a2.origin_country == "Unknown"
    assert a2.velocity == 0.0
    assert a2.baro_altitude == 0.0
    assert a2.on_ground is True
    assert "На земле" in str(a2)


def test_aeroplane_comparisons_and_casting() -> None:
    raw_states = [
        ["abc1", "AFL100 ", "Russia", 0, 0, 0.0, 0.0, 10000.0, False, 240.0],
        ["abc2", "AFL200 ", "Russia", 0, 0, 0.0, 0.0, 10000.0, False, 260.0],
        ["abc3", "AFL300 ", "Russia", 0, 0, 0.0, 0.0, 5000.0, False, 240.0],
    ]
    planes = Aeroplane.cast_to_object_list(raw_states)
    assert len(planes) == 3

    a1, a2, a3 = planes
    assert a1 == a2
    assert a1 <= a2
    assert a1 >= a2
    assert a3 < a1
    assert a1 > a3
    assert (a1 == "not_a_plane") is False
    with pytest.raises(TypeError):
        _ = a1 < "not_a_plane"

    assert a2.compare_velocity(a1) == 1
    assert a1.compare_velocity(a2) == -1
    assert a1.compare_velocity(a3) == 0


def test_json_saver(tmp_path) -> None:
    test_file = tmp_path / "test_aero.json"
    saver = JSONSaver(str(test_file))
    aero = Aeroplane("UAL1621", "United States", 268.79, 10203.18)

    saver.add_aeroplane(aero)
    saver.add_aeroplane(aero)
    assert len(saver.get_aeroplanes()) == 1
    assert len(saver.get_aeroplanes(origin_country="United States")) == 1

    test_file.write_text("broken json", encoding="utf-8")
    assert saver.get_aeroplanes() == []

    saver.add_aeroplane(aero)
    saver.delete_aeroplane(aero)
    assert len(saver.get_aeroplanes()) == 0


def test_utils_filtering_sorting_and_printing(capsys) -> None:
    a1 = Aeroplane("A1", "Spain", 200, 5000)
    a2 = Aeroplane("A2", "France", 220, 11000)
    a3 = Aeroplane("A3", "Spain", 210, 8000)
    planes = [a1, a2, a3]

    assert len(filter_aeroplanes(planes, [])) == 3
    filtered = filter_aeroplanes(planes, ["Spain"])
    assert len(filtered) == 2

    assert len(get_aeroplanes_by_altitude(filtered, "")) == 2
    ranged = get_aeroplanes_by_altitude(filtered, "6000 - 9000")
    assert len(ranged) == 1
    assert ranged[0].callsign == "A3"
    assert len(get_aeroplanes_by_altitude(filtered, "invalid-range")) == 2

    sorted_list = sort_aeroplanes(filtered)
    assert sorted_list[0].callsign == "A3"
    assert len(get_top_aeroplanes(sorted_list, 1)) == 1

    print_aeroplanes([])
    assert "не найдены" in capsys.readouterr().out
    print_aeroplanes([a3])
    assert "1. Рейс: A3" in capsys.readouterr().out


@patch("src.api.requests.get")
def test_api_connect_and_errors(mock_get: MagicMock) -> None:
    mock_response = MagicMock()
    mock_response.json.side_effect = [
        [{"boundingbox": ["36.0", "43.8", "-9.3", "4.3"]}],
        {"states": [["abc123", "IBE345", "Spain", 0, 0, 0.0, 0.0, 9500.0, False, 230.0]]},
        [],
    ]
    mock_get.return_value = mock_response

    api = AeroplanesAPI()
    states = api.get_aeroplanes("Spain")
    assert len(states) == 1
    assert states[0][1] == "IBE345"

    with pytest.raises(ValueError, match="не найдена"):
        api.get_aeroplanes("Atlantis")
