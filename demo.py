
import pygame
import sys
import time

# Настройки
TILE = 40
SCREEN_W = 800   # ширина окна
SCREEN_H = 480   # высота окна
FPS = 60
GRAVITY = 1200
JUMP_V = -520
MOVE_SPEED = 220
MAX_FALL_SPEED = 1000

# Цвета
BG_COLOR = (135, 206, 235)
GROUND_COLOR = (95, 62, 19)
PLAYER_COLOR = (255, 50, 50)
SPIKE_COLOR = (30, 30, 30)
LUCKY_COLOR = (255, 215, 0)
LUCKY_USED_COLOR = (160, 140, 20)
FINISH_COLOR = (0, 160, 0)
TEXT_COLOR = (20, 20, 20)

# Уровни: сделаем карту шире (пример)
# Каждая строка — ряд тайлов, длина строки определяет ширину уровня
LEVELS = [
[
# очень широкая строка (всего 60 символов) — можно редактировать/удлинять
"                                                          ",
"                                                          ",
"      L         S        L         S        L             ",
"                                                          ",
"   GGGGGGG      GGGGGGG       GGGGGGG       GGGGGGG       ",
"                                                          ",
"       GGGGGGGGG       GGGGGGGGG       GGGGGGG            ",
"                                                          ",
"      GGG    GGGG      GGG     GGG    GGG      GGG        ",
" P                                                        ",
"GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
"GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
],
# можно добавить дополнительные уровни поменьше/побольше
[
"                    ",
"                    ",
"       L    L       ",
"                    ",
"    S       S       ",
"   GGG     GGG      ",
"                    ",
"        GGGGGG   F  ",
"   GGG              ",
" P                  ",
"GGGGGGGGGG  S   GGGG",
"GGGGGGGGGGGGGGGGGGGG",
],
]

