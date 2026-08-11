import json
import os
from pathlib import Path

CONFIG_DIR = Path(__file__).parent / "config"


class BotConfig:
    def __init__(self, data: dict, filename: str):
        self._data = data
        self.filename = filename

    def as_dict(self):
        return self._data

    def public_dict(self):
        bot = self._data.get("bot", {})
        branding = self._data.get("branding", {})
        interface = self._data.get("interface", {})
        features = self._data.get("features", {})
        firebase = self._data.get("firebase", {})

        return {
            "bot": bot,
            "branding": branding,
            "interface": interface,
            "features": features,
            "firebase": firebase,
        }

    def build_system_prompt(self):
        ai = self._data.get("ai", {})
        behavior = self._data.get("behavior", {})
        parts = [ai.get("system_prompt", "")]

        for key, label in [
            ("rules", "Rules you MUST follow"),
            ("restricted_topics", "Topics you must NOT engage with"),
            ("limitations", "Limitations to be transparent about"),
        ]:
            values = behavior.get(key) or []
            if values:
                parts.append(label + ":\n" + "\n".join(f"- {x}" for x in values))

        fallback = behavior.get("fallback_message")
        if fallback:
            parts.append(f'If a question is off-topic, respond similarly to: "{fallback}"')

        return "\n\n".join(x for x in parts if x)


def load_active_config():
    filename = os.environ.get("ACTIVE_CONFIG", "universal_config.json")
    path = CONFIG_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return BotConfig(json.load(fh), filename)
