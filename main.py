import pygame
import sys
import os
import random
import math

os.environ['SDL_VIDEO_CENTERED'] = '1'
pygame.init()

# ============================================================
#   تنظیمات صفحه (نسخه دسکتاپ - پنجره 1280x720)
# ============================================================
VIEW_W, VIEW_H = 1280, 720
screen = pygame.display.set_mode((VIEW_W, VIEW_H))
pygame.display.set_caption("Head Ball 2 - PC Edition")

clock = pygame.time.Clock()
FPS = 60
GROUND_Y = VIEW_H - 80

GOAL_WIDTH = int(60)
GOAL_HEIGHT = int(220)

font = pygame.font.SysFont(None, 35, bold=True)
font_big = pygame.font.SysFont(None, 50, bold=True)
font_menu = pygame.font.SysFont(None, 60, bold=True)
font_small = pygame.font.SysFont(None, 25, bold=True)

SKY = (100, 150, 200)
GRASS = (60, 160, 70)
GRASS_DARK = (45, 130, 55)
LINE_COLOR = (255, 255, 255)
GOAL_COLOR = (240, 240, 240)
POST_COLOR = (200, 200, 200)
BTN_COLOR = (255, 255, 255, 90)
BTN_ACTIVE = (255, 255, 0, 160)
BTN_BORDER = (255, 255, 255, 200)

# ============================================================
#   بارگذاری عکس‌ها
# ============================================================
def load_image(filename, size, fallback_color):
    try:
        img = pygame.image.load(filename).convert_alpha()
        return pygame.transform.smoothscale(img, size)
    except:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surf, fallback_color, (0, 0, size[0], size[1]), border_radius=10)
        return surf

P_W = 160
P_H = 180
ball_size = 45

characters = []
colors = [(200, 50, 50), (50, 50, 200), (50, 200, 50), (200, 200, 50), (200, 50, 200), (50, 200, 200), (200, 100, 50), (100, 50, 200), (50, 100, 50), (200, 150, 150), (150, 150, 50), (100, 100, 100)]
for i in range(12):
    img = load_image(f"player{i+1}.png", (P_W, P_H), colors[i])
    characters.append(img)

img_ball = load_image("ball.png", (ball_size, ball_size), (255, 255, 255))

