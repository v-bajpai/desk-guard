# Desk Guard

An Arduino UNO Q project that alerts your phone when someone bumps your laptop or opens your drawer.

![The project page, with a desk you can click and a phone showing alerts](docs/cover.jpg)

**[Try the simulation](https://v-bajpai.github.io/desk-guard/)**

> The code and wiring are ready, but it hasn't been tried on a real board yet. The tests use stand-ins for the hardware.

## How it works

The UNO Q has two parts, and this project uses both.

1. **The microcontroller** runs `sketch/sketch.ino`. It reads the sensors and ignores electrical flickers.
2. **The Linux side** runs `python/main.py`. It decides whether an event deserves an alert, then sends it through [Pushover](https://pushover.net/).

Some choices that matter for security:

- If someone cuts the drawer wire, it looks the same as the drawer opening, so you still get an alert.
- Pressing the button to turn it off also sends an alert, since anyone could press it.
- If the Wi-Fi drops, alerts wait and are sent when it's back.

## Build it

You need an Arduino UNO Q, a vibration sensor with a digital output (such as an SW-420 module), a magnetic door switch that closes near its magnet, a push button, and jumper wires.

Unplug the board before wiring.

| Part | Connect to |
| --- | --- |
| Vibration sensor VCC | 3.3V |
| Vibration sensor GND | GND |
| Vibration sensor DO | 2 |
| Drawer switch, either wire | 4 |
| Drawer switch, other wire | GND |
| Button, one leg | 7 |
| Button, other leg | GND |

Power the vibration sensor from 3.3V, not 5V, because the board's pins work at 3.3V.

1. Tape the vibration sensor to the laptop lid or stand.
2. Put the magnet on the drawer and the switch on the desk frame, so they touch when the drawer is closed.
3. In Pushover, create an application to get an app token. Your user key is on the home page.
4. Copy `python/secrets.example.json` to `python/secrets.json` and fill in both. Git ignores that file.
5. Open the project in Arduino App Lab and run it.
6. Press the button. The light blinks for 15 seconds while you walk away, then stays on.

If it's too sensitive, turn the small screw on the vibration sensor, or raise `FLICKERS` in the sketch.

## Tests

```bash
python3 -m unittest discover -s tests
```

They don't need a board.

## Limits

It can't tell who touched the desk, and unplugging the board stops it without an alert.
