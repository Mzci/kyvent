import sys
import os
import subprocess
from PyQt5 import QtWidgets, QtCore

APP_NAME = "KyventFX_autostart"
BAT_NAME = "run_cursorfx.bat"

def get_base_dir():
    return os.path.dirname(os.path.abspath(__file__))

def get_startup_dir():
    return os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup")

def get_bat_path():
    return os.path.join(get_base_dir(), BAT_NAME)

def get_shortcut_path():
    return os.path.join(get_startup_dir(), APP_NAME + ".lnk")

def create_bat():
    py_path = sys.executable
    base_dir = get_base_dir()

    msr_path = os.path.join(base_dir, "msr.py")

    if not os.path.exists(msr_path):
        print("No se encontró msr.py en:", msr_path)
        return

    content = f'''@echo off
cd /d "{base_dir}"
"{py_path}" "{msr_path}"
'''

    with open(get_bat_path(), "w") as f:
        f.write(content)

def create_shortcut():
    import win32com.client

    shell = win32com.client.Dispatch("WScript.Shell")
    shortcut = shell.CreateShortCut(get_shortcut_path())
    shortcut.Targetpath = get_bat_path()
    shortcut.WorkingDirectory = get_base_dir()
    shortcut.save()

def remove_startup():
    try:
        os.remove(get_shortcut_path())
    except FileNotFoundError:
        pass

def is_enabled():
    return os.path.exists(get_shortcut_path())

def run_now_and_exit(qt_app=None):
    base_dir = get_base_dir()
    msr_path = os.path.join(base_dir, "msr.py")

    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")

    # fallback por si no existe pythonw (raro, pero puede pasar)
    exe = pythonw if os.path.exists(pythonw) else sys.executable

    subprocess.Popen(
        [exe, msr_path],
        cwd=base_dir,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    # cerrar la UI inmediatamente
    if qt_app:
        qt_app.quit()

class UI(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KyventFX Startup")
        self.setFixedSize(300, 120)

        layout = QtWidgets.QVBoxLayout()

        self.label = QtWidgets.QLabel("Auto inicio:")
        self.toggle = QtWidgets.QPushButton()
        self.toggle.clicked.connect(self.toggle_startup)

        layout.addWidget(self.label)
        layout.addWidget(self.toggle)

        self.setLayout(layout)
        self.refresh()

    def refresh(self):
        if is_enabled():
            self.toggle.setText("Desactivar")
        else:
            self.toggle.setText("Activar")

    def toggle_startup(self):
        if is_enabled():
            remove_startup()
        else:
            create_bat()
            create_shortcut()
            run_now_and_exit()  # se ejecuta inmediatamente

        self.refresh()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    w = UI()
    w.show()
    sys.exit(app.exec_())