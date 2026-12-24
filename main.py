import random
import pygame

pygame.init()
info = pygame.display.Info()
WIDTH, HEIGHT = (info.current_w or 480, info.current_h or 854)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("One Tap Dodge")
clock = pygame.time.Clock()
font = pygame.font.Font(None, max(36, WIDTH // 11))


def new_game():
    size = max(38, WIDTH // 10)
    player = pygame.Rect(WIDTH // 2 - size // 2, int(HEIGHT * 0.8), size, size)
    return player, [], 0, 0, False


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

    if not game_over:
        spawn_timer += dt
        interval = max(0.32, 0.85 - score * 0.015)
        if spawn_timer >= interval:
            spawn_timer = 0
            obs_w = random.randint(WIDTH // 7, WIDTH // 3)
            obs_h = max(24, HEIGHT // 32)
            obs_x = random.randint(0, WIDTH - obs_w)
            obstacles.append(pygame.Rect(obs_x, -obs_h, obs_w, obs_h))

        fall_speed = HEIGHT * (0.45 + min(0.55, score * 0.012)) * dt
        for obs in obstacles[:]:
            obs.y += int(fall_speed)
            if obs.colliderect(player):
                game_over = True
            elif obs.top > HEIGHT:
                obstacles.remove(obs)
                score += 1

    screen.fill((16, 20, 32))
    pygame.draw.rect(screen, (64, 214, 154), player, border_radius=10)
    for obs in obstacles:
        pygame.draw.rect(screen, (240, 82, 95), obs, border_radius=6)

    score_surf = font.render(f"Score: {score}", True, (240, 244, 250))
    screen.blit(score_surf, (20, 24))

    if game_over:
        over_surf = font.render("Tap to Restart", True, (255, 214, 102))
        screen.blit(over_surf, over_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

    pygame.display.flip()

pygame.quit()
