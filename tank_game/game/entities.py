import pygame, math, random
from .types import Position, Direction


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
        # Малюємо корпус танка
        body_rect = self.rect()
        pygame.draw.rect(surf, self.color, body_rect, border_radius=5)

        # Малюємо башту
        turret_radius = 10
        turret_center = (self.pos.x + self.w // 2, self.pos.y + self.h // 2)
        pygame.draw.circle(surf, (60, 60, 60), turret_center, turret_radius)

        # Малюємо ствол
        dx, dy = self.direction.value
        barrel_length = 20
        barrel_end = (
            turret_center[0] + dx * barrel_length,
            turret_center[1] + dy * barrel_length,
        )
        pygame.draw.line(surf, (30, 30, 30), turret_center, barrel_end, 5)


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
            self.move(dx / n, dy / n, dt, world)

        self.reload_timer = max(0, self.reload_timer - dt)
        if keys[pygame.K_SPACE] and self.reload_timer <= 0:
            self.shoot(world)
            self.reload_timer = self.reload_time

    def shoot(self, world):
        dx, dy = self.direction.value
        bx = self.pos.x + self.w // 2
        by = self.pos.y + self.h // 2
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
                        if hasattr(self.owner, "score"):
                            self.owner.score += 100
