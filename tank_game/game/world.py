import pygame, random
from .entities import EnemyTank


class World:
    def __init__(self, w, h):
        self.width = w
        self.height = h
        self.entities = []
        self.walls = []
        self.make_walls()

    def make_walls(self):
        """Створює випадкові стіни"""
        for i in range(6):
            x = random.randint(100, self.width - 150)
            y = random.randint(100, self.height - 150)
            self.walls.append(pygame.Rect(x, y, 60, 20))

    def update(self, dt, keys=None):
        """Оновлює всі об’єкти світу"""
        for e in list(self.entities):
            # Гравець отримує keys
            if e.__class__.__name__ == "PlayerTank":
                e.update(dt, self, keys)
            else:
                e.update(dt, self)
        # залишаємо тільки живих
        self.entities = [e for e in self.entities if e.alive]

    def draw(self, surf):
        """Малює стіни та об’єкти"""
        for w in self.walls:
            pygame.draw.rect(surf, (120, 120, 120), w)
        for e in self.entities:
            e.draw(surf)
