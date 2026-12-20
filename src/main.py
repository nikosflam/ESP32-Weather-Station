"""ESP32 weather station: OpenWeatherMap -> ESP32 (MicroPython) -> Blynk."""
import network
import time

import blynk
import config
import weather

WIFI_TIMEOUT_S = 20


def connect_wifi():
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if sta.isconnected():
        return True

    print("Connecting to Wi-Fi", end="")
    sta.connect(config.WIFI_SSID, config.WIFI_PASSWORD)
    deadline = time.time() + WIFI_TIMEOUT_S
    while not sta.isconnected():
        if time.time() > deadline:
            print("\nWi-Fi connection timed out")
            return False
        print(".", end="")
        time.sleep(0.5)
    print("\nConnected:", sta.ifconfig()[0])
    return True


def run():
    while True:
        if connect_wifi():  # reconnects automatically if the link dropped
            readings = weather.fetch(config.CITY, config.OPENWEATHER_API_KEY)
            if readings:
                print("Weather:", readings)
                if blynk.send(readings, config.BLYNK_AUTH_TOKEN):
                    print("Data sent to Blynk")
            else:
                print("Skipping update due to error")
        time.sleep(config.UPDATE_INTERVAL_S)


run()
