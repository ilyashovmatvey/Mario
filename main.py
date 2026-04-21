import pygame as pg

pg.init()

clock = pg.time.Clock()

SKYBLUE = "#5c94fa"
SPEED = 4

SCREEN_WIDTH, SCREEN_HEIGHT = 900, 700

screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

move_right_images = [
    pg.image.load("img/mar_2.png").convert_alpha(),
    pg.image.load("img/mar_3.png").convert_alpha(),
    pg.image.load("img/mar_4.png").convert_alpha(),
]

move_right = []
move_left = []

for img in move_right_images:
    move_right.append(pg.transform.scale(img, (50, 50/0.752)))

for img in move_right:
    move_left.append(pg.transform.flip(img, True, False))


class Player:
    def __init__(self):
        self.images = move_right
        self.walk_step = 0
        self.anim_counter = 0
        self.anim_speed = 6

        self.idle  = pg.image.load("img/mario_1.png")
        self.idle  = pg.transform.scale(self.idle, (50, 50/0.752))
        self.image = self.idle
        self.rect = self.image.get_rect(bottomleft = (100, SCREEN_HEIGHT - 112.5))

    def move(self):
        self.anim_counter += 1

        if self.anim_counter >= self.anim_speed:
            self.anim_counter = 0
            self.walk_step += 1

            if self.walk_step >= len(self.images):
                self.walk_step = 0

            self.image = self.images[self.walk_step]


    def update(self):
        moving = False
        key = pg.key.get_pressed()
        if key[pg.K_d]:
            self.images = move_right
            self.move()
            moving = True
            if self.rect.right < 250:
                self.rect.x += SPEED

        if key[pg.K_a]:
            self.images = move_left
            self.move()
            moving = True
            if  self.rect.left > 0:
                self.rect.x -= SPEED

        if not moving:
            self.walk_step = 0
            self.image = self.idle




    def draw(self):
        screen.blit(self.image, self.rect)

class Ground:
    def __init__(self):
        self.image = pg.image.load("img/ground2.png")
        self.image = pg.transform.scale(self.image, (SCREEN_WIDTH, 112.5))
        self.rect = self.image.get_rect(bottomleft = (0, SCREEN_HEIGHT))
        self.back_x = 0

    def update(self, player:Player):
        key = pg.key.get_pressed()
        if key[pg.K_d] and player.rect.right > 200:
            self.back_x -= SPEED
            if self.back_x <= -SCREEN_WIDTH:
                self.back_x = 0

    def draw(self):
        screen.blit(self.image, (self.back_x, SCREEN_HEIGHT - 112.5))
        screen.blit(self.image, (self.back_x + SCREEN_WIDTH, SCREEN_HEIGHT - 112.5))


ground = Ground()
player = Player()


def main():
    while True:
        # 1
        for e in pg.event.get():
            if e.type == pg.QUIT:
                return

        # 2
        ground.update(player)
        player.update()

        # 3
        screen.fill(SKYBLUE)

        player.draw()
        ground.draw()
        pg.display.update()
        clock.tick(60)


if __name__ == '__main__':
    main()