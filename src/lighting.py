import math


def brightness_percent(min_brightness, max_brightness, position):
    brightness_range = max_brightness - min_brightness
    if position <= 50:
        return min_brightness + round(brightness_range * (position / 50))
    else:
        return max_brightness - round(brightness_range * ((position - 50) / 50))


class TwinkleScene:

    def __init__(self, speed, brightness, interval=20):
        self.interval = interval
        self.speed = max(0, min(100, speed))
        self.brightness = max(1, min(100, brightness))
        total_duration = 5000 - math.floor(4800 * (self.speed / 100))

        self.star_frames = max(2, round((total_duration / 2) / interval))
        self.string_frames = max(2, round(total_duration / interval))
        self.quarter_offset = math.floor(self.string_frames / 4)

        self.star_min = max(1, round(self.brightness * 0.3))
        self.star_max = self.brightness
        self.string_min = max(1, round(self.brightness * 0.01))
        self.string_max = self.brightness

        self.frame_count = self.string_frames
        self.current_frame = 0

    def _get_star_brightness(self, idx):
        position = (idx / max(1, self.star_frames - 1)) * 100
        return brightness_percent(self.star_min, self.star_max, position)

    def _get_string_state(self, idx):
        half_frames = self.string_frames // 2

        if idx < half_frames:
            position = (idx / max(1, half_frames - 1)) * 100
            brightness = brightness_percent(self.string_min, self.string_max, position)
            direction = 'positive'
        else:
            local_idx = idx - half_frames
            position = (local_idx / max(1, half_frames - 1)) * 100
            brightness = brightness_percent(self.string_min, self.string_max, position)
            direction = 'negative'

        return {'brightness': brightness, 'direction': direction}

    def get_frame(self, idx):
        return {
            'star': {'brightness': self._get_star_brightness(idx % self.star_frames)},
            'light1': self._get_string_state(idx),
            'light2': self._get_string_state((idx + self.quarter_offset) % self.string_frames)
        }

    def __iter__(self):
        self.current_frame = 0
        return self

    def __next__(self):
        if self.current_frame >= self.frame_count:
            raise StopIteration
        frame = self.get_frame(self.current_frame)
        self.current_frame += 1
        return frame


class PulseScene:

    def __init__(self, speed, brightness, interval=20):
        self.interval = interval
        self.speed = max(0, min(100, speed))
        self.brightness = max(1, min(100, brightness))
        total_duration = 5000 - math.floor(4800 * (self.speed / 100))

        self.frame_count = max(2, round(total_duration / interval))
        self.min_brightness = max(1, round(self.brightness * 0.05))
        self.max_brightness = max(self.brightness, self.min_brightness)
        self.current_frame = 0

    def _get_brightness(self, idx):
        position = (idx / max(1, self.frame_count - 1)) * 100
        return brightness_percent(self.min_brightness, self.max_brightness, position)

    def get_frame(self, idx):
        brightness_val = self._get_brightness(idx)
        return {
            'star': {'brightness': brightness_val},
            'light1': {'brightness': brightness_val, 'direction': 'both'},
            'light2': {'brightness': brightness_val, 'direction': 'both'}
        }

    def __iter__(self):
        self.current_frame = 0
        return self

    def __next__(self):
        if self.current_frame >= self.frame_count:
            raise StopIteration
        frame = self.get_frame(self.current_frame)
        self.current_frame += 1
        return frame


class StaticScene:

    def __init__(self, brightness, interval=20):
        self.interval = interval
        self.brightness = max(1, min(100, brightness))
        self.frame_count = 1
        self.current_frame = 0

    def get_frame(self, idx):
        return {
            'star': {'brightness': self.brightness},
            'light1': {'brightness': self.brightness, 'direction': 'positive'},
            'light2': {'brightness': self.brightness, 'direction': 'positive'}
        }

    def __iter__(self):
        self.current_frame = 0
        return self

    def __next__(self):
        if self.current_frame >= self.frame_count:
            raise StopIteration
        frame = self.get_frame(self.current_frame)
        self.current_frame += 1
        return frame


def generate_twinkle_scene(speed, brightness, interval=20):
    return TwinkleScene(speed, brightness, interval)


def generate_pulse_scene(speed, brightness, interval=20):
    return PulseScene(speed, brightness, interval)


def generate_static_scene(brightness, interval=20):
    return StaticScene(brightness, interval)


class ScenePlayer:

    def __init__(self, hardware):
        self.hardware = hardware
        self.scene = None
        self.frame_index = 0
        self.last_frame_time = 0

    def load_scene(self, scene):
        self.scene = scene
        self.frame_index = 0
        self.last_frame_time = 0

    def update(self, current_time_ms):
        if not self.scene:
            return False

        time_diff = current_time_ms - self.last_frame_time
        if time_diff >= self.scene.interval:
            frame = self.scene.get_frame(self.frame_index)
            self.hardware.set_light_state(frame)
            self.frame_index = (self.frame_index + 1) % self.scene.frame_count
            self.last_frame_time = current_time_ms
            return True

        return False

    def stop(self):
        self.scene = None
        self.frame_index = 0
        self.hardware.turn_off()
