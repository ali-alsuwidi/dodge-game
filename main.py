import os
import random
import pygame

pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = (info.current_w or 480, info.current_h or 854)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("One Tap Dodge")
clock = pygame.time.Clock()
font = pygame.font.Font(None, max(34, WIDTH // 12))
small_font = pygame.font.Font(None, max(28, WIDTH // 15))

BEST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "best_score.txt")
PALETTES = [
    ((16, 20, 32), (64, 214, 154), (240, 82, 95)),
    ((22, 16, 36), (90, 198, 250), (255, 118, 87)),
    ((14, 28, 26), (250, 204, 85), (235, 77, 128)),
]

def load_best():
    try:
        with open(BEST_FILE, "r", encoding="utf-8") as f:
            return int(f.read().strip())
    except (OSError, ValueError):
        return 0

def save_best(value):
    try:
        with open(BEST_FILE, "w", encoding="utf-8") as f:
            f.write(str(value))
    except OSError:
        pass

def new_game():
    size = max(38, WIDTH // 10)
    player = pygame.Rect(WIDTH // 2 - size // 2, int(HEIGHT * 0.8), size, size)
    return player, [], 0, 0.0, False

best_score = load_best()
player, obstacles, score, spawn_timer, game_over = new_game()
running = True

while running:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.FINGERDOWN:
            if game_over:
                player, obstacles, score, spawn_timer, game_over = new_game()
            else:
                player.centerx = int(event.x * WIDTH)
        elif event.type == pygame.FINGERMOTION and not game_over:
            player.centerx = int(event.x * WIDTH)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_over:
                player, obstacles, score, spawn_timer, game_over = new_game()
            else:
                player.centerx = event.pos[0]
        elif event.type == pygame.MOUSEMOTION and event.buttons[0] and not game_over:
            player.centerx = event.pos[0]

    player.clamp_ip(screen.get_rect())
    level = 1 + score // 10
    bg_color, player_color, obs_color = PALETTES[(level - 1) % len(PALETTES)]

    if not game_over:
        spawn_timer += dt
        interval = max(0.30, 0.85 - score * 0.015)
        if spawn_timer >= interval:
            spawn_timer = 0.0
            obs_w = random.randint(WIDTH // 7, WIDTH // 3)
            obs_h = max(24, HEIGHT // 32)
            obs_x = random.randint(0, WIDTH - obs_w)
            obstacles.append(pygame.Rect(obs_x, -obs_h, obs_w, obs_h))

        fall_speed = HEIGHT * (0.45 + min(0.60, score * 0.014)) * dt
        for obs in obstacles[:]:
            obs.y += int(fall_speed)
            if obs.colliderect(player):
                game_over = True
                if score > best_score:
                    best_score = score
                    save_best(best_score)
            elif obs.top > HEIGHT:
                obstacles.remove(obs)
                score += 1

    screen.fill(bg_color)
    pygame.draw.rect(screen, player_color, player, border_radius=10)
    for obs in obstacles:
        pygame.draw.rect(screen, obs_color, obs, border_radius=6)

    screen.blit(font.render(f"Score: {score}", True, (240, 244, 250)), (20, 24))
    screen.blit(small_font.render(f"Best: {best_score}  Lv.{level}", True, (186, 198, 220)), (20, 68))

    if game_over:
        over_surf = font.render("Tap to Restart", True, (255, 214, 102))
        screen.blit(over_surf, over_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    pygame.display.flip()

pygame.quit()
