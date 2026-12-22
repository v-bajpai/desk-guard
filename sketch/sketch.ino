// Desk Guard: watches the sensors and tells Python what happened.
// Python decides whether to send an alert.

#include "Arduino_RouterBridge.h"

const int BUMP_PIN = 2;    // vibration sensor, digital output
const int DRAWER_PIN = 4;  // magnetic switch, other wire to GND
const int BUTTON_PIN = 7;  // push button, other leg to GND

// The same numbers are in python/guard.py.
const int BUMP = 1;
const int DRAWER = 2;
const int BUTTON = 3;

// One flicker can be noise, so a bump needs several within a short time.
const int FLICKERS = 4;
const unsigned long FLICKER_MS = 400;
const unsigned long BUMP_REST_MS = 1000;
const unsigned long DEBOUNCE_MS = 40;

int lastBump;
int flickers = 0;
unsigned long firstFlicker = 0;
unsigned long lastBumpSent = 0;

// A switch counts as changed only after it has been steady for a moment.
struct Switch {
  int pin;
  int state;
  int reading;
  unsigned long since;

  void begin(int p) {
    pin = p;
    pinMode(pin, INPUT_PULLUP);
    state = reading = digitalRead(pin);
    since = millis();
  }

  bool changedTo(int wanted) {
    int now = digitalRead(pin);
    if (now != reading) {
      reading = now;
      since = millis();
    }
    if (reading == state || millis() - since < DEBOUNCE_MS) return false;
    state = reading;
    return state == wanted;
  }
};

Switch drawer;
Switch button;

void set_light(bool on) {
  digitalWrite(LED_BUILTIN, on ? LOW : HIGH);  // this LED turns on with LOW
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  set_light(false);
  pinMode(BUMP_PIN, INPUT);
  lastBump = digitalRead(BUMP_PIN);
  drawer.begin(DRAWER_PIN);
  button.begin(BUTTON_PIN);

  Bridge.begin();
  Bridge.provide("set_light", set_light);
}

void loop() {
  int bump = digitalRead(BUMP_PIN);
  if (bump != lastBump) {
    lastBump = bump;
    if (flickers == 0 || millis() - firstFlicker > FLICKER_MS) {
      firstFlicker = millis();
      flickers = 0;
    }
    flickers++;
    if (flickers >= FLICKERS && millis() - lastBumpSent > BUMP_REST_MS) {
      lastBumpSent = millis();
      flickers = 0;
      Bridge.notify("on_event", BUMP);
    }
  }

  // Closed, the magnet connects the pin to GND. Opening it, or cutting the
  // wire, lets the pin go HIGH.
  if (drawer.changedTo(HIGH)) Bridge.notify("on_event", DRAWER);
  if (button.changedTo(LOW)) Bridge.notify("on_event", BUTTON);
}
