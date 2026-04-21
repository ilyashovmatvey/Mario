
import pygame
import sys
import time

# Настройки
TILE = 40
SCREEN_W = 800
SCREEN_H = 480
FPS = 60
GRAVITY = 1200
JUMP_V = -600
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
UI_BG = (40, 40, 40)
UI_BUTTON = (70, 130, 180)
UI_BUTTON_HOVER = (100, 160, 210)

# Уровни (4 уровня, можно редактировать)
LEVELS = [
[
"                    ",
"                  L ",
" L                  ",
"             GGGGGGG",
"GGGG                ",
"          S         ",
"      GGGGGGGG   GGG",
"                    ",
"   GGG       GGGG   ",
" P                F ",
"GGGGGGGGGGGGGGGGGGGG",
"GGGGGGGGGGGGGGGGGGGG",
],
# уровень 2 — средний
[
"                    ",
"                    ",
"       L    L       ",
"                    ",
"    S       S       ",
"   GGG     GGG      ",
"                    ",
"        GGGGGG      ",
"   GGG              ",
" P               F  ",
"GGGGGGGGGG  S   GGGG",
"GGGGGGGGGGGGGGGGGGGG",
],
# уровень 3 — узкий с платформами
[
"                    ",
"                    ",
"   L         L      ",
"                    ",
"   GGG     GGGGGG   ",
"       S            ",
"     GGGGG       GGG",
"                    ",
"  P         GGGGGG  ",
"                  F ",
"GGGGG     S    GGGGG",
"GGGGGGGGGGGGGGGGGGGG",
],
# уровень 4 — вертикально-горизонтальный тест
[
"        S           ",
"        G   L       ",
"        G           ",
"    P   G   G       ",
"    GGGGG   G       ",
"            G  S    ",
"       GGGGGGGGGG   ",
"  L                 ",
"    GGG      GGG    ",
"                 F  ",
"GGGGGGGGGGGGGGGGGGGG",
"GGGGGGGGGGGGGGGGGGGG",
],
]

# Построение уровня: возвращаем списки прямоугольников, старт игрока и размеры мира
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
        self.x = x - w//2
        self.y = y - h//2
        self.w = w
        self.h = h

        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.rect = pygame.Rect(int(self.x), int(self.y), w, h)

    def get_rect(self):
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        return self.rect

    def update(self, dt, solids):
        # движение по X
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
        self.
        self.vx = MOVE_SPEED

    def stop(self):
        self.vx = 0

