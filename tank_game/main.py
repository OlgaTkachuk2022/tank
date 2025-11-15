
import pygame
import json
import os
from dataclasses import dataclass
from enum import Enum
import math
import random


@dataclass
class Position:
    x: float
    y: float

@dataclass
class Stats:
    games_played: int = 0
    best_score: int = 0
    total_kills: int = 0

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)


STATS_FILE = "stats.json"

def load_stats():
    if not os.path.exists(STATS_FILE):
        return Stats()
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return Stats(**data)

def save_stats(stats: Stats):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats.__dict__, f, indent=2, ensure_ascii=False)



class Entity:
    def __init__(self, pos, w, h):
        self.pos = pos
        self.w = w
        self.h = h
        self.alive = True

    def rect(self):
        return pygame.Rect(int(self.pos.x), int(self.pos.y), self.w, self.h)

    def update(self, dt, world):
        pass

    def draw(self, surf):
        pass


class Tank(Entity):
    def __init__(self, pos, color, speed=100):
        super().__init__(pos, 40, 40)
        self.color = color
        self.speed = speed
        self.direction = Direction.UP
        self.hp = 3

    def move(self, dx, dy, dt, world):
        new_x = self.pos.x + dx * self.speed * dt
        new_y = self.pos.y + dy * self.speed * dt
        rect = pygame.Rect(new_x, new_y, self.w, self.h)
        if not any(rect.colliderect(w) for w in world.walls):
            self.pos.x, self.pos.y = new_x, new_y

    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect())


class PlayerTank(Tank):
    def __init__(self, pos):
        super().__init__(pos, (0, 200, 0), 150)
        self.score = 0
        self.reload_time = 0.4
        self.reload_timer = 0

    def update(self, dt, world, keys):
        dx = dy = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1
            self.direction = Direction.LEFT
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1
            self.direction = Direction.RIGHT
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1
            self.direction = Direction.UP
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1
            self.direction = Direction.DOWN
        if dx or dy:
            n = math.hypot(dx, dy)
            self.move(dx/n, dy/n, dt, world)

        self.reload_timer = max(0, self.reload_timer - dt)
        if keys[pygame.K_SPACE] and self.reload_timer <= 0:
            self.shoot(world)
            self.reload_timer = self.reload_time

    def shoot(self, world):
        dx, dy = self.direction.value
        bx = self.pos.x + self.w//2
        by = self.pos.y + self.h//2
        bullet = Bullet(Position(bx, by), (dx, dy), self)
        world.entities.append(bullet)


class EnemyTank(Tank):
    def __init__(self, pos):
        super().__init__(pos, (200, 0, 0), 80)
        self.timer = random.uniform(1, 3)
        self.direction = random.choice(list(Direction))

    def update(self, dt, world):
        self.timer -= dt
        if self.timer <= 0:
            self.direction = random.choice(list(Direction))
            self.timer = random.uniform(1, 3)
        dx, dy = self.direction.value
        self.move(dx, dy, dt, world)


class Bullet(Entity):
    def __init__(self, pos, dir_vec, owner):
        super().__init__(pos, 6, 6)
        self.dir_vec = dir_vec
        self.speed = 300
        self.owner = owner

    def update(self, dt, world):
        self.pos.x += self.dir_vec[0] * self.speed * dt
        self.pos.y += self.dir_vec[1] * self.speed * dt
        if (self.pos.x < 0 or self.pos.x > world.width or
            self.pos.y < 0 or self.pos.y > world.height):
            self.alive = False
            return
        rect = self.rect()
        if any(rect.colliderect(w) for w in world.walls):
            self.alive = False
            return
        for e in list(world.entities):
            if isinstance(e, Tank) and e is not self.owner and e.alive:
                if rect.colliderect(e.rect()):
                    e.hp -= 1
                    self.alive = False
                    if e.hp <= 0:
                        e.alive = False
                        if isinstance(self.owner, PlayerTank):
                            self.owner.score += 100



class World:
    def __init__(self, w, h):
        self.width = w
        self.height = h
        self.entities = []
        self.walls = []
        self.make_walls()

    def make_walls(self):
        for i in range(5):
            x = random.randint(100, self.width-120)
            y = random.randint(100, self.height-120)
            self.walls.append(pygame.Rect(x, y, 60, 20))

    def update(self, dt):
        for e in list(self.entities):
            e.update(dt, self)
        self.entities = [e for e in self.entities if e.alive]

    def draw(self, surf):
        for w in self.walls:
            pygame.draw.rect(surf, (100, 100, 100), w)
        for e in self.entities:
            e.draw(surf)



class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Танчики")
        self.clock = pygame.time.Clock()
        self.running = True
        self.stats = load_stats()
        self.world = World(800, 600)
        self.player = PlayerTank(Position(100, 100))
        self.world.entities.append(self.player)
        # вороги
        for _ in range(3):
            e = EnemyTank(Position(random.randint(200, 700), random.randint(200, 500)))
            self.world.entities.append(e)

    def run(self):
        while self.running:
            dt = self.clock.tick(60) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

    def update(self, dt):
        keys = pygame.key.get_pressed()
        self.player.update(dt, self.world, keys)
        self.world.update(dt)
        # перевірка завершення
        if all(not isinstance(e, EnemyTank) or not e.alive for e in self.world.entities):
            self.end_game()

    def draw(self):
        self.screen.fill((30, 30, 30))
        self.world.draw(self.screen)
        self.draw_hud()
        pygame.display.flip()

    def draw_hud(self):
        font = pygame.font.SysFont(None, 24)
        text = font.render(f"Очки: {self.player.score}", True, (255, 255, 255))
        self.screen.blit(text, (10, 10))

    def end_game(self):
        self.stats.games_played += 1
        self.stats.total_kills += self.player.score // 100
        if self.player.score > self.stats.best_score:
            self.stats.best_score = self.player.score
        save_stats(self.stats)
        self.quit()

    def quit(self):
        self.running = False


if __name__ == "__main__":
    Game().run()
