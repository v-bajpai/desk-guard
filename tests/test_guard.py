import re
import sys
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))

import alert
import guard as rules
from guard import BUMP, BUTTON, DRAWER, Guard


class GuardTest(unittest.TestCase):
    def armed(self):
        g = Guard(leave_time=15, quiet_time=60)
        g.handle(BUTTON, 0)
        return g

    def test_quiet_when_off(self):
        self.assertIsNone(Guard().handle(BUMP, 0))

    def test_time_to_leave(self):
        g = self.armed()
        self.assertEqual(g.state(14), "leaving")
        self.assertIsNone(g.handle(DRAWER, 14))
        self.assertEqual(g.handle(DRAWER, 15), "Your drawer was opened.")

    def test_repeats_are_held_back_for_each_sensor(self):
        g = self.armed()
        self.assertIsNotNone(g.handle(BUMP, 20))
        self.assertIsNone(g.handle(BUMP, 79))
        self.assertIsNotNone(g.handle(DRAWER, 30))
        self.assertIsNotNone(g.handle(BUMP, 80))

    def test_turning_it_off_tells_the_owner(self):
        g = self.armed()
        self.assertEqual(g.handle(BUTTON, 20), "Desk Guard was turned off.")
        self.assertIsNone(g.handle(BUMP, 21))

    def test_changing_your_mind_while_leaving_is_quiet(self):
        g = self.armed()
        self.assertIsNone(g.handle(BUTTON, 5))
        self.assertEqual(g.state(30), "off")

    def test_light(self):
        g = Guard()
        self.assertFalse(g.light(0))
        g.handle(BUTTON, 0)
        self.assertEqual([g.light(t) for t in (1, 1.5, 2, 15, 15.5)], [True, False, True, True, True])

    def test_sketch_uses_the_same_numbers(self):
        sketch = (ROOT / "sketch/sketch.ino").read_text()
        for name in ("BUMP", "DRAWER", "BUTTON"):
            number = re.search(rf"const int {name} = (\d+);", sketch)[1]
            self.assertEqual(int(number), getattr(rules, name))


class MainTest(unittest.TestCase):
    """Run main.py with a stand-in for the board."""

    def test_an_event_reaches_the_phone_even_after_a_failed_try(self):
        provided, sent, clock = {}, [], [0.0]
        bridge = mock.Mock(provide=lambda name, f: provided.update({name: f}))
        app = mock.Mock()
        utils = types.SimpleNamespace(App=app, Bridge=bridge)
        fails = iter([True, False])

        def send(message, keys):
            if next(fails):
                raise OSError("no Wi-Fi")
            sent.append(message)

        with mock.patch.dict(sys.modules, {"arduino": types.ModuleType("arduino"), "arduino.app_utils": utils}), \
                mock.patch.object(alert, "load_keys", return_value={}), mock.patch.object(alert, "send", send), \
                mock.patch("time.monotonic", lambda: clock[0]), mock.patch("builtins.print"):
            import main  # noqa: F401
            loop = app.run.call_args.kwargs["user_loop"]
            provided["on_event"](BUTTON)
            loop()
            clock[0] = 20.0
            provided["on_event"](DRAWER)
            loop()
            self.assertEqual(sent, [])
            main.events.put(99)
            loop()
            self.assertEqual(sent, [])
            clock[0] = 31.0
            main.events.put(99)
            loop()
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0].startswith("Your drawer was opened."))
        bridge.call.assert_called_with("set_light", True)


class AlertTest(unittest.TestCase):
    def test_request(self):
        opener = mock.MagicMock()
        opener.return_value.__enter__.return_value.status = 200
        self.assertTrue(alert.send("Hi", {"user_key": "u", "app_token": "t"}, opener))
        self.assertIn(b"message=Hi", opener.call_args.kwargs["data"])

    def test_missing_keys_explain_themselves(self):
        with self.assertRaisesRegex(SystemExit, "secrets.example.json"):
            alert.load_keys(ROOT / "nothing.json")


if __name__ == "__main__":
    unittest.main()