class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Scrolling World — Menu & Levels")
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 20)
        self.bigfont = pygame.font.SysFont("Arial", 36)

        self.levels = LEVELS
        self.current_level = 0
        self.state = 'menu'  # menu / playing
        # меню: кнопки будут созданы динамически
        self.menu_buttons = []
        self.create_menu_buttons()

        # поля уровня (будут заполнены при выборе уровня)
        self.solids = []
        self.spikes = []
        self.luckies = []
        self.finish = None
        self.player = None
        self.world_width = 0
        self.world_height = 0
        self.cam_x = 0
        self.cam_y = 0

        self.image_player = pygame.image.load("img/mario_1.png")
        self.move_right = pygame.image.load("img/mario_4.png")
        self.image_brick = pygame.image.load("img/brick.png")
        self.image_spike = pygame.image.load("img/spike2.png")
        self.image_lucky = pygame.image.load("img/lucky.png")
        self.image_lucky_used = pygame.image.load("img/lucky_used.jpg")


        self.image_player = pygame.transform.scale(self.image_player, (28, 36))
        self.move_right = pygame.transform.scale(self.image_player, (28, 36))
        self.move_right = pygame.transform.flip(self.image_player, (28, 36))
        self.image_brick = pygame.transform.scale(self.image_brick, (TILE, TILE))
        self.image_spike = pygame.transform.scale(self.image_spike, (TILE, TILE))
        self.image_lucky = pygame.transform.scale(self.image_lucky, (TILE, TILE))
        self.image_lucky_used = pygame.transform.scale(self.image_lucky_used, (TILE, TILE))


    def create_menu_buttons(self):
        # создаём кнопку для каждого уровня
        padding = 20
        btn_w = 300
        btn_h = 50
        total_h = len(self.levels) * (btn_h + padding)
        start_y = (SCREEN_H - total_h) // 2
        self.menu_buttons = []
        for i in range(len(self.levels)):
            x = (SCREEN_W - btn_w) // 2
            y = start_y + i * (btn_h + padding)
            rect = pygame.Rect(x, y, btn_w, btn_h)
            label = f"Уровень {i+1}"
            self.menu_buttons.append({'rect': rect, 'label': label, 'index': i})

    def start_level(self, index):
        (self.solids, self.spikes, self.luckies,
         self.finish, player_start,
         self.world_width, self.world_height) = build_level(self.levels[index])
        self.player = Player(player_start[0], player_start[1])
        self.current_level = index
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.win = False
        self.level_finish_time = None
        self.cam_x = 0
        self.cam_y = 0
        self.state = 'playing'

    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            if self.state == 'menu':
                self.handle_menu_events()
                self.draw_menu()
            elif self.state == 'playing':
                self.handle_game_events()
                if not self.game_over and not self.win:
                    self.update(dt)
                self.draw()
            pygame.display.flip()

    # ---------- Меню ----------
    def handle_menu_events(self):
        mx, my = pygame.mouse.get_pos()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                # проверка нажатия на кнопки
                for btn in self.menu_buttons:
                    if btn['rect'].collidepoint(mx, my):
                        self.start_level(btn['index'])
            elif e.type == pygame.KEYDOWN:
                # клавиши 1..n для выбора уровня
                if pygame.K_1 <= e.key <= pygame.K_9:
                    num = e.key - pygame.K_1
                    if 0 <= num < len(self.levels):
                        self.start_level(num)
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

    def draw_menu(self):
        self.screen.fill(UI_BG)
        title = self.bigfont.render("Выберите уровень", True, (240,240,240))
        self.screen.blit(title, ((SCREEN_W - title.get_width())//2, 40))
        mx, my = pygame.mouse.get_pos()
        for btn in self.menu_buttons:
            r = btn['rect']
            # подсветка при наведении
            color = UI_BUTTON_HOVER if r.collidepoint(mx, my) else UI_BUTTON
            pygame.draw.rect(self.screen, color, r, border_radius=6)
            label = self.font.render(btn['label'], True, (255,255,255))
            self.screen.blit(label, (r.x + (r.width - label.get_width())//2, r.y + (r.height - label.get_height())//2))
        hint = self.font.render("Вы можете нажать 1-4 на клавиатуре или щёлкнуть мышью. Esc — выход.", True, (200,200,200))
        self.screen.blit(hint, (20, SCREEN_H - 40))

    # ---------- Игра ----------
    def handle_game_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self.player.move_left()
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.player.move_right()
                elif e.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    self.player.jump()
                elif e.key == pygame.K_r:
                    self.start_level(self.current_level)
                elif e.key == pygame.K_n:
                    # следующий уровень
                    next_idx = (self.current_level + 1) % len(self.levels)
                    self.start_level(next_idx)
                elif e.key == pygame.K_m:
                    # вернуться в меню
                    self.state = 'menu'
                elif e.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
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

        # шипы
        r = self.player.get_rect()
        for s in self.spikes:
            if r.colliderect(s):
                self.player_die()
                return

        # провал за пределы мира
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
                next_idx = self.current_level + 1
                if next_idx < len(self.levels):
                    self.score += 500
                    self.start_level(next_idx)
                else:
                    self.win = True

        # камера
        self.update_camera()

    def update_camera(self):
        target_x = int(self.player.x + self.player.w//2 - SCREEN_W // 2)
        target_y = int(self.player.y + self.player.h//2 - SCREEN_H // 2)
        self.cam_x = target_x
        self.cam_y = target_y
        # ограничиваем по границам мира
        self.cam_x = max(0, min(self.cam_x, max(0, self.world_width - SCREEN_W)))
        self.cam_y = max(0, min(self.cam_y, max(0, self.world_height - SCREEN_H)))

    def draw(self):
        # фон игрового мира
        self.screen.fill(BG_COLOR)

        def world_rect(r):
            return pygame.Rect(r.x - self.cam_x, r.y - self.cam_y, r.width, r.height)

        for s in self.solids:
            self.screen.blit(self.image_brick, (s.x - self.cam_x, s.y - self.cam_y))
            # pygame.draw.rect(self.screen, GROUND_COLOR, world_rect(s))

        for s in self.spikes:
            self.screen.blit(self.image_spike, (s.x - self.cam_x, s.y - self.cam_y))
            # r = world_rect(s)
            # cols = 3
            # step = max(1, r.width // cols)
            # for i in range(cols):
            #     px = r.left + i*step
            #     points = [(px, r.bottom), (px + step, r.bottom), (px + step//2, r.top)]
            #     pygame.draw.polygon(self.screen, SPIKE_COLOR, points)

        for lb in self.luckies:
            img = self.image_lucky_used if lb["used"] else self.image_lucky
            r = lb["rect"]
            self.screen.blit(img, (r.x - self.cam_x, r.y - self.cam_y))

            # r = world_rect(lb['rect'])
            # color = LUCKY_USED_COLOR if lb['used'] else LUCKY_COLOR
            # pygame.draw.rect(self.screen, color, r)
            # if not lb['used']:
            #     txt = self.font_render("?")
            #     self.screen.blit(txt, (r.centerx - txt.get_width()//2, r.centery - txt.get_height()//2))

        if self.finish:
            r = world_rect(self.finish)
            pygame.draw.rect(self.screen, FINISH_COLOR, r)
            fx = r.right + 4
            fy = r.top
            pygame.draw.rect(self.screen, (80,80,80), (fx, fy, 6, r.height))
            pygame.draw.polygon(self.screen, (255,0,0), [(fx+6, fy+8), (fx+6+18, fy+14), (fx+6, fy+20)])

        # игрок
        pr = self.player.get_rect()
        pr_screen = pygame.Rect(pr.x - self.cam_x, pr.y - self.cam_y, pr.width, pr.height)
        self.screen.blit(self.image_player, pr)


        # HUD
        hud = self.font_render(f"Уровень: {self.current_level+1}/{len(self.levels)}   Очки: {getattr(self,'score',0)}   Жизни: {getattr(self,'lives',0)}")
        self.screen.blit(hud, (10, 8))

        instr = self.font_render("←/→ A/D - движение, Пробел/W - прыжок, R - рестарт, N - следующий, M - меню")
        self.screen.blit(instr, (10, SCREEN_H - 28))

        if self.level_finish_time is not None:
            msg = self.font_render("Финиш! Переход...")
            self.screen.blit(msg, ((SCREEN_W - msg.get_width())//2, SCREEN_H//2 - 30))

        if getattr(self, 'win', False):
            s = self.bigfont.render("Поздравляем! Все уровни пройдены. Нажмите R для рестарта или M в меню", True, TEXT_COLOR)
            self.screen.blit(s, ((SCREEN_W - s.get_width())//2, SCREEN_H//2 - 40))
        if getattr(self, 'game_over', False):
            s = self.bigfont.render("Game Over! Нажмите R для рестарта или M в меню", True, TEXT_COLOR)
            self.screen.blit(s, ((SCREEN_W - s.get_width())//2, SCREEN_H//2 - 40))

    def font_render(self, text):
        return self.font.render(text, True, TEXT_COLOR)

    def player_die(self):
        self.lives -= 1
        if self.lives <= 0:
            self.game_over = True
        else:
            # респаун в старт
            _, _, _, _, player_start, _, _ = build_level(self.levels[self.current_level])
            self.player = Player(player_start[0], player_start[1])
            self.update_camera()

if __name__ == "__main__":
    game = Game()
    game.run()
