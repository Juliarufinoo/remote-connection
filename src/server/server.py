import socket
import struct
import threading
import mss
import cv2
import numpy as np
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from pynput.mouse import Controller as MouseController, Button
from pynput.keyboard import Controller as KeyboardController, Key

load_dotenv(Path(__file__).parent.parent / ".env")

HOST = "0.0.0.0"
PORT = int(os.getenv("PORT"))

mouse = MouseController()
keyboard = KeyboardController()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print("Waiting for connection...")
conn, addr = server.accept()
print(f"Connected from {addr}")

def send_video():
    with mss.mss() as sct:
        monitor = sct.monitors[1]

        while True:
            screenshot = sct.grab(monitor)
            frame = np.array(screenshot)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

            _, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])
            data = buffer.tobytes()

            message = b'V' + data
            packet = struct.pack(">I", len(message)) + message
            conn.sendall(packet)

def handle_input():
    while True:
        raw_length = conn.recv(4)
        if not raw_length:
            break

        msg_length = struct.unpack(">I", raw_length)[0]
        data = conn.recv(msg_length)

        channel = data[0:1]
        payload = data[1:]

        if channel == b'I':
            event = json.loads(payload.decode())

            if event["type"] == "move":
                mouse.position = (event["x"], event["y"])

            elif event["type"] == "click":
                if event["button"] == "left":
                    mouse.click(Button.left)
                elif event["button"] == "right":
                    mouse.click(Button.right)

            elif event["type"] == "key":
                keyboard.press(event["key"])
                keyboard.release(event["key"])

threading.Thread(target=send_video, daemon=True).start()
handle_input()