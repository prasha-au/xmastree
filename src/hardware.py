from machine import Pin, PWM
import time

PIN_MAP = {
    'star': {
        'pwm': 14,
    },
    'light1': {
        'pwm': 12,
        'pos': 13,
        'neg': 5,
    },
    'light2': {
        'pwm': 4,
        'pos': 0,
        'neg': 16,
    }
}

PWM_FREQ = 1000
PWM_MAX = 1023

class LightHardware:

    def __init__(self):
        self.star_pwm = PWM(Pin(PIN_MAP['star']['pwm']), freq=PWM_FREQ)

        self.light1_pwm = PWM(Pin(PIN_MAP['light1']['pwm']), freq=PWM_FREQ)
        self.light1_pos = Pin(PIN_MAP['light1']['pos'], Pin.OUT)
        self.light1_neg = Pin(PIN_MAP['light1']['neg'], Pin.OUT)

        self.light2_pwm = PWM(Pin(PIN_MAP['light2']['pwm']), freq=PWM_FREQ)
        self.light2_pos = Pin(PIN_MAP['light2']['pos'], Pin.OUT)
        self.light2_neg = Pin(PIN_MAP['light2']['neg'], Pin.OUT)

        self._set_all_off()

        self.direction_toggle = False
        self.last_direction_update = 0
        self.direction_interval_ms = 1000

    def _set_all_off(self):
        self.star_pwm.duty(0)
        self.light1_pwm.duty(0)
        self.light2_pwm.duty(0)
        self.light1_pos.value(0)
        self.light1_neg.value(0)
        self.light2_pos.value(0)
        self.light2_neg.value(0)

    def _brightness_to_pwm(self, brightness_percent):
        if brightness_percent < 0:
            brightness_percent = 0
        elif brightness_percent > 100:
            brightness_percent = 100
        return int(PWM_MAX * (brightness_percent / 100))

    def _set_direction(self, pos_pin, neg_pin, direction):
        if direction == 'positive':
            pos_pin.value(1)
            neg_pin.value(0)
        elif direction == 'negative':
            pos_pin.value(0)
            neg_pin.value(1)
        elif direction == 'both':
            pass
        else:
            pos_pin.value(1)
            neg_pin.value(0)

    def set_light_state(self, state):
        star_duty = self._brightness_to_pwm(state['star']['brightness'])
        self.star_pwm.duty(star_duty)

        light1_duty = self._brightness_to_pwm(state['light1']['brightness'])
        self.light1_pwm.duty(light1_duty)

        light2_duty = self._brightness_to_pwm(state['light2']['brightness'])
        self.light2_pwm.duty(light2_duty)

        self._set_direction(
            self.light1_pos,
            self.light1_neg,
            state['light1']['direction']
        )
        self._set_direction(
            self.light2_pos,
            self.light2_neg,
            state['light2']['direction']
        )

        self.light1_direction = state['light1']['direction']
        self.light2_direction = state['light2']['direction']

    def update_both_directions(self):
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, self.last_direction_update) >= self.direction_interval_ms:
            self.direction_toggle = not self.direction_toggle
            self.last_direction_update = current_time

            if hasattr(self, 'light1_direction') and self.light1_direction == 'both':
                if self.direction_toggle:
                    self.light1_pos.value(1)
                    self.light1_neg.value(0)
                else:
                    self.light1_pos.value(0)
                    self.light1_neg.value(1)

            if hasattr(self, 'light2_direction') and self.light2_direction == 'both':
                if self.direction_toggle:
                    self.light2_pos.value(1)
                    self.light2_neg.value(0)
                else:
                    self.light2_pos.value(0)
                    self.light2_neg.value(1)

    def turn_off(self):
        self._set_all_off()


def create_off_state():
    return {
        'star': {'brightness': 0},
        'light1': {'brightness': 0, 'direction': 'positive'},
        'light2': {'brightness': 0, 'direction': 'positive'}
    }
