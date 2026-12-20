"""Fetch current conditions from OpenWeatherMap and derive extra metrics.

Kept free of hardware imports so the parsing and maths can be unit-tested
on a normal computer with CPython.
"""
import math

OWM_URL = "https://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric"

# Magnus formula coefficients (Sonntag 1990), valid roughly -45 °C .. 60 °C
MAGNUS_A = 17.62
MAGNUS_B = 243.12


def dew_point(temp_c, humidity_pct):
    """Dew point in °C from air temperature (°C) and relative humidity (%)."""
    gamma = (MAGNUS_A * temp_c) / (MAGNUS_B + temp_c) + math.log(humidity_pct / 100.0)
    return (MAGNUS_B * gamma) / (MAGNUS_A - gamma)


def parse(data):
    """Turn an OpenWeatherMap /weather JSON payload into the readings we publish."""
    main = data["main"]
    temp = main["temp"]
    humidity = main["humidity"]
    return {
        "temp": temp,                                   # °C
        "humidity": humidity,                           # %
        "pressure": main["pressure"],                   # hPa
        "wind": data["wind"]["speed"],                  # m/s
        "visibility": data.get("visibility", 0) / 1000, # km
        "feels_like": main["feels_like"],               # °C
        "dew_point": round(dew_point(temp, humidity), 1),  # °C
    }


def fetch(city, api_key):
    """Request current weather. Returns a readings dict, or None on failure."""
    import urequests  # MicroPython-only; imported here so tests can run on CPython

    try:
        response = urequests.get(OWM_URL.format(city=city, key=api_key))
        try:
            if response.status_code != 200:
                print("OpenWeatherMap HTTP", response.status_code)
                return None
            return parse(response.json())
        finally:
            response.close()
    except Exception as e:
        print("Failed to fetch weather:", e)
        return None