# ============================================================
#   ساخت زمین
# ============================================================
def build_field_surface(grass_color, grass_dark_color):
    surf = pygame.Surface((VIEW_W, VIEW_H)).convert()
    surf.fill(SKY)
    
    random.seed(42) 
    for row in range(20):
        y_base = int(VIEW_H * 0.05) + row * int(20)
        if y_base > GROUND_Y - 10: break
        for x in range(0, VIEW_W, 20): 
            color = random.choice([(200, 50, 50), (50, 50, 200), (200, 200, 50), (50, 200, 50), (200, 200, 200), (150, 50, 150), (250, 150, 50)])
            pygame.draw.rect(surf, color, (x, y_base, 10, 12), border_radius=2)
            pygame.draw.circle(surf, (255, 200, 150), (x + 5, y_base - 3), 4)

    pygame.draw.rect(surf, grass_color, (0, GROUND_Y, VIEW_W, VIEW_H - GROUND_Y))
    stripe_w = 60
    for i in range(0, VIEW_W, stripe_w * 2):
        pygame.draw.rect(surf, grass_dark_color, (i, GROUND_Y, stripe_w, VIEW_H - GROUND_Y))
    
    penalty_w = 120
    penalty_h = 100
    pygame.draw.rect(surf, LINE_COLOR, (0, GROUND_Y - penalty_h, penalty_w, penalty_h), 3)
    pygame.draw.rect(surf, LINE_COLOR, (VIEW_W - penalty_w, GROUND_Y - penalty_h, penalty_w, penalty_h), 3)

    def draw_goal(x):
        post_thickness = 6
        pygame.draw.rect(surf, POST_COLOR, (x, GROUND_Y - GOAL_HEIGHT, GOAL_WIDTH, post_thickness))
        pygame.draw.rect(surf, POST_COLOR, (x, GROUND_Y - GOAL_HEIGHT, post_thickness, GOAL_HEIGHT))
        pygame.draw.rect(surf, POST_COLOR, (x + GOAL_WIDTH - post_thickness, GROUND_Y - GOAL_HEIGHT, post_thickness, GOAL_HEIGHT))
        for i in range(1, 10):
            y = GROUND_Y - (GOAL_HEIGHT // 10) * i
            pygame.draw.line(surf, GOAL_COLOR, (x, y), (x + GOAL_WIDTH, y), 1)
        for i in range(1, 5):
            x_net = x + (GOAL_WIDTH // 5) * i
            pygame.draw.line(surf, GOAL_COLOR, (x_net, GROUND_Y - GOAL_HEIGHT), (x_net, GROUND_Y), 1)
            
    draw_goal(0)
    draw_goal(VIEW_W - GOAL_WIDTH)

    return surf

# ============================================================
#   کلاس ذرات (افکت جرقه)
# ============================================================
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-8, 8)
        self.vy = random.uniform(-12, 0)
        self.life = random.randint(20, 40)
        self.max_life = self.life
        self.color = color
        self.size = random.randint(2, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.5
        self.life -= 1

    def draw(self, surf):
        if self.life > 0:
            alpha = int(255 * (self.life / self.max_life))
            color = (*self.color[:3], alpha)
            s = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, color, (self.size, self.size), self.size)
            surf.blit(s, (int(self.x) - self.size, int(self.y) - self.size))

# ============================================================
#   کلاس ذرات آب و هوا (باران / برف)
# ============================================================
class WeatherParticle:
    def __init__(self, weather_type):
        self.reset(weather_type, initial=True)
        
    def reset(self, weather_type, initial=False):
        self.weather_type = weather_type
        self.x = random.randint(-50, VIEW_W + 50)
        self.y = random.randint(-VIEW_H, 0) if initial else random.randint(-100, -10)
        
        if weather_type == "Rain":
            self.vx = random.uniform(-3, -1)
            self.vy = random.uniform(15, 25)
            self.length = random.randint(10, 20)
            self.color = (150, 180, 255)
        elif weather_type == "Snow":
            self.vx = random.uniform(-1, 1)
            self.vy = random.uniform(2, 5)
            self.radius = random.randint(2, 5)
            self.color = (255, 255, 255)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.y > VIEW_H or self.x < -50 or self.x > VIEW_W + 50:
            self.reset(self.weather_type)

    def draw(self, surf):
        if self.weather_type == "Rain":
            pygame.draw.line(surf, self.color, (self.x, self.y), (self.x + self.vx*0.5, self.y + self.length), 2)
        elif self.weather_type == "Snow":
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)

