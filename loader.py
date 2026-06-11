import json
import os

CONFIG_PATH = "config.json"

DEFAULT_CONFIG = {
    "enable_snake": True,
    "enable_aura": True,
    "enable_spark": True,
    "enable_trail": True,
    "enable_wave": True,
    "enable_click_sound": True,
    "enable_key_sound": True,

    "color_snake": [255, 255, 255, 255],
    "color_trail": [255, 255, 255, 120],
    "color_spark": [255, 255, 255, 200],
    "color_aura": [255, 255, 255, 80],
    "color_wave": [255, 255, 255, 150],

    "sound_click_file": "clicksound2.wav",
    "sound_key_file": "keysound2.wav",
    "sound_volume": 2,

    "snake_count": 12,
    "spark_count": 3,

    "snake_speed_min": 3,
    "snake_speed_max": 6,
    "spark_speed_min": 1,
    "spark_speed_max": 1,

    "snake_life_min": 4,
    "snake_life_max": 10,
    "snake_max_life": 17,
    "spark_life": 10,
    "trail_life": 8,
    "aura_life": 20,
    "wave_life": 20,

    "aura_radius_min": 5,
    "aura_radius_max": 10,
    "wave_growth": 5,

    "snake_width": 2,
    "spark_width": 1,
    "wave_width": 2,
    "trail_size": 3,
    "aura_width": 1,

    "snake_points_limit": 6,
    "snake_angle_variation": 0.25,
    "fade_distance": 120,

    "safe_radius": 10
}

def load_config():
    if not os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        return DEFAULT_CONFIG.copy()

    try:
        with open(CONFIG_PATH, "r") as f:
            data = json.load(f)
    except:
        return DEFAULT_CONFIG.copy()

    # merge por si faltan keys nuevas
    for k, v in DEFAULT_CONFIG.items():
        if k not in data:
            data[k] = v

    return data