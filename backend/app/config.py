import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"

DATA_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

DEFAULT_CONFIG = {
    "max_questions_per_level": 5,
    "levels": [
        {"id": 1, "name": "入门", "time_limit": 60, "min_accuracy": 0.6, "min_speed": 10},
        {"id": 2, "name": "初级", "time_limit": 50, "min_accuracy": 0.7, "min_speed": 20},
        {"id": 3, "name": "中级", "time_limit": 45, "min_accuracy": 0.8, "min_speed": 30},
        {"id": 4, "name": "高级", "time_limit": 40, "min_accuracy": 0.85, "min_speed": 40},
        {"id": 5, "name": "大师", "time_limit": 30, "min_accuracy": 0.9, "min_speed": 50},
    ],
    "scoring": {
        "base_score_per_char": 10,
        "speed_bonus_multiplier": 1.5,
        "accuracy_bonus_multiplier": 2.0,
        "combo_bonus": 50,
    },
}


def load_config() -> dict:
    config_path = DATA_DIR / "config.json"
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    save_config(DEFAULT_CONFIG)
    return DEFAULT_CONFIG.copy()


def save_config(config: dict) -> None:
    config_path = DATA_DIR / "config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