# ============================================================
#   کلاس بازیکن
# ============================================================
class Player:
    def __init__(self, x, image, facing_right=True):
        self.x = x
        self.y = GROUND_Y
        self.w = P_W
        self.h = P_H
        self.vx = 0
        self.vy = 0
        self.on_ground = True
        self.image = image
        self.facing_right = facing_right
        self.speed = 8
        self.jump_power = -20
        self.gravity = 1.0
        
        self.jump_timer = 0
        self.defensive_jump_timer = 0
        self.cooldown = 0
        self.shot_cooldown = 0
        
        if image:
            self.image_flipped = pygame.transform.flip(image, True, False)

    def move(self, dx):
        self.vx = dx
        self.x += dx
        if dx > 0: self.facing_right = True
        elif dx < 0: self.facing_right = False
        self.x = max(self.w // 2, min(VIEW_W - self.w // 2, self.x))

    def jump(self):
        if self.cooldown > 0: return
        if self.on_ground:
            if self.jump_timer > 0:
                self.vy = self.jump_power * 1.3
                self.on_ground = False
                self.jump_timer = 0
                self.defensive_jump_timer = 25 
                self.cooldown = 40 
            else:
                self.vy = self.jump_power
                self.on_ground = False
                self.jump_timer = 15 

    def physics(self):
        if self.cooldown > 0: self.cooldown -= 1
        if self.jump_timer > 0: self.jump_timer -= 1
        if self.defensive_jump_timer > 0: self.defensive_jump_timer -= 1
        if self.shot_cooldown > 0: self.shot_cooldown -= 1
        
        self.vy += self.gravity
        self.y += self.vy
        if self.y >= GROUND_Y:
            self.y = GROUND_Y
            self.vy = 0
            self.on_ground = True

    def draw(self, surf):
        img = self.image if self.facing_right else self.image_flipped
        if self.defensive_jump_timer > 0:
            img = img.copy()
            img.set_alpha(150)
        rect = img.get_rect(midbottom=(int(self.x), int(self.y)))
        surf.blit(img, rect)

    def get_head(self):
        head_center_y = self.y - self.h + int(self.h * 0.35)
        head_radius = int(self.w * 0.35)
        return (self.x, head_center_y), head_radius

    def get_body_rect(self):
        body_w = int(self.w * 0.6)
        body_h = int(self.h * 0.85)
        rect = pygame.Rect(0, 0, body_w, body_h)
        rect.midbottom = (int(self.x), int(self.y))
        return rect

# ============================================================
#   کلاس توپ
# ============================================================
class Ball:
    def __init__(self, x, y, image):
        self.x = x
        self.y = y
        self.r = ball_size // 2
        self.vx = 0
        self.vy = 0
        self.gravity = 0.7
        self.bounce = 0.75
        self.image = image

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        if self.y + self.r >= GROUND_Y:
            self.y = GROUND_Y - self.r
            self.vy = -self.vy * self.bounce
            if abs(self.vy) < 1: self.vy = 0
        if self.x - self.r < 0:
            self.x = self.r
            self.vx = -self.vx * self.bounce
        if self.x + self.r > VIEW_W:
            self.x = VIEW_W - self.r
            self.vx = -self.vx * self.bounce

    def draw(self, surf):
        if self.image:
            rect = self.image.get_rect(center=(int(self.x), int(self.y)))
            surf.blit(self.image, rect)
        else:
            pygame.draw.circle(surf, (255, 255, 255), (int(self.x), int(self.y)), self.r)

    def get_rect(self):
        return pygame.Rect(self.x - self.r, self.y - self.r, self.r * 2, self.r * 2)
    
    def reset(self):
        self.x = VIEW_W // 2
        self.y = VIEW_H // 2
        self.vx = 0
        self.vy = 0

# ============================================================
#   منطق برخورد
# ============================================================
def ball_player_collision(ball, player, particles):
    if player.defensive_jump_timer > 0:
        return

    (hx, hy), hr = player.get_head()
    dx = ball.x - hx
    dy = ball.y - hy
    d2 = dx * dx + dy * dy
    r_sum = ball.r + hr
    
    if d2 < r_sum * r_sum and d2 > 0:
        dist = d2 ** 0.5
        overlap = r_sum - dist
        nx, ny = dx / dist, dy / dist
        ball.x += nx * overlap
        ball.y += ny * overlap
        
        power = 12
        if not player.on_ground and player.vy < 0:
            ball.vy = -abs(power + player.vy * 0.4) 
            ball.vx = nx * power + player.vx * 0.5
        else:
            ball.vx = nx * power + player.vx * 0.5
            ball.vy = ny * power - player.vy * 0.3
            
        for _ in range(10): particles.append(Particle(ball.x, ball.y, (255, 255, 100)))
        return

    body_rect = player.get_body_rect()
    if body_rect.colliderect(ball.get_rect()):
        power = 9
        if ball.x < player.x: 
            ball.vx = -power
            if player.facing_right: ball.vx = power
        else: 
            ball.vx = power
            if not player.facing_right: ball.vx = -power
        ball.vy = -6
        for _ in range(6): particles.append(Particle(ball.x, ball.y, (255, 200, 100)))

def execute_power_shot(ball, player, particles):
    if abs(ball.x - player.x) < player.w * 1.5 and abs(ball.y - (player.y - player.h // 2)) < player.h:
        direction = 1 if player.facing_right else -1
        ball.vx = 40 * direction
        ball.vy = -10
        player.shot_cooldown = 120 
        for _ in range(20): particles.append(Particle(ball.x, ball.y, (255, 100, 0)))

# ============================================================
#   هوش مصنوعی (با درجه سختی)
# ============================================================
class AIController:
    def __init__(self, player, ball, difficulty):
        self.player = player
        self.ball = ball
        self.difficulty = difficulty
        
        # تنظیمات بر اساس درجه سختی
        if difficulty == "Easy":
            self.speed = 4.5
            self.reaction_offset = 150 # خطای هدف‌گیری
            self.jump_prob = 0.2
        elif difficulty == "Medium":
            self.speed = 7
            self.reaction_offset = 60
            self.jump_prob = 0.5
        else: # Hard
            self.speed = 10
            self.reaction_offset = 10
            self.jump_prob = 0.85

    def update(self):
        p = self.player
        b = self.ball
        
        # پیش‌بینی حرکت توپ + اعمال خطا بر اساس سختی
        future_x = b.x + b.vx * 5 + random.randint(-self.reaction_offset, self.reaction_offset)
        
        if b.x > VIEW_W * 0.4:
            target_x = future_x
            if target_x > p.x + 10: p.move(self.speed)
            elif target_x < p.x - 10: p.move(-self.speed)
            
            # احتمال پرش
            if p.on_ground and abs(b.x - p.x) < p.w * 0.8 and b.y < GROUND_Y - p.h * 0.4:
                if random.random() < self.jump_prob:
                    p.jump()
        else:
            home_x = VIEW_W - GOAL_WIDTH - p.w
            if p.x < home_x - 20: p.move(self.speed)
            elif p.x > home_x + 20: p.move(-self.speed)
            
            if p.on_ground and abs(b.x - p.x) < p.w * 0.7 and b.y < GROUND_Y - p.h * 0.3:
                if random.random() < self.jump_prob:
                    p.jump()

# ============================================================
#   منو (با انتخاب سختی و آب و هوا)
# ============================================================
def show_menu():
    menu_running = True
    selected_img = None
    selected_grass = GRASS
    selected_grass_dark = GRASS_DARK
    
    grass_options = [
        ((60, 160, 70), (45, 130, 55)),   # سبز عادی
        ((80, 130, 180), (60, 100, 150)), # آبی
        ((180, 130, 80), (150, 100, 50)), # قهوه‌ای
    ]
    grass_index = 0
    
    difficulty_options = ["Easy", "Medium", "Hard"]
    diff_index = 1
    
    weather_options = ["Sunny", "Rainy", "Snowy"]
    weather_index = 0
    
    cols = 4
    rows = 3
    card_w = 200
    card_h = 180
    gap_x = 40
    gap_y = 30
    
    start_x = (VIEW_W - (cols * card_w + (cols - 1) * gap_x)) // 2
    start_y = 100
    
    rects = []
    for r in range(rows):
        for c in range(cols):
            rect = pygame.Rect(start_x + c * (card_w + gap_x), start_y + r * (card_h + gap_y), card_w, card_h)
            rects.append(rect)
    
    # دکمه‌های تنظیمات
    btn_grass_rect = pygame.Rect(VIEW_W // 2 - 350, VIEW_H - 80, 200, 50)
    btn_diff_rect = pygame.Rect(VIEW_W // 2 - 100, VIEW_H - 80, 200, 50)
    btn_weather_rect = pygame.Rect(VIEW_W // 2 + 150, VIEW_H - 80, 200, 50)
    
    while menu_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                for i, rect in enumerate(rects):
                    if rect.collidepoint(mx, my):
                        selected_img = characters[i]
                        menu_running = False
                        break
                if btn_grass_rect.collidepoint(mx, my):
                    grass_index = (grass_index + 1) % len(grass_options)
                    selected_grass, selected_grass_dark = grass_options[grass_index]
                if btn_diff_rect.collidepoint(mx, my):
                    diff_index = (diff_index + 1) % len(difficulty_options)
                if btn_weather_rect.collidepoint(mx, my):
                    weather_index = (weather_index + 1) % len(weather_options)
        
        screen.fill((30, 30, 30))
        
        title = font_menu.render("SELECT PLAYER", True, (255, 255, 255))
        screen.blit(title, (VIEW_W // 2 - title.get_width() // 2, 30))
        
        for i, rect in enumerate(rects):
            pygame.draw.rect(screen, (50, 50, 50), rect)
            pygame.draw.rect(screen, (255, 255, 255), rect, 2)
            img_rect = characters[i].get_rect(center=(rect.centerx, rect.centery))
            screen.blit(characters[i], img_rect)
            
        # رسم دکمه‌ها
        pygame.draw.rect(screen, selected_grass, btn_grass_rect)
        pygame.draw.rect(screen, (255, 255, 255), btn_grass_rect, 3)
        txt_grass = font_small.render("CHANGE GRASS", True, (255, 255, 255))
        screen.blit(txt_grass, (btn_grass_rect.centerx - txt_grass.get_width() // 2, btn_grass_rect.centery - txt_grass.get_height() // 2))
        
        pygame.draw.rect(screen, (100, 100, 100), btn_diff_rect)
        pygame.draw.rect(screen, (255, 255, 255), btn_diff_rect, 3)
        txt_diff = font_small.render(f"DIFF: {difficulty_options[diff_index]}", True, (255, 255, 255))
        screen.blit(txt_diff, (btn_diff_rect.centerx - txt_diff.get_width() // 2, btn_diff_rect.centery - txt_diff.get_height() // 2))
        
        pygame.draw.rect(screen, (100, 100, 100), btn_weather_rect)
        pygame.draw.rect(screen, (255, 255, 255), btn_weather_rect, 3)
        txt_weather = font_small.render(f"WEATHER: {weather_options[weather_index]}", True, (255, 255, 255))
        screen.blit(txt_weather, (btn_weather_rect.centerx - txt_weather.get_width() // 2, btn_weather_rect.centery - txt_weather.get_height() // 2))
        
        pygame.display.flip()
        clock.tick(FPS)
        
    return selected_img, selected_grass, selected_grass_dark, difficulty_options[diff_index], weather_options[weather_index]

# ============================================================
#   اجرای بازی (دسکتاپ)
# ============================================================
def run_game(selected_img, grass, grass_dark, difficulty, weather):
    FIELD_SURF = build_field_surface(grass, grass_dark)
    
    p1 = Player(200, selected_img, True)
    p2 = Player(VIEW_W - 200, characters[1], False)
    ball = Ball(VIEW_W // 2, 200, img_ball)
    ai = AIController(p2, ball, difficulty)

    score1 = 0
    score2 = 0
    match_time = 90
    start_ticks = pygame.time.get_ticks()
    
    particles = []
    confetti = []
    
    # تولید ذرات آب و هوا
    weather_particles = []
    if weather != "Sunny":
        for _ in range(150 if weather == "Rain" else 100):
            weather_particles.append(WeatherParticle(weather))

    running = True
    game_over = False

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and game_over:
                btn_again = pygame.Rect(VIEW_W//2 - 100, VIEW_H//2 + 50, 200, 50)
                if btn_again.collidepoint(event.pos):
                    return True

        if not game_over:
            keys = pygame.key.get_pressed()
            
            # کنترل بازیکن 1
            p1.vx = 0
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                p1.move(-p1.speed * (2 if p1.defensive_jump_timer > 0 else 1))
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                p1.move(p1.speed * (2 if p1.defensive_jump_timer > 0 else 1))
            
            # پرش
            if (keys[pygame.K_w] or keys[pygame.K_SPACE] or keys[pygame.K_UP]) and p1.on_ground:
                p1.jump()
                
            # شوت قدرتی
            if (keys[pygame.K_s] or keys[pygame.K_LSHIFT]) and p1.shot_cooldown == 0:
                execute_power_shot(ball, p1, particles)

            # تایمر
            elapsed = (pygame.time.get_ticks() - start_ticks) // 1000
            remaining = max(0, match_time - elapsed)
            if remaining <= 0:
                game_over = True
                for _ in range(100):
                    confetti.append(Particle(random.randint(0, VIEW_W), -10, (random.randint(100,255), random.randint(100,255), random.randint(100,255))))

            p1.physics()
            ai.update()
            p2.physics()
            
            ball.update()
            ball_player_collision(ball, p1, particles)
            ball_player_collision(ball, p2, particles)

            # گل
            if ball.x + ball.r > VIEW_W - GOAL_WIDTH and ball.y > GROUND_Y - GOAL_HEIGHT:
                score1 += 1
                ball.reset()
                for _ in range(40): particles.append(Particle(ball.x, ball.y, (255, 50, 50)))
            elif ball.x - ball.r < GOAL_WIDTH and ball.y > GROUND_Y - GOAL_HEIGHT:
                score2 += 1
                ball.reset()
                for _ in range(40): particles.append(Particle(ball.x, ball.y, (50, 50, 255)))

        for p in particles[:]:
            p.update()
            if p.life <= 0:
                particles.remove(p)
                
        if game_over:
            for c in confetti:
                c.x += c.vx * 0.2
                c.y += 3
                c.update()
            confetti = [c for c in confetti if c.y < VIEW_H]

        # --- رسم ---
        screen.fill((0,0,0))
        screen.blit(FIELD_SURF, (0, 0))
        
        # افکت تاریک شدن هوا در باران
        if weather == "Rain":
            dark_overlay = pygame.Surface((VIEW_W, VIEW_H), pygame.SRCALPHA)
            dark_overlay.fill((0, 0, 50, 100)) # آبی تیره با شفافیت
            screen.blit(dark_overlay, (0, 0))
        
        if not game_over:
            p1.draw(screen)
            p2.draw(screen)
            ball.draw(screen)
            
            # رسم آب و هوا
            for wp in weather_particles:
                wp.update()
                wp.draw(screen)
            
            for p in particles:
                p.draw(screen)
            
            score_txt = font.render(f"{score1} - {score2}", True, (255, 255, 255))
            
            time_bar_bg = pygame.Rect(VIEW_W//2 - 150, 10, 300, 20)
            pygame.draw.rect(screen, (50, 50, 50), time_bar_bg)
            time_bar_fill = pygame.Rect(VIEW_W//2 - 150, 10, int(300 * (remaining / match_time)), 20)
            pygame.draw.rect(screen, (0, 255, 0) if remaining > 30 else (255, 0, 0), time_bar_fill)
            pygame.draw.rect(screen, (255, 255, 255), time_bar_bg, 2)
            
            screen.blit(score_txt, (VIEW_W // 2 - score_txt.get_width() // 2, 35))
            
            # راهنمای کلیدها
            keys_txt = font_small.render("A/D: Move | W/Space: Jump | S/Shift: Power Shot", True, (255, 255, 255))
            screen.blit(keys_txt, (10, VIEW_H - 30))
            
        else:
            screen.fill((0, 0, 0))
            for c in confetti:
                c.draw(screen)
                
            if score1 > score2:
                win_txt = font_menu.render("YOU WIN!", True, (0, 255, 0))
            elif score2 > score1:
                win_txt = font_menu.render("YOU LOSE!", True, (255, 0, 0))
            else:
                win_txt = font_menu.render("DRAW!", True, (255, 255, 0))
            
            final_score = font_big.render(f"{score1} - {score2}", True, (255, 255, 255))
            
            screen.blit(win_txt, (VIEW_W // 2 - win_txt.get_width() // 2, VIEW_H // 2 - 100))
            screen.blit(final_score, (VIEW_W // 2 - final_score.get_width() // 2, VIEW_H // 2 - 20))
            
            btn_again_rect = pygame.Rect(VIEW_W//2 - 100, VIEW_H//2 + 50, 200, 50)
            pygame.draw.rect(screen, (0, 150, 0), btn_again_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 255, 255), btn_again_rect, 3, border_radius=10)
            again_txt = font.render("PLAY AGAIN", True, (255, 255, 255))
            screen.blit(again_txt, (btn_again_rect.centerx - again_txt.get_width() // 2, btn_again_rect.centery - again_txt.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)
        
    return False

# ============================================================
#   شروع برنامه
# ============================================================
while True:
    sel_img, sel_grass, sel_grass_dark, difficulty, weather = show_menu()
    play_again = run_game(sel_img, sel_grass, sel_grass_dark, difficulty, weather)
    if not play_again:
        break

pygame.quit()
sys.exit()