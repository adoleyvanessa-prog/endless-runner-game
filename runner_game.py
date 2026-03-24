import pygame
import random
import os
import sys
import math

pygame.init()

try:
    pygame.mixer.init()
    print("Mixer initialized")
except Exception as e:
    print("Mixer error:", e)

# ----------------------------
# SETTINGS
# ----------------------------
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
TITLE = "Endless Runner"

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 180, 0)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(TITLE)
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 32)
small_font = pygame.font.SysFont("arial", 24)

# ----------------------------
# PATHS
# ----------------------------


def get_base_path():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = get_base_path()
IMAGES_DIR = os.path.join(BASE_DIR, "images")

BG_PATH = os.path.join(IMAGES_DIR, "new background.png")
RUN1_PATH = os.path.join(IMAGES_DIR, "man running.png")
RUN2_PATH = os.path.join(IMAGES_DIR, "man runningopp.png")
HURDLE_PATH = os.path.join(IMAGES_DIR, "hurdle.png")
ROCK_PATH = os.path.join(IMAGES_DIR, "rocks.png")
DRINK_PATH = os.path.join(IMAGES_DIR, "blue energy drink.png")
GREEN_DRINK_PATH = os.path.join(IMAGES_DIR, "green energy drink.png")
TROPHY_PATH = os.path.join(IMAGES_DIR, "trophy.png")

JUMP_SOUND_PATH = os.path.join(BASE_DIR, "music", "jump.wav")
COLLECT_SOUND_PATH = os.path.join(BASE_DIR, "music", "item_collect.wav")
POWERUP_SOUND_PATH = os.path.join(BASE_DIR, "music", "power_up.wav")
GAMEOVER_SOUND_PATH = os.path.join(BASE_DIR, "music", "game_over.wav")

# ----------------------------
# LOAD IMAGES
# ----------------------------


def load_image(path, scale=None):
    image = pygame.image.load(path).convert_alpha()
    if scale:
        image = pygame.transform.scale(image, scale)
    return image


background = load_image(BG_PATH)

player_frames = [
    load_image(RUN1_PATH, (160, 160)),
    load_image(RUN2_PATH, (160, 160)),
]

hurdle_img = load_image(HURDLE_PATH, (130, 130))
rock_img = load_image(ROCK_PATH, (100, 100))
drink_img = load_image(DRINK_PATH, (70, 120))
green_drink_img = load_image(GREEN_DRINK_PATH, (70, 120))
trophy_img = load_image(TROPHY_PATH, (40, 40))
big_trophy_img = load_image(TROPHY_PATH, (290, 290))

# ----------------------------
# SOUND EFFECTS
# ----------------------------
jump_sound = None
collect_sound = None
gameover_sound = None
powerup_sound = None

try:
    jump_sound = pygame.mixer.Sound(JUMP_SOUND_PATH)
    collect_sound = pygame.mixer.Sound(COLLECT_SOUND_PATH)
    gameover_sound = pygame.mixer.Sound(GAMEOVER_SOUND_PATH)
    powerup_sound = pygame.mixer.Sound(POWERUP_SOUND_PATH)

    jump_sound.set_volume(0.4)
    collect_sound.set_volume(0.6)
    gameover_sound.set_volume(0.7)
    powerup_sound.set_volume(0.8)

    print("Sounds loaded successfully")
except Exception as e:
    print("Sound error:", e)

# ----------------------------
# GAME VARIABLES
# ----------------------------
GROUND_Y = 600
GRAVITY = 1
JUMP_STRENGTH = -18

score = 0
best_score = 0
drink_score = 0
game_speed = 6
game_over = False
game_started = False
new_best = False

# power-up variables
normal_game_speed = 6
powerup_active = False
powerup_end_time = 0

# ----------------------------
# CLASSES
# ----------------------------


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.frames = player_frames
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect()
        self.rect.x = 150
        self.rect.bottom = GROUND_Y

        self.hitbox = pygame.Rect(0, 0, 52, 92)
        self.hitbox.midbottom = (self.rect.centerx, self.rect.bottom - 4)

        self.velocity_y = 0
        self.on_ground = True
        self.animation_timer = 0

    def jump(self):
        if self.on_ground:
            self.velocity_y = JUMP_STRENGTH
            self.on_ground = False

            if jump_sound:
                jump_sound.play()

    def update(self):
        self.velocity_y += GRAVITY
        self.rect.y += self.velocity_y

        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.velocity_y = 0
            self.on_ground = True

        self.animation_timer += 1
        if self.animation_timer >= 8:
            self.animation_timer = 0
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]

        self.hitbox.midbottom = (self.rect.centerx, self.rect.bottom - 4)


