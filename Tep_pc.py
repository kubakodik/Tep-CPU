#!/usr/bin/env python3
import ctypes
import json
import os
import socket
import tkinter as tk
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

CONFIG_DIR = Path.home() / ".config" / "tep_cpu"
CONFIG_FILE = CONFIG_DIR / "config.json"
SOCKET_FILE = f"/tmp/tep_cpu_{os.getuid()}.sock"
DEFAULT_POSITION = (100, 100)
CONTROL_TIMEOUT_MS = 8000
SHAPE_INPUT = 2


def load_x11():
    try:
        x11 = ctypes.CDLL("libX11.so.6")
        xfixes = ctypes.CDLL("libXfixes.so.3")
    except OSError:
        return None, None, None

    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XOpenDisplay.restype = ctypes.c_void_p
    x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
    xfixes.XFixesCreateRegion.argtypes = [
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_int,
    ]
    xfixes.XFixesCreateRegion.restype = ctypes.c_ulong
    xfixes.XFixesDestroyRegion.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    xfixes.XFixesSetWindowShapeRegion.argtypes = [
        ctypes.c_void_p,
        ctypes.c_ulong,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_ulong,
    ]
    x11.XFlush.argtypes = [ctypes.c_void_p]

    display = x11.XOpenDisplay(None)
    if not display:
        return None, None, None
    return x11, xfixes, display


X11, XFIXES, DISPLAY = load_x11()


def notify_running_instance():
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(0.2)
        client.connect(SOCKET_FILE)
        client.sendall(b"reset_position")
        client.close()
        return True
    except OSError:
        try:
            Path(SOCKET_FILE).unlink()
        except OSError:
            pass
        return False


if notify_running_instance():
    raise SystemExit(0)


server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
server.bind(SOCKET_FILE)
server.listen(1)
server.setblocking(False)


class CpuMeter:
    def __init__(self):
        self.previous_total = None
        self.previous_idle = None

    def percent(self):
        if psutil is not None:
            return psutil.cpu_percent(interval=None)

        try:
            fields = Path("/proc/stat").read_text(encoding="utf-8").splitlines()[0].split()
            values = [int(value) for value in fields[1:]]
        except (OSError, IndexError, ValueError):
            return 0

        idle = values[3] + (values[4] if len(values) > 4 else 0)
        total = sum(values)

        if self.previous_total is None or self.previous_idle is None:
            self.previous_total = total
            self.previous_idle = idle
            return 0

        total_delta = total - self.previous_total
        idle_delta = idle - self.previous_idle
        self.previous_total = total
        self.previous_idle = idle

        if total_delta <= 0:
            return 0
        return max(0, min(100, 100 * (total_delta - idle_delta) / total_delta))


def load_position():
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return DEFAULT_POSITION

    x = data.get("x")
    y = data.get("y")
    if isinstance(x, int) and isinstance(y, int):
        return x, y
    return DEFAULT_POSITION


def save_position():
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text(
            json.dumps({"x": root.winfo_x(), "y": root.winfo_y()}),
            encoding="utf-8",
        )
    except OSError:
        pass

root = tk.Tk()

root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-alpha", 0.9)  # průhlednost místo transparentcolor

label = tk.Label(root, text="❤️", font=("Arial", 18), bg="black")
label.pack()

control_mode = False
control_timeout = None
closed = False


def set_interactive_layer(enabled):
    if X11 is None or XFIXES is None or DISPLAY is None:
        return

    root.update_idletasks()
    window_id = root.winfo_id()
    if enabled:
        XFIXES.XFixesSetWindowShapeRegion(
            DISPLAY,
            window_id,
            SHAPE_INPUT,
            0,
            0,
            0,
        )
    else:
        empty_region = XFIXES.XFixesCreateRegion(DISPLAY, None, 0)
        XFIXES.XFixesSetWindowShapeRegion(
            DISPLAY,
            window_id,
            SHAPE_INPUT,
            0,
            0,
            empty_region,
        )
        XFIXES.XFixesDestroyRegion(DISPLAY, empty_region)
    X11.XFlush(DISPLAY)


def enable_controls():
    global control_mode, control_timeout, hover
    control_mode = True
    hover = True
    set_interactive_layer(True)
    label.config(text="❌")
    root.lift()
    root.attributes("-topmost", True)

    if control_timeout is not None:
        root.after_cancel(control_timeout)
    control_timeout = root.after(CONTROL_TIMEOUT_MS, disable_controls)


def disable_controls():
    global control_mode, control_timeout, hover
    control_mode = False
    control_timeout = None
    hover = False


def reset_position():
    if control_timeout is not None:
        root.after_cancel(control_timeout)
    root.geometry(f"+{DEFAULT_POSITION[0]}+{DEFAULT_POSITION[1]}")
    root.update_idletasks()
    save_position()
    disable_controls()
    root.lift()
    root.attributes("-topmost", True)


def check_single_instance_message():
    try:
        conn, _addr = server.accept()
    except BlockingIOError:
        root.after(250, check_single_instance_message)
        return

    try:
        message = conn.recv(64)
    finally:
        conn.close()

    if message == b"reset_position":
        reset_position()
    else:
        enable_controls()
    root.after(250, check_single_instance_message)


def start_move(event):
    root._x = event.x
    root._y = event.y

def do_move(event):
    x = event.x_root - root._x
    y = event.y_root - root._y
    root.geometry(f"+{x}+{y}")

def end_move(event):
    save_position()

def show_close(event):
    global hover
    hover = True
    label.config(text="❌")

def hide_close(event):
    global hover
    if control_mode:
        return
    hover = False

def cleanup_socket():
    try:
        server.close()
    except OSError:
        pass
    try:
        Path(SOCKET_FILE).unlink()
    except OSError:
        pass


def on_close(event=None):
    global closed
    if closed:
        return
    closed = True
    save_position()
    cleanup_socket()
    root.destroy()


def close_app(event):
    on_close()

label.bind("<Button-1>", start_move)
label.bind("<B1-Motion>", do_move)
label.bind("<ButtonRelease-1>", end_move)

label.bind("<Enter>", show_close)
label.bind("<Leave>", hide_close)
label.bind("<Button-3>", close_app)

x, y = load_position()
root.geometry(f"+{x}+{y}")
save_position()
hover = False
set_interactive_layer(True)

cpu_history = []
cpu_meter = CpuMeter()

def update():
    cpu = cpu_meter.percent()

    cpu_history.append(cpu)
    if len(cpu_history) > 5:
        cpu_history.pop(0)

    avg = sum(cpu_history) / len(cpu_history)

    if avg < 10:
        speed = 1000
        color = "white"
    elif avg < 40:
        speed = 500
        color = "green"
    else:
        speed = 200
        color = "red"

    label.config(fg=color)

    if not hover:
        current = label.cget("text")
        label.config(text="💓" if current == "❤️" else "❤️")

    root.after(speed, update)

root.protocol("WM_DELETE_WINDOW", on_close)
check_single_instance_message()
update()
root.mainloop()
cleanup_socket()
