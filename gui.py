import sys
import json
from PyQt6 import QtWidgets, QtGui, QtCore

CONFIG_PATH = "config.json"

true=True
false=False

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
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except:
        return DEFAULT_CONFIG.copy()

def save_config(config):
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=4)

def reload_config():
    global CONFIG
    CONFIG = load_config()


class ConfigUI(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kyvent Menu")
        self.resize(600, 800)

        self.config = load_config()
        self.widgets = {}

        layout = QtWidgets.QVBoxLayout(self)

        scroll = QtWidgets.QScrollArea()
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)

        container = QtWidgets.QWidget()
        self.form = QtWidgets.QFormLayout(container)
        scroll.setWidget(container)

        self.build_ui()

        save_btn = QtWidgets.QPushButton("Guardar")
        save_btn.clicked.connect(self.save)
        layout.addWidget(save_btn)

        self.reload_timer = QtCore.QTimer()
        self.reload_timer.timeout.connect(self.reload_config_local)
        self.reload_timer.start(1000)  # cada 1 segundo

    def reload_config_local(self):
        global CONFIG
        CONFIG = load_config()
        self.safe_radius = CONFIG.get("safe_radius", 10)

    def build_ui(self):
        for key, value in self.config.items():

            if isinstance(value, bool):
                w = QtWidgets.QCheckBox()
                w.setChecked(value)

            elif isinstance(value, int):
                w = QtWidgets.QSpinBox()
                w.setRange(0, 9999)
                w.setValue(value)

            elif isinstance(value, float):
                w = QtWidgets.QDoubleSpinBox()
                w.setRange(0, 9999)
                w.setSingleStep(0.1)
                w.setValue(value)

            elif isinstance(value, list) and len(value) in (3,4):
                w = QtWidgets.QPushButton()
                self.update_color_btn(w, value)
                w.clicked.connect(lambda _, b=w, k=key: self.pick_color(b, k))

            elif isinstance(value, str):
                w = QtWidgets.QLineEdit(value)

            else:
                continue

            self.widgets[key] = w
            self.form.addRow(key, w)

    def update_color_btn(self, btn, rgba):
        color = QtGui.QColor(*rgba)
        btn.setStyleSheet(f"background-color: {color.name()};")
        btn.setText(str(rgba))

    def pick_color(self, btn, key):
        old = self.config[key]
        color = QtWidgets.QColorDialog.getColor(QtGui.QColor(*old), self)
        if color.isValid():
            rgba = [color.red(), color.green(), color.blue(), color.alpha()]
            self.config[key] = rgba
            self.update_color_btn(btn, rgba)

    def save(self):
        for key, widget in self.widgets.items():

            if isinstance(widget, QtWidgets.QCheckBox):
                self.config[key] = widget.isChecked()

            elif isinstance(widget, QtWidgets.QSpinBox):
                self.config[key] = widget.value()

            elif isinstance(widget, QtWidgets.QDoubleSpinBox):
                self.config[key] = widget.value()

            elif isinstance(widget, QtWidgets.QLineEdit):
                self.config[key] = widget.text()

        save_config(self.config)


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    win = ConfigUI()
    win.show()
    sys.exit(app.exec())