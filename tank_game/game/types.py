from enum import Enum
from dataclasses import dataclass

class GameState(Enum):
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

@dataclass
class Position:
    x: float
    y: float

@dataclass
class Stats:
    games_played: int = 0
    best_score: int = 0
    total_kills: int = 0
