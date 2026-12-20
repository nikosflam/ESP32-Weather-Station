# ESP32 Weather Station (MicroPython · OpenWeatherMap · Blynk)

An IoT weather-reporting system. An ESP32 running MicroPython joins Wi-Fi, pulls the current conditions for a city from the OpenWeatherMap API, works out the dew point on the device, and pushes everything to a live **Blynk** dashboard every 10 minutes. The whole thing was developed and tested in the **Wokwi** simulator, so no physical hardware was needed.

> University group project (Group 4), Democritus University of Thrace, Kavala · May 2025
> Supervisor: Dr. Thomas Lagkas

![Blynk dashboard](docs/images/blynk-dashboard.png)

## How it works

```mermaid
flowchart LR
    OWM[OpenWeatherMap API] -- JSON over HTTPS --> ESP[ESP32 · MicroPython<br/>Wokwi simulator]
    ESP -- virtual pin updates --> BLYNK[Blynk Cloud]
    BLYNK --> USER[Web / mobile dashboard]
```

1. **Connect:** the ESP32 joins Wi-Fi (in Wokwi this is the open `Wokwi-GUEST` network). If the link drops, it reconnects on the next cycle.
2. **Fetch:** it sends an HTTPS request to OpenWeatherMap `/data/2.5/weather` (metric units).
3. **Process:** it extracts temperature, humidity, pressure, wind speed, visibility and feels-like temperature, then calculates the dew point with the Magnus formula.
4. **Publish:** each value is written to a Blynk virtual pin through the Blynk HTTP API.
5. **Sleep:** the device waits `UPDATE_INTERVAL_S` (600 s by default) and starts again.

### Blynk virtual pins

| Pin | Reading           | Unit |
|-----|-------------------|------|
| V0  | Temperature       | °C   |
| V1  | Humidity          | %    |
| V2  | Pressure          | hPa  |
| V3  | Wind speed        | m/s  |
| V4  | Visibility        | km   |
| V5  | Dew point         | °C   |
| V6  | Feels-like        | °C   |

When you create the datastreams in Blynk, give each one a sensible range. For example, pressure needs roughly 950–1050 hPa. The default 0–100 range clips the value, which is why the dashboard screenshot shows pressure stuck at 100.

## Project structure

```
esp32-weather-station/
├── src/
│   ├── main.py             # entry point: Wi-Fi + main loop
│   ├── weather.py          # OpenWeatherMap fetch, parsing, dew point
│   ├── blynk.py            # Blynk virtual-pin publishing
│   └── config.example.py   # template for credentials and settings
├── tests/
│   └── test_weather.py     # host-side unit tests (CPython + pytest)
├── diagram.json            # Wokwi circuit (ESP32 DevKit C v4)
└── docs/images/            # screenshots
```

`weather.py` has no hardware imports at module level, so its parsing and maths can be tested on a normal computer.

## Running it

### 1. Get the API keys
- **OpenWeatherMap:** create a free account and copy an API key.
- **Blynk:** create a template and a device, add datastreams V0–V6 (type *Double*), and copy the device's **auth token**.

### 2. Configure
```bash
cp src/config.example.py src/config.py
# then edit src/config.py with your keys, Wi-Fi and city
```
`config.py` is git-ignored, so your keys stay out of the repository.

### 3a. Run in Wokwi (no hardware)
1. Create a new **ESP32 MicroPython** project on [wokwi.com](https://wokwi.com).
2. Replace its `diagram.json` with the one in this repo.
3. Add `main.py`, `weather.py`, `blynk.py` and your `config.py` as project files.
4. Press **Start**. The serial monitor shows each reading and the Blynk dashboard updates.

![Wokwi simulation](docs/images/wokwi-simulation.png)

### 3b. Run on a real ESP32
Flash MicroPython onto the board, then copy the files with [`mpremote`](https://docs.micropython.org/en/latest/reference/mpremote.html):
```bash
mpremote cp src/main.py src/weather.py src/blynk.py src/config.py :
mpremote reset
```

### Tests
```bash
pip install pytest
pytest
```

## Improvements over the coursework version

The original submission was a single script. This repo is a cleaned-up version of it:

- **Dew point fix.** The original formula added `RH/100` where the Magnus formula needs `ln(RH/100)`. That gave a dew point of 30.8 °C for air at 22 °C, which is physically impossible. With the fix the same reading gives 11.7 °C, and a unit test covers it.
- **Secrets moved out of source.** Credentials were hard-coded in the script. They now live in a git-ignored `config.py`.
- **Resource handling.** Every HTTP response is now closed. The original left the Blynk responses open, which can exhaust the ESP32's small socket pool on a long-running device.
- **Robustness.** Wi-Fi now has a connect timeout and reconnects automatically, the code checks HTTP status codes, and HTTPS is used for both APIs.
- **Structure and tests.** The script is split into small modules, and the logic that doesn't touch hardware is unit-tested.

## Limitations and next steps

- Weather comes from an online API, not a local sensor. Adding a DHT22 or BME280 would make it a true local station.
- There is no history on the device. Blynk keeps a time series, but the device doesn't store or retry failed readings.
- Possible additions: alerts for extreme values (Blynk events), batching all pins into a single request, and deep sleep between updates for battery operation.

## Team

Group 4: Ioannis Karagiannis, Nikolaos Flamourtzoglou, Charisios Vasilopoulos, Athanasios Siakis

## Tech stack

ESP32 · MicroPython · OpenWeatherMap API · Blynk IoT · Wokwi
