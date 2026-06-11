try:
    import sys
    import random
    import math
    import threading
    import winsound
    from PyQt5 import QtWidgets, QtGui, QtCore
    from pynput import mouse, keyboard
    import loader
    import os

    CONFIG = loader.load_config()

    def play_sound(path):
        if not path:
            return

        base_dir = os.path.dirname(os.path.abspath(__file__))
        full_path = os.path.join(base_dir, path)

        if not os.path.exists(full_path):
            print("No se encontró el sonido:", full_path)
            return

        try:
            winsound.PlaySound(full_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except RuntimeError:
            pass

    class CursorFX(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowFlags(QtCore.Qt.FramelessWindowHint|QtCore.Qt.WindowStaysOnTopHint|QtCore.Qt.Tool)
            self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
            self.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents)
            self.showFullScreen()
            self.effects=[]
            self.mouse_x=0
            self.mouse_y=0
            self.mouse_down=False
            self.safe_radius=CONFIG["safe_radius"]
            self.timer=QtCore.QTimer()
            self.timer.timeout.connect(self.update_effects)
            self.timer.start(16)

        def spawn_click(self,x,y):
            if not CONFIG["enable_snake"]:return
            for _ in range(CONFIG["snake_count"]):
                self.effects.append({
                    "type":"snake",
                    "x":x,"y":y,
                    "origin":(x,y),
                    "angle":random.uniform(0,2*math.pi),
                    "speed":random.uniform(CONFIG["snake_speed_min"],CONFIG["snake_speed_max"]),
                    "life":random.randint(CONFIG["snake_life_min"],CONFIG["snake_life_max"]),
                    "max_life":CONFIG["snake_max_life"],
                    "points":[]
                })
        def spawn_hold(self,x,y):
            if not CONFIG["enable_aura"]:return
            self.effects.append({
                "type":"aura",
                "x":x,"y":y,
                "radius":random.uniform(CONFIG["aura_radius_min"],CONFIG["aura_radius_max"]),
                "life":CONFIG["aura_life"]
            })
        def spawn_drag(self,x,y):
            if not CONFIG["enable_spark"]:return
            for _ in range(CONFIG["spark_count"]):
                self.effects.append({
                    "type":"spark",
                    "x":x,"y":y,
                    "angle":random.uniform(0,2*math.pi),
                    "speed":random.uniform(CONFIG["spark_speed_min"],CONFIG["spark_speed_max"]),
                    "life":CONFIG["spark_life"]
                })
        def spawn_move(self,x,y):
            if not CONFIG["enable_trail"]:return
            self.effects.append({
                "type":"trail",
                "x":x,"y":y,
                "life":CONFIG["trail_life"]
            })
        def spawn_scroll(self,x,y):
            if not CONFIG["enable_wave"]:return
            self.effects.append({
                "type":"wave",
                "x":x,"y":y,
                "radius":0,
                "life":CONFIG["wave_life"]
            })

        def too_close(self,x,y):
            dx=x-self.mouse_x
            dy=y-self.mouse_y
            return dx*dx+dy*dy<self.safe_radius*self.safe_radius

        def push_out(self,x,y):
            dx=x-self.mouse_x
            dy=y-self.mouse_y
            dist=math.hypot(dx,dy)
            if dist<self.safe_radius and dist!=0:
                scale=self.safe_radius/dist
                x=self.mouse_x+dx*scale
                y=self.mouse_y+dy*scale
            return x,y

        def update_effects(self):
            if self.mouse_down:self.spawn_hold(self.mouse_x,self.mouse_y)
            for e in self.effects:
                if e["type"]=="snake":
                    e["angle"]+=random.uniform(-CONFIG["snake_angle_variation"],CONFIG["snake_angle_variation"])
                    e["x"]+=math.cos(e["angle"])*e["speed"]
                    e["y"]+=math.sin(e["angle"])*e["speed"]
                    e["points"].append((e["x"],e["y"]))
                    if len(e["points"])>CONFIG["snake_points_limit"]:
                        e["points"].pop(0)
                elif e["type"]=="spark":
                    e["x"]+=math.cos(e["angle"])*e["speed"]
                    e["y"]+=math.sin(e["angle"])*e["speed"]
                elif e["type"]=="wave":
                    e["radius"]+=CONFIG["wave_growth"]
                e["life"]-=1
            self.effects=[e for e in self.effects if e["life"]>0]
            self.update()

        def paintEvent(self,event):
            painter=QtGui.QPainter(self)
            painter.setRenderHint(QtGui.QPainter.Antialiasing)
            for e in self.effects:
                if e["type"]=="snake":
                    pts=e["points"]
                    if len(pts)<2:continue
                    ox,oy=e["origin"]
                    dist=math.hypot(e["x"]-ox,e["y"]-oy)
                    fade=(e["life"]/e["max_life"])*max(0,1-dist/CONFIG["fade_distance"])
                    r,g,b,a=CONFIG["color_snake"]
                    alpha=int(a*fade)
                    pen=QtGui.QPen(QtGui.QColor(r,g,b,alpha),CONFIG["snake_width"])
                    painter.setPen(pen)
                    for i in range(1,len(pts)):
                        x1,y1=pts[i-1]
                        x2,y2=pts[i]
                        x2,y2=self.push_out(x2,y2)
                        if self.too_close(x2,y2):continue
                        painter.drawLine(int(x1),int(y1),int(x2),int(y2))

                elif e["type"]=="trail":
                    if self.too_close(e["x"],e["y"]):continue
                    r,g,b,a=CONFIG["color_trail"]
                    alpha=int(a*(e["life"]/CONFIG["trail_life"]))
                    painter.setPen(QtCore.Qt.NoPen)
                    painter.setBrush(QtGui.QColor(r,g,b,alpha))
                    x,y=self.push_out(e["x"],e["y"])
                    painter.drawEllipse(int(x),int(y),CONFIG["trail_size"],CONFIG["trail_size"])

                elif e["type"]=="spark":
                    if self.too_close(e["x"],e["y"]):continue
                    r,g,b,a=CONFIG["color_spark"]
                    alpha=int(a*(e["life"]/CONFIG["spark_life"]))
                    pen=QtGui.QPen(QtGui.QColor(r,g,b,alpha),CONFIG["spark_width"])
                    painter.setPen(pen)
                    x,y=self.push_out(e["x"],e["y"])
                    painter.drawPoint(int(x),int(y))

                elif e["type"]=="aura":
                    if self.too_close(e["x"],e["y"]):continue
                    r,g,b,a=CONFIG["color_aura"]
                    alpha=int(a*(e["life"]/CONFIG["aura_life"]))
                    pen=QtGui.QPen(QtGui.QColor(r,g,b,alpha),CONFIG["aura_width"])
                    painter.setPen(pen)
                    rsize=e["radius"]+(CONFIG["aura_life"]-e["life"])
                    x,y=self.push_out(e["x"],e["y"])
                    painter.drawEllipse(int(x-rsize/2),int(y-rsize/2),int(rsize),int(rsize))

                elif e["type"]=="wave":
                    if self.too_close(e["x"],e["y"]):continue
                    r,g,b,a=CONFIG["color_wave"]
                    alpha=int(a*(e["life"]/CONFIG["wave_life"]))
                    pen=QtGui.QPen(QtGui.QColor(r,g,b,alpha),CONFIG["wave_width"])
                    painter.setPen(pen)
                    x,y=self.push_out(e["x"],e["y"])
                    rsize=e["radius"]
                    painter.drawEllipse(int(x-rsize/2),int(y-rsize/2),int(rsize),int(rsize))

    app=QtWidgets.QApplication(sys.argv)
    overlay=CursorFX()

    def on_move(x,y):
        overlay.mouse_x=x
        overlay.mouse_y=y
        if overlay.mouse_down:
            overlay.spawn_drag(x,y)
        else:
            overlay.spawn_move(x,y)

    def on_click(x,y,button,pressed):
        overlay.mouse_x=x
        overlay.mouse_y=y
        if pressed:
            overlay.mouse_down=True
            overlay.spawn_click(x,y)
            if CONFIG["enable_click_sound"]:
                play_sound(CONFIG["sound_click_file"])
        else:
            overlay.mouse_down=False

    def on_scroll(x,y,dx,dy):
        overlay.mouse_x=x
        overlay.mouse_y=y
        overlay.spawn_scroll(x,y)

    def on_key_press(key):
        if CONFIG["enable_key_sound"]:
            play_sound(CONFIG["sound_key_file"])

    listener=mouse.Listener(on_move=on_move,on_click=on_click,on_scroll=on_scroll)
    listener.start()

    key_listener=keyboard.Listener(on_press=on_key_press)
    key_listener.start()

    sys.exit(app.exec_())
except Exception as e:
    open("err.txt","w").write(str(e))