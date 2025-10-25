from umqtt.robust import MQTTClient
import ujson as json


class MQTTHandler:

    def __init__(self, device_id, broker, on_action_callback=None):
        self.device_id = device_id
        self.broker = broker
        self.client = None
        self.on_action_callback = on_action_callback

        self.state = {
            'power': True,
            'mode': 'static',
            'brightness': 1,
            'speed': 35
        }

    def connect(self):
        try:
            self.client = MQTTClient(self.device_id, self.broker)
            self.client.set_callback(self._message_handler)
            self.client.connect()

            self.client.subscribe(f"device/runAction/{self.device_id}".encode('utf-8'))
            self.client.subscribe(b"device/requestRegister")

            self.publish_status()

            return True
        except Exception as e:
            print(f"MQTT connect failed: {e}")
            return False

    def _message_handler(self, topic, msg):
        topic_str = topic.decode('utf-8')
        msg_str = msg.decode('utf-8')

        print(f"MQTT << {topic_str}: {msg_str}")

        try:
            if topic_str == "device/requestRegister":
                print("Received register request")
                self.publish_status()

            elif topic_str == f"device/runAction/{self.device_id}":
                payload = json.loads(msg_str)
                self._handle_action(payload.get('data', {}))

        except Exception as e:
            print(f"Error handling message: {e}")

    def _handle_action(self, data):
        control = data.get('control')
        value = data.get('value')

        print(f"Action: control={control}, value={value}")

        if control == 'power':
            self.state['power'] = bool(value) if value is not None else not self.state['power']

        elif control.startswith('mode_'):
            mode = control.replace('mode_', '')
            if mode in ['twinkle', 'pulse', 'static']:
                self.state['mode'] = mode
                self.state['power'] = True

        elif control == 'brightness':
            self.state['brightness'] = max(0, min(100, int(value)))
            self.state['power'] = True

        elif control == 'speed':
            self.state['speed'] = max(0, min(100, int(value)))
            self.state['power'] = True

        elif control == 'resetState':
            self.state = {
                'power': True,
                'mode': 'twinkle',
                'brightness': 100,
                'speed': 35
            }

        if self.on_action_callback:
            self.on_action_callback(control, value)

        self.publish_status()

    def publish_status(self):
        controls = {
            'power': {
                'type': 'toggle',
                'label': 'Turn Off' if self.state['power'] else 'Turn On',
                'state': self.state['power']
            },
            'brightness': {
                'type': 'slider',
                'label': 'Brightness',
                'state': self.state['brightness']
            },
            'speed': {
                'type': 'slider',
                'label': 'Speed',
                'state': self.state['speed']
            },
            'resetState': {
                'type': 'simple',
                'label': 'Reset'
            }
        }

        controls['mode_twinkle'] = {
            'type': 'toggle',
            'label': 'Twinkle',
            'state': self.state['mode'] == 'twinkle'
        }
        controls['mode_pulse'] = {
            'type': 'toggle',
            'label': 'Pulse',
            'state': self.state['mode'] == 'pulse'
        }
        controls['mode_static'] = {
            'type': 'toggle',
            'label': 'Static',
            'state': self.state['mode'] == 'static'
        }

        status = {
            'id': self.device_id,
            'name': 'Christmas Tree',
            'controls': controls
        }

        self.publish(f"device/update/{self.device_id}", status)
        print(f"Published status: power={self.state['power']}, mode={self.state['mode']}, brightness={self.state['brightness']}, speed={self.state['speed']}")

    def get_state(self):
        return self.state.copy()

    def publish(self, topic, message, retain=False):
        if not self.client:
            return False

        try:
            if isinstance(message, dict):
                payload = json.dumps(message)
            else:
                payload = str(message)

            self.client.publish(
                topic.encode('utf-8'),
                payload.encode('utf-8'),
                retain=retain
            )
            return True
        except Exception as e:
            print(f"MQTT publish failed: {e}")
            return False

    def check_msg(self):
        if self.client:
            try:
                self.client.check_msg()
            except Exception as e:
                print(f"MQTT check_msg error: {e}")

    def disconnect(self):
        if self.client:
            try:
                self.client.disconnect()
            except:
                pass
