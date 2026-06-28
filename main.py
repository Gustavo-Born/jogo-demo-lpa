import os
import sys
import random
import pygame

WIDTH, HEIGHT = 960, 540
FPS = 60
WHITE = (245, 245, 245)
BLACK = (18, 18, 18)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
YELLOW = (241, 196, 15)
GRAY = (60, 60, 60)

pygame.init()
pygame.display.set_caption('Sky Rescue Demo')
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font_big = pygame.font.SysFont('arial', 48, bold=True)
font_med = pygame.font.SysFont('arial', 30, bold=True)
font_small = pygame.font.SysFont('arial', 22)

STATE_MENU = 'menu'
STATE_PLAY = 'play'
STATE_WIN = 'win'
STATE_LOSE = 'lose'

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath('.')
    return os.path.join(base_path, relative_path)

class Player:
    def __init__(self):
        self.rect = pygame.Rect(80, HEIGHT // 2, 42, 42)
        self.speed = 5
        self.lives = 3

    def move(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += self.speed
        self.rect.x = max(0, min(WIDTH - self.rect.width, self.rect.x))
        self.rect.y = max(0, min(HEIGHT - self.rect.height, self.rect.y))

class Enemy:
    def __init__(self):
        self.rect = pygame.Rect(WIDTH + random.randint(0, 300), random.randint(40, HEIGHT - 40), 34, 34)
        self.speed = random.randint(4, 7)

    def update(self):
        self.rect.x -= self.speed
        if self.rect.right < 0:
            self.rect.x = WIDTH + random.randint(80, 320)
            self.rect.y = random.randint(40, HEIGHT - 40)
            self.speed = random.randint(4, 7)

class Coin:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(140, WIDTH - 60), random.randint(50, HEIGHT - 50), 24, 24)

    def relocate(self):
        self.rect.x = random.randint(140, WIDTH - 60)
        self.rect.y = random.randint(50, HEIGHT - 50)


def draw_text(text, font, color, x, y, center=True):
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)


def draw_star_bg():
    screen.fill((10, 14, 26))
    for i in range(60):
        x = (i * 157) % WIDTH
        y = (i * 89) % HEIGHT
        r = 1 + (i % 2)
        pygame.draw.circle(screen, (170, 180, 255), (x, y), r)


def draw_menu():
    draw_star_bg()
    draw_text('SKY RESCUE', font_big, WHITE, WIDTH // 2, 120)
    draw_text('Demo 2D em Python / Pygame', font_small, (210, 220, 255), WIDTH // 2, 170)
    draw_text('CONTROLES', font_med, YELLOW, WIDTH // 2, 245)
    draw_text('WASD ou setas = mover', font_small, WHITE, WIDTH // 2, 285)
    draw_text('R = reiniciar', font_small, WHITE, WIDTH // 2, 320)
    draw_text('ENTER = iniciar', font_small, WHITE, WIDTH // 2, 355)
    draw_text('Objetivo: coletar 10 orbes e evitar drones inimigos.', font_small, WHITE, WIDTH // 2, 415)
    draw_text('Pressione ENTER para jogar', font_med, GREEN, WIDTH // 2, 470)


def draw_hud(player, score):
    draw_text(f'Vida: {player.lives}', font_small, WHITE, 16, 14, center=False)
    draw_text(f'Orbes: {score}/10', font_small, WHITE, 16, 42, center=False)


def reset_game():
    return Player(), [Enemy() for _ in range(4)], [Coin() for _ in range(10)], 0

player, enemies, coins, score = reset_game()
state = STATE_MENU
running = True

while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if state == STATE_MENU and event.key == pygame.K_RETURN:
                player, enemies, coins, score = reset_game()
                state = STATE_PLAY
            elif event.key == pygame.K_r:
                player, enemies, coins, score = reset_game()
                state = STATE_PLAY
            elif state in (STATE_WIN, STATE_LOSE) and event.key == pygame.K_RETURN:
                state = STATE_MENU

    if state == STATE_MENU:
        draw_menu()

    elif state == STATE_PLAY:
        keys = pygame.key.get_pressed()
        player.move(keys)

        for enemy in enemies:
            enemy.update()
            if player.rect.colliderect(enemy.rect):
                player.lives -= 1
                enemy.rect.x = WIDTH + random.randint(100, 300)
                enemy.rect.y = random.randint(40, HEIGHT - 40)
                if player.lives <= 0:
                    state = STATE_LOSE

        for coin in coins[:]:
            if player.rect.colliderect(coin.rect):
                score += 1
                coins.remove(coin)
                if coins:
                    coins[0].relocate()

        draw_star_bg()
        pygame.draw.rect(screen, BLUE, player.rect, border_radius=8)
        for enemy in enemies:
            pygame.draw.rect(screen, RED, enemy.rect, border_radius=8)
        for coin in coins:
            pygame.draw.circle(screen, YELLOW, coin.rect.center, 12)
        draw_hud(player, score)
        draw_text('Colete todos os orbes e evite os drones.', font_small, (220, 230, 255), WIDTH // 2, 20)

        if score >= 10:
            state = STATE_WIN

    elif state == STATE_WIN:
        draw_star_bg()
        draw_text('VOCE VENCEU!', font_big, GREEN, WIDTH // 2, 190)
        draw_text('Missao concluida com sucesso.', font_med, WHITE, WIDTH // 2, 250)
        draw_text('Pressione ENTER para voltar ao menu', font_small, WHITE, WIDTH // 2, 320)

    elif state == STATE_LOSE:
        draw_star_bg()
        draw_text('FIM DE JOGO', font_big, RED, WIDTH // 2, 190)
        draw_text('Sua nave foi destruida.', font_med, WHITE, WIDTH // 2, 250)
        draw_text('Pressione R para tentar de novo', font_small, WHITE, WIDTH // 2, 300)
        draw_text('Pressione ENTER para voltar ao menu', font_small, WHITE, WIDTH // 2, 335)

    pygame.display.flip()

pygame.quit()