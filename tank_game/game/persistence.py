import json
from .types import Stats
from dataclasses import asdict
import os

STATS_FILE = "stats/stats.json"

def load_stats():
    if not os.path.exists(STATS_FILE):
        return Stats()
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Stats(**data)

def save_stats(stats: Stats):
    os.makedirs(os.path.dirname(STATS_FILE), exist_ok=True)
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(asdict(stats), f, ensure_ascii=False, indent=2)

