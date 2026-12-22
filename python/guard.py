"""Decide when an event deserves an alert. No hardware here, so it's easy to test."""

BUMP, DRAWER, BUTTON = 1, 2, 3  # the same numbers are in sketch/sketch.ino

MESSAGES = {
    BUMP: "Something bumped your laptop.",
    DRAWER: "Your drawer was opened.",
}


class Guard:
    def __init__(self, leave_time=15, quiet_time=60):
        self.leave_time = leave_time  # seconds to walk away after turning it on
        self.quiet_time = quiet_time  # seconds before the same alert can repeat
        self.on_from = None
        self.last_sent = {}

    def state(self, now):
        if self.on_from is None:
            return "off"
        return "on" if now >= self.on_from else "leaving"

    def handle(self, event, now):
        """Return the message to send, or None."""
        state = self.state(now)
        if event == BUTTON:
            if state == "off":
                self.on_from = now + self.leave_time
                self.last_sent.clear()
                return None
            self.on_from = None
            # Anyone could press the button, so the owner hears about it.
            return "Desk Guard was turned off." if state == "on" else None
        if state != "on" or event not in MESSAGES:
            return None
        if now - self.last_sent.get(event, float("-inf")) < self.quiet_time:
            return None
        self.last_sent[event] = now
        return MESSAGES[event]

    def light(self, now):
        """Off, blinking while you leave, then steady."""
        state = self.state(now)
        return state == "on" or (state == "leaving" and int(now * 2) % 2 == 0)