class Obstacle(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        obstacle_type = random.choice(["hurdle", "rock"])

        if obstacle_type == "hurdle":
            self.image = hurdle_img
            self.rect = self.image.get_rect()
            self.rect.bottom = GROUND_Y - 5
            self.hitbox = pygame.Rect(0, 0, 38, 72)
        else:
            self.image = rock_img
            self.rect = self.image.get_rect()
            self.rect.bottom = GROUND_Y
            self.hitbox = pygame.Rect(0, 0, 42, 28)

        self.rect.x = SCREEN_WIDTH + random.randint(50, 300)
        self.hitbox.midbottom = (self.rect.centerx, self.rect.bottom - 3)

    def update(self):
        self.rect.x -= game_speed + 2
        self.hitbox.midbottom = (self.rect.centerx, self.rect.bottom - 3)

        if self.rect.right < 0:
            self.kill()


class BlueDrink(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = drink_img
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(400, 800)
        self.rect.y = random.randint(340, 450)

    def update(self):
        self.rect.x -= max(3, game_speed - 1)
        if self.rect.right < 0:
            self.kill()


class GreenDrink(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = green_drink_img
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(900, 1500)
        self.rect.y = random.randint(220, 320)

    def update(self):
        self.rect.x -= max(3, game_speed - 1)
        if self.rect.right < 0:
            self.kill()

# ----------------------------
# GROUPS
# ----------------------------


all_sprites = pygame.sprite.Group()
obstacles = pygame.sprite.Group()
collectibles = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# ----------------------------
# HELPERS
# ----------------------------


def reset_game():
    global score, game_over, drink_score, new_best
    global powerup_active, powerup_end_time, game_speed

    score = 0
    drink_score = 0
    game_over = False
    new_best = False
    powerup_active = False
    powerup_end_time = 0
    game_speed = normal_game_speed

    obstacles.empty()
    collectibles.empty()
    all_sprites.empty()

    new_player = Player()
    all_sprites.add(new_player)
    return new_player


def draw_background(scroll_x):
    bg_width = background.get_width()
    tiles = SCREEN_WIDTH // bg_width + 2
    for i in range(tiles):
        screen.blit(background, (i * bg_width + scroll_x, 0))


def draw_text(text, font_obj, colour, x, y, bg_colour=None, padding=6):
    text_surface = font_obj.render(text, True, colour)

    if bg_colour:
        rect = text_surface.get_rect(topleft=(x, y))
        rect.inflate_ip(padding * 2, padding * 2)
        pygame.draw.rect(screen, bg_colour, rect)

    screen.blit(text_surface, (x, y))

# ----------------------------
# TIMERS
# ----------------------------


SPAWN_OBSTACLE = pygame.USEREVENT + 1
SPAWN_BLUE_DRINK = pygame.USEREVENT + 2
SPAWN_GREEN_DRINK = pygame.USEREVENT + 3

pygame.time.set_timer(SPAWN_OBSTACLE, 1400)
pygame.time.set_timer(SPAWN_BLUE_DRINK, 5000)
pygame.time.set_timer(SPAWN_GREEN_DRINK, 9000)

# ----------------------------
# MAIN LOOP
# ----------------------------
bg_scroll = 0
running = True

while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not game_started:
                    game_started = True
                elif game_over:
                    player = reset_game()
                else:
                    player.jump()

            if event.key == pygame.K_r and game_over:
                player = reset_game()

        if game_started and not game_over:
            if event.type == SPAWN_OBSTACLE:
                obstacle = Obstacle()
                all_sprites.add(obstacle)
                obstacles.add(obstacle)

            if event.type == SPAWN_BLUE_DRINK:
                drink = BlueDrink()
                all_sprites.add(drink)
                collectibles.add(drink)

            if event.type == SPAWN_GREEN_DRINK:
                green_drink = GreenDrink()
                all_sprites.add(green_drink)
                collectibles.add(green_drink)

    # UPDATE
    if game_started and not game_over:
        all_sprites.update()

        current_time = pygame.time.get_ticks()

        if powerup_active and current_time >= powerup_end_time:
            powerup_active = False

        # Best improvement: boost always feels stronger than current speed
        base_speed = min(10, normal_game_speed + (score / 1500))

        if powerup_active:
            game_speed = base_speed + 3
            score += 2.0
        else:
            game_speed = base_speed
            score += 0.8

        bg_scroll -= game_speed
        if abs(bg_scroll) >= background.get_width():
            bg_scroll = 0

        for obstacle in obstacles:
            if (
                player.hitbox.colliderect(obstacle.hitbox)
                and not powerup_active
            ):
                if score > best_score:
                    best_score = score
                    new_best = True

                if not game_over and gameover_sound:
                    gameover_sound.play()

                game_over = True
                break

        collected_items = pygame.sprite.spritecollide(
            player,
            collectibles,
            True,
        )

        for item in collected_items:
            if isinstance(item, BlueDrink):
                drink_score += 1
                score += 5
                if collect_sound:
                    collect_sound.play()

            elif isinstance(item, GreenDrink):
                powerup_active = True
                powerup_end_time = pygame.time.get_ticks() + 5000
                if powerup_sound:
                    powerup_sound.play()

    # DRAW
    draw_background(bg_scroll)
    all_sprites.draw(screen)

    distance_km = score / 1000
    draw_text(f"Distance: {distance_km:.2f} km", font, BLACK, 20, 20, WHITE)

    best_km = best_score / 1000
    best_text = small_font.render(f"Best: {best_km:.2f} km", True, BLACK)
    best_rect = best_text.get_rect(topleft=(20, 75))

    bg_rect = best_rect.inflate(12, 12)
    pygame.draw.rect(screen, WHITE, bg_rect)

    screen.blit(best_text, best_rect)
    screen.blit(trophy_img, (best_rect.right + 8, best_rect.y - 4))

    draw_text(f"Blue Drinks: {drink_score}", small_font, BLACK, 20, 115, WHITE)

    if powerup_active:
        draw_text("BOOST ACTIVE!", small_font, GREEN, 20, 155, WHITE)

    if not game_started:
        center_x = SCREEN_WIDTH // 2

        title_surface = font.render("Endless Runner", True, BLACK)
        title_rect = title_surface.get_rect(center=(center_x, 200))
        pygame.draw.rect(screen, WHITE, title_rect.inflate(20, 16))
        screen.blit(title_surface, title_rect)

        desc_surface = small_font.render(
            "Run as far as you can, collect blue drinks, and dodge obstacles!",
            True,
            BLACK,
        )
        desc_rect = desc_surface.get_rect(center=(center_x, 260))
        pygame.draw.rect(screen, WHITE, desc_rect.inflate(20, 12))
        screen.blit(desc_surface, desc_rect)

        tip_surface = small_font.render(
            "Catch green drinks for a speed boost and temporary immunity!",
            True,
            BLACK,
        )
        tip_rect = tip_surface.get_rect(center=(center_x, 300))
        pygame.draw.rect(screen, WHITE, tip_rect.inflate(20, 12))
        screen.blit(tip_surface, tip_rect)

        start_surface = font.render("Press SPACE to begin", True, BLACK)
        start_rect = start_surface.get_rect(center=(center_x, 370))
        pygame.draw.rect(screen, WHITE, start_rect.inflate(20, 16))
        screen.blit(start_surface, start_rect)

        jump_surface = small_font.render("Press SPACE to jump", True, BLACK)
        jump_rect = jump_surface.get_rect(center=(center_x, 430))
        pygame.draw.rect(screen, WHITE, jump_rect.inflate(20, 12))
        screen.blit(jump_surface, jump_rect)

    if game_over:
        center_x = SCREEN_WIDTH // 2

        game_over_surface = font.render("GAME OVER", True, BLACK)
        game_over_rect = game_over_surface.get_rect(center=(center_x, 180))
        pygame.draw.rect(screen, WHITE, game_over_rect.inflate(20, 16))
        screen.blit(game_over_surface, game_over_rect)

        if new_best:
            bounce_offset = math.sin(pygame.time.get_ticks() / 180) * 12
            trophy_rect = big_trophy_img.get_rect(
                center=(center_x, int(350 + bounce_offset))
            )
            screen.blit(big_trophy_img, trophy_rect)

            trophy_font = pygame.font.SysFont("arial", 18, bold=True)
            text_surface = trophy_font.render("NEW BEST!", True, BLACK)
            text_rect = text_surface.get_rect(
                center=(trophy_rect.centerx, trophy_rect.centery - 45)
            )

            outline = trophy_font.render("NEW BEST!", True, WHITE)
            screen.blit(outline, (text_rect.x - 1, text_rect.y - 1))
            screen.blit(text_surface, text_rect)

            best_surface = small_font.render(
                f"{best_score / 1000:.2f} km", True, BLACK
            )
            best_msg_rect = best_surface.get_rect(center=(center_x, 510))
            pygame.draw.rect(screen, WHITE, best_msg_rect.inflate(20, 14))
            screen.blit(best_surface, best_msg_rect)

            restart_surface = small_font.render(
                "Press R or SPACE to restart", True, BLACK
            )
            restart_rect = restart_surface.get_rect(center=(center_x, 560))
            pygame.draw.rect(screen, WHITE, restart_rect.inflate(20, 14))
            screen.blit(restart_surface, restart_rect)

        else:
            restart_surface = small_font.render(
                "Press R or SPACE to restart", True, BLACK
            )
            restart_rect = restart_surface.get_rect(center=(center_x, 260))
            pygame.draw.rect(screen, WHITE, restart_rect.inflate(20, 14))
            screen.blit(restart_surface, restart_rect)

    pygame.display.update()

pygame.quit()
sys.exit()
