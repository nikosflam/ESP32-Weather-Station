import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import pytest

import weather

# Trimmed OpenWeatherMap payload matching the values seen in the Wokwi run
SAMPLE = {
    "main": {"temp": 22.02, "feels_like": 21.64, "pressure": 1017, "humidity": 52},
    "wind": {"speed": 4.47},
    "visibility": 10000,
}


def test_parse_maps_fields_and_units():
    r = weather.parse(SAMPLE)
    assert r["temp"] == 22.02
    assert r["humidity"] == 52
    assert r["pressure"] == 1017
    assert r["wind"] == 4.47
    assert r["visibility"] == 10.0
    assert r["feels_like"] == 21.64


def test_missing_visibility_defaults_to_zero():
    data = dict(SAMPLE)
    del data["visibility"]
    assert weather.parse(data)["visibility"] == 0


@pytest.mark.parametrize(
    "temp, rh, expected",
    [
        (22.02, 52, 11.7),  # the reading from the screenshots (original code gave 30.8)
        (20.0, 100, 20.0),  # saturated air: dew point equals temperature
        (30.0, 50, 18.4),
        (0.0, 80, -3.0),
    ],
)
def test_dew_point_reference_values(temp, rh, expected):
    assert weather.dew_point(temp, rh) == pytest.approx(expected, abs=0.15)


def test_dew_point_never_exceeds_temperature():
    for temp in (-10, 0, 15, 35):
        for rh in (10, 40, 70, 99):
            assert weather.dew_point(temp, rh) <= temp
