import network
import time
from machine import Pin, reset
from mqtt import MQTTHandler
from hardware import LightHardware
from lighting import ScenePlayer, generate_twinkle_scene, generate_pulse_scene, generate_static_scene

try:
    from config import WIFI_SSID, WIFI_PASSWORD, MQTT_BROKER, DEVICE_ID
except ImportError:
    print("ERROR: config.py not found!")
    print("Please copy config.py to the device and update with your settings")
    raise

LOOP_INTERVAL = 20

hardware = None
scene_player = None

def log(message):
    print(f"[{time.ticks_ms()}] {message}")

def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    retry_count = 0
    max_retries = 10

    while True:
        if wlan.isconnected():
            log(f"Already connected to WiFi: {wlan.ifconfig()[0]}")
            return wlan

        log(f"Connecting to WiFi: {WIFI_SSID} (attempt {retry_count + 1}/{max_retries})")
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        max_wait = 10
        while max_wait > 0:
            if wlan.isconnected():
                log(f"Connected! IP: {wlan.ifconfig()[0]}")
                return wlan
            max_wait -= 1
            log(f"Waiting for connection... ({max_wait})")
            time.sleep(1)

        retry_count += 1
        if retry_count >= max_retries:
            log(f"Failed to connect after {max_retries} attempts. Resetting device...")
            time.sleep(2)
            reset()

        log(f"Failed to connect to WiFi, retrying in 2 seconds...")
        time.sleep(2)

def update_scene(mqtt):
    global scene_player

    try:
        state = mqtt.get_state()
        log(f"Updating scene: power={state['power']}, mode={state['mode']}")

        if not state['power']:
            scene_player.stop()
            log("Lights turned off")
        else:
            if state['mode'] == 'twinkle':
                scene = generate_twinkle_scene(state['speed'], state['brightness'])
                log(f"Loading twinkle scene (speed={state['speed']}, brightness={state['brightness']})")
            elif state['mode'] == 'pulse':
                scene = generate_pulse_scene(state['speed'], state['brightness'])
                log(f"Loading pulse scene (speed={state['speed']}, brightness={state['brightness']})")
            elif state['mode'] == 'static':
                scene = generate_static_scene(state['brightness'])
                log(f"Loading static scene (brightness={state['brightness']})")
            else:
                log(f"Unknown mode: {state['mode']}")
                return

            scene_player.load_scene(scene)
    except Exception as e:
        log(f"Error updating scene: {e}")
        import sys
        sys.print_exception(e)

def on_action(control, value):
    global hardware, scene_player, mqtt
    log(f"Action received: {control} = {value}")
    update_scene(mqtt)

def main():
    time.sleep(2)
    log("=== Christmas Tree Starting ===")
    log(f"Device ID: {DEVICE_ID}")

    wlan = connect_wifi()
    log("System ready!")

    global hardware, scene_player, mqtt
    log("Initializing hardware...")
    hardware = LightHardware()
    scene_player = ScenePlayer(hardware)

    mqtt = MQTTHandler(DEVICE_ID, MQTT_BROKER, on_action_callback=on_action)
    retry_count = 0
    max_retries = 10

    while not mqtt.connect():
        retry_count += 1
        log(f"Failed to connect to MQTT (attempt {retry_count}/{max_retries}), retrying in 5 seconds...")

        if retry_count >= max_retries:
            log(f"Failed to connect to MQTT after {max_retries} attempts. Resetting device...")
            time.sleep(2)
            reset()

        time.sleep(5)

    log(f"Connected to MQTT broker: {MQTT_BROKER}")

    update_scene(mqtt)

    last_time = time.ticks_ms()

    while True:
        current_time = time.ticks_ms()

        if time.ticks_diff(current_time, last_time) >= LOOP_INTERVAL:
            mqtt.check_msg()
            scene_player.update(current_time)
            hardware.update_both_directions()
            last_time = current_time

        time.sleep_ms(1)

if __name__ == "__main__":
    main()
