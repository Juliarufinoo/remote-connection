import socket
import struct
import cv2
import numpy as np
import json
import threading
import os
from pathlib import Path
from dotenv import load_dotenv
from pynput import mouse, keyboard

load_dotenv(Path(__file__).parent.parent / ".env")

HOST = os.getenv("HOST")
PORT = int(os.getenv("PORT"))

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))

data = b""

def receive_video():
    global data
    while True:
        while len(data) < 4:
            data += client.recv(4096)

        packed_size = data[:4]
        data = data[4:]
        frame_size = struct.unpack(">I", packed_size)[0]

        while len(data) < frame_size:
            data += client.recv(4096)

        message = data[:frame_size]
        data = data[frame_size:]

        channel = message[0:1]
        payload = message[1:]

        if channel == b'V':
            frame = np.frombuffer(payload, dtype=np.uint8)
            frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)
            cv2.imshow("Remote Screen", frame)

            if cv2.waitKey(1) == ord('q'):
                break

def send_event(event_dict):
    payload = json.dumps(event_dict).encode()
    message = b'I' + payload
    packet = struct.pack(">I", len(message)) + message
    client.sendall(packet)

def on_move(x, y):
    send_event({"type": "move", "x": x, "y": y})

def on_click(x, y, button, pressed):
    if pressed:
        send_event({"type": "click", "button": button.name})

def on_press(key):
    try:
        send_event({"type": "key", "key": key.char})
    except:
        pass

threading.Thread(target=receive_video, daemon=True).start()

with mouse.Listener(on_move=on_move, on_click=on_click) as mouse_listener, \
     keyboard.Listener(on_press=on_press) as keyboard_listener:
    mouse_listener.join()
    keyboard_listener.join()