def build_level(map_lines):
    solids = []
    spikes = []
    luckies = []
    finish = None
    player_start = None
    rows = len(map_lines)
    cols = max(len(row) for row in map_lines)
    for row_idx, row in enumerate(map_lines):
        for col_idx, ch in enumerate(row):
            x = col_idx * TILE
            y = row_idx * TILE
            rect = pygame.Rect(x, y, TILE, TILE)
            if ch == 'G':
                solids.append(rect)
            elif ch == 'S':
                spikes.append(rect)
            elif ch == 'L':
                luckies.append({'rect': rect, 'used': False})
            elif ch == 'F':
                finish = rect
            elif ch == 'P':
                player_start = (x + TILE//2, y + TILE//2)
    if not player_start:
        player_start = (TILE + TILE//2, SCREEN_H - 3*TILE + TILE//2)
    world_width = cols * TILE
    world_height = rows * TILE
    return solids, spikes, luckies, finish, player_start, world_width, world_height

class Player:
    def __init__(self, x, y, w=28, h=36):
        self.w = w
        self.h = h
        self.x = x - w//2
        self.y = y - h//2
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.rect = pygame.Rect(int(self.x), int(self.y), w, h)

    def get_rect(self):
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        return self.rect

    def update(self, dt, solids):
        # горизонтальное движение
        self.x += self.vx * dt
        r = self.get_rect()
        for s in solids:
            if r.colliderect(s):
                if self.vx > 0:
                    self.x = s.left - self.w
                elif self.vx < 0:
                    self.x = s.right
                r = self.get_rect()

        # вертикальная физика
        self.vy += GRAVITY * dt
        if self.vy > MAX_FALL_SPEED:
            self.vy = MAX_FALL_SPEED
        self.y += self.vy * dt

        # коллизии по Y
        r = self.get_rect()
        self.on_ground = False
        for s in solids:
            if r.colliderect(s):
                if self.vy > 0:
                    self.y = s.top - self.h
                    self.vy = 0
                    self.on_ground = True
                elif self.vy < 0:
                    self.y = s.bottom
                    self.vy = 0
                r = self.get_rect()

    def jump(self):
        if self.on_ground:
            self.vy = JUMP_V
            self.on_ground = False

    def move_left(self):
        self.vx = -MOVE_SPEED

    def move_right(self):
        self.vx = MOVE_SPEED

    def stop(self):
        self.vx = 0

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Scrolling World — Mini Mario-like")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 20)
        self.bigfont = pygame.font.SysFont("Arial", 40)

        self.levels = LEVELS
        self.current_level = 0
        self.reset_level(self.current_level)

    def reset_level(self, level_index):
        level_index = max(0, min(level_index, len(self.levels)-1))
        self.current_level = level_index
        (self.solids, self.spikes, self.luckies,
         self.finish, player_start,
         self.world_width, self.world_height) = build_level(self.levels[level_index])
        self.player = Player(player_start[0], player_start[1])
        self.score = 0 if not hasattr(self, 'score') else self.score
        self.lives = 3 if not hasattr(self, 'lives') else self.lives
        self.game_over = False
        self.win = False
        self.level_finish_time = None

        # камера (смещение мира)
        self.cam_x = 0
        self.cam_y = 0

    def next_level(self):
        if self.current_level + 1 < len(self.levels):
            self.reset_level(self.current_level + 1)
        else:
            self.win = True

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            self.handle_events()
            if not self.game_over and not self.win:
                self.update(dt)
            self.draw()
            pygame.display.flip()

    def handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self.player.move_left()
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.player.move_right()
                elif e.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    self.player.jump()
                elif e.key == pygame.K_r:
                    self.reset_level(self.current_level)
                elif e.key == pygame.K_n:
                    self.next_level()
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            elif e.type == pygame.KEYUP:
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                        self.player.move_right()
                    else:
                        self.player.stop()
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                        self.player.move_left()
                    else:
                        self.player.stop()

    def update(self, dt):
        old_rect = self.player.get_rect().copy()
        self.player.update(dt, self.solids)

        # столкновение с шипами
        r = self.player.get_rect()
        for s in self.spikes:
            if r.colliderect(s):
                self.player_die()
                return

        # провал
        if self.player.y > self.world_height + 200 or self.player.y > SCREEN_H + 400:
            self.player_die()
            return

        # лакибоксы
        for lb in self.luckies:
            if lb['used']:
                continue
            brec = lb['rect']
            if r.colliderect(brec):
                if self.player.vy < 0 and old_rect.top >= brec.bottom - 1:
                    lb['used'] = True
                    self.score += 100
                    self.player.vy = 120

        # финиш
        if self.finish and r.colliderect(self.finish):
            if self.level_finish_time is None:
                self.level_finish_time = time.time()
            elif time.time() - self.level_finish_time > 0.6:
                if self.current_level + 1 < len(self.levels):
                    self.score += 500
                    self.next_level()
                else:
                    self.win = True

        # обновляем камеру (камера следует за игроком, центрируя его по экрану)
        self.update_camera()

    def update_camera(self):
        # цель: держать игрока почти в центре экрана по X
        target_x = int(self.player.x + self.player.w//2 - SCREEN_W // 2)
        target_y = int(self.player.y + self.player.h//2 - SCREEN_H // 2)

        # плавное движение камеры (можно убрать и сделать мгновенно)
        self.cam_x = target_x
        self.cam_y = target_y

        # ограничение камеры краями мира
        self.cam_x = max(0, min(self.cam_x, max(0, self.world_width - SCREEN_W)))
        self.cam_y = max(0, min(self.cam_y, max(0, self.world_height - SCREEN_H)))

    def draw(self):
        self.screen.fill(BG_COLOR)

        # рисуем мир со смещением камеры (мир двигается, игрок визуально остаётся в центре)
        def world_rect(r):
            return pygame.Rect(r.x - self.cam_x, r.y - self.cam_y, r.width, r.height)

        for s in self.solids:
            pygame.draw.rect(self.screen, GROUND_COLOR, world_rect(s))

        for s in self.spikes:
            r = world_rect(s)
            cols = 3
            step = r.width // cols
            for i in range(cols):
                px = r.left + i*step
                points = [(px, r.bottom), (px + step, r.bottom), (px + step//2, r.top)]
                pygame.draw.polygon(self.screen, SPIKE_COLOR, points)

        for lb in self.luckies:
            r = world_rect(lb['rect'])
            color = LUCKY_USED_COLOR if lb['used'] else LUCKY_COLOR
            pygame.draw.rect(self.screen, color, r)
            if not lb['used']:
                txt = self.font_render("?")
                self.screen.blit(txt, (r.centerx - txt.get_width()//2, r.centery - txt.get_height()//2))

        if self.finish:
            r = world_rect(self.finish)
            pygame.draw.rect(self.screen, FINISH_COLOR, r)
            fx = r.right + 4
            fy = r.top
            pygame.draw.rect(self.screen, (80,80,80), (fx, fy, 6, r.height))
            pygame.draw.polygon(self.screen, (255,0,0), [(fx+6, fy+8), (fx+6+18, fy+14), (fx+6, fy+20)])

        # игрок (рисуется тоже со смещением, чтобы казалось, что он остаётся на месте)
        pr = self.player.get_rect()
        pr_screen = pygame.Rect(pr.x - self.cam_x, pr.y - self.cam_y, pr.width, pr.height)
        pygame.draw.rect(self.screen, PLAYER_COLOR, pr_screen)

        # HUD
        hud = self.font_render(f"Очки: {self.score}   Жизни: {self.lives}   Уровень: {self.current_level+1}/{len(self.levels)}")
        self.screen.blit(hud, (10, 8))

        instr = self.font_render("←/→ A/D - движение, Пробел/W - прыжок, R - рестарт, N - следующий уровень")
        self.screen.blit(instr, (10, SCREEN_H - 28))

        if self.level_finish_time is not None:
            msg = self.font_render("Финиш! Переход...")
            self.screen.blit(msg, ((SCREEN_W - msg.get_width())//2, SCREEN_H//2 - 30))

        if self.win:
            s = self.bigfont.render("Поздравляем! Все уровни пройдены. Нажмите R для рестарта", True, TEXT_COLOR)
            self.screen.blit(s, ((SCREEN_W - s.get_width())//2, SCREEN_H//2 - 40))
        if self.game_over:
            s = self.bigfont.render("Game Over! Нажмите R для рестарта", True, TEXT_COLOR)
            self.screen.blit(s, ((SCREEN_W - s.get_width())//2, SCREEN_H//2 - 40))

    def font_render(self, text):
        return self.font.render(text, True, TEXT_COLOR)

    def player_die(self):
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            # респаун в старт
            sx, sy = (self.player.x, self.player.y)
            _, _, _, _, player_start, _, _ = build_level(self.levels[self.current_level])
            self.player = Player(player_start[0], player_start[1])
            self.update_camera()

if __name__ == "__main__":
    game = Game()
    game.run()
