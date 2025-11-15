import pygame

class HUD:
    def __init__(self):
        self.font = pygame.font.SysFont("Arial", 24, bold=True)

    def draw(self, screen, player):
        score_text = self.font.render(f"Очки: {player.score}", True, (255, 255, 0))
        screen.blit(score_text, (10, 10))
