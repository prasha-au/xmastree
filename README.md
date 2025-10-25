# XMas Tree Lights

This small project powers my Christmas tree lights for up to 3 months a year. It links in with my [Homenode](https://prasha.au/projects/homenode) home automation system which will explain the odd MQTT message topics. It was originally written in [NodeJS](https://github.com/prasha-au/xmastree/tree/rpi_node_version?tab=readme-ov-file) to run on a RPi but I got AI to rewrite it ([and write me a summary](./AI_Refactor.md)).


## Hardware

### Parts
- ESP8266 NodeMCU (MicroPython)
- 1 [L298N Motor Driver](https://components101.com/modules/l293n-motor-driver-module)
- 1 LED string (for star)
- [2 reversible LED strings](https://www.aliexpress.com/item/1005006060314254.html) (find one with "modes")


### Wiring (ESP8266 GPIO Pins)
- **Star**: GPIO14 (D5) - PWM for brightness
- **Light 1**:
  - GPIO12 (D6) - PWM for brightness (ENA)
  - GPIO13 (D7) - Positive direction (IN1)
  - GPIO5 (D1) - Negative direction (IN2)
- **Light 2**:
  - GPIO4 (D2) - PWM for brightness (ENB)
  - GPIO0 (D3) - Positive direction (IN3)
  - GPIO16 (D0) - Negative direction (IN4)


## Device Setup

### Flash MicroPython
1. Download latest MicroPython firmware for ESP8266 from [micropython.org](https://micropython.org/download/ESP8266_GENERIC/)
2. Flash using esptool:
```bash
esptool write_flash --flash_size=detect 0 ESP8266_GENERIC-20250911-v1.26.1.bin
```

### Install Dependencies
```bash
mpremote mip install umqtt.robust
```

### Setup configuration
Edit `src/config.py` with your settings:
```python
WIFI_SSID = "your_wifi_name"
WIFI_PASSWORD = "your_wifi_password"
MQTT_BROKER = "192.168.1.4"
DEVICE_ID = "xmastree"
```


### Upload Code
```bash
mpremote cp src/config.py :config.py
mpremote cp src/hardware.py :hardware.py
mpremote cp src/lighting.py :lighting.py
mpremote cp src/mqtt.py :mqtt.py
mpremote cp src/main.py :main.py
mpremote reset
mpremote
```

