import pygame, random
from .types import Position
from .world import World
from .entities import PlayerTank, EnemyTank
from .ui import HUD
from .persistence import load_stats, save_stats


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        pygame.display.set_caption("Танчики")
        self.clock = pygame.time.Clock()
        self.running = True

        # Фон
        self.background = pygame.image.load("game/background.jpg").convert()
        self.background = pygame.transform.scale(self.background, (800, 600))

        # Статистика
        self.stats = load_stats()

        # Світ
        self.world = World(800, 600)
        self.player = PlayerTank(Position(100, 100))
        self.world.entities.append(self.player)

        # Вороги
        for _ in range(3):
            e = EnemyTank(Position(random.randint(200, 700), random.randint(200, 500)))
            self.world.entities.append(e)

        self.hud = HUD()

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
        self.world.update(dt, keys)

        if all(not isinstance(e, EnemyTank) or not e.alive for e in self.world.entities):
            self.end_game()

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        self.world.draw(self.screen)
        self.hud.draw(self.screen, self.player)
        pygame.display.flip()

    def end_game(self):
        self.stats.games_played += 1
        self.stats.total_kills += self.player.score // 100
        if self.player.score > self.stats.best_score:
            self.stats.best_score = self.player.score
        save_stats(self.stats)
        self.quit()

    def quit(self):
        self.running = False
