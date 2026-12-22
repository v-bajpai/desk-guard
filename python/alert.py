"""Send a phone notification with Pushover."""

import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

SECRETS = Path(__file__).parent / "secrets.json"
URL = "https://api.pushover.net/1/messages.json"


def load_keys(path=SECRETS):
    if not path.exists():
        raise SystemExit("Copy python/secrets.example.json to python/secrets.json and add your keys.")
    keys = json.loads(path.read_text())
    if not keys.get("user_key") or not keys.get("app_token"):
        raise SystemExit("python/secrets.json needs a user_key and an app_token.")
    return keys


def send(message, keys, opener=urlopen):
    body = urlencode({"token": keys["app_token"], "user": keys["user_key"],
                      "title": "Desk Guard", "message": message, "priority": 1}).encode()
    with opener(URL, data=body, timeout=10) as response:
        return response.status == 200
