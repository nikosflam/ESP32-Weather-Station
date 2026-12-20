"""Push readings to Blynk Cloud virtual pins over the HTTP API."""

BLYNK_URL = "https://blynk.cloud/external/api/update"

# Which reading goes to which virtual pin on the Blynk dashboard
PIN_MAP = {
    "V0": "temp",
    "V1": "humidity",
    "V2": "pressure",
    "V3": "wind",
    "V4": "visibility",
    "V5": "dew_point",
    "V6": "feels_like",
}


def send(readings, token):
    """Update every mapped virtual pin. Returns True if all updates succeeded."""
    import urequests

    ok = True
    for pin, key in PIN_MAP.items():
        url = "{}?token={}&{}={}".format(BLYNK_URL, token, pin, readings[key])
        try:
            response = urequests.get(url)
            if response.status_code != 200:
                print("Blynk", pin, "HTTP", response.status_code)
                ok = False
            # Close every response: the ESP32 only has a handful of sockets
            response.close()
        except Exception as e:
            print("Blynk send error on", pin, ":", e)
            ok = False
    return ok
