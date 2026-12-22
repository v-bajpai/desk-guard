"""Desk Guard on the Arduino UNO Q. The sketch reports events and this reacts."""

import time
from datetime import datetime
from queue import Empty, Queue

from alert import load_keys, send
from arduino.app_utils import App, Bridge
from guard import Guard

keys = load_keys()
guard = Guard()
events = Queue()
waiting = []  # messages that haven't been delivered yet
light = None
retry_at = 0


def on_event(kind: int):
    events.put(kind)


def loop():
    global light, retry_at
    now = time.monotonic()
    try:
        message = guard.handle(events.get(timeout=0.1), now)
        if message:
            waiting.append(f"{message} ({datetime.now():%I:%M %p})")
    except Empty:
        pass

    if guard.light(now) != light:
        light = guard.light(now)
        Bridge.call("set_light", light)

    if waiting and now >= retry_at:
        try:
            send(waiting[0], keys)
            print("Sent:", waiting.pop(0))
        except OSError as error:  # no Wi-Fi, or Pushover said no
            print("Couldn't send, trying again in 10 seconds:", error)
            retry_at = now + 10


Bridge.provide("on_event", on_event)
App.run(user_loop=loop)
