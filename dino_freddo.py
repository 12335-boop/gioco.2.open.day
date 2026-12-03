"""
Dino Freddo - clone del dinosauro di Chrome con palette fredda.

Requisiti:  pip install pygame
Avvio:      python dino_freddo.py

Comandi:
    SPAZIO / SU   -> salta
    GIU           -> abbassati (tienilo premuto)
    R / SPAZIO    -> ricomincia dopo il game over
    ESC           -> esci
"""

import random
import sys

import pygame

# ---------------------------------------------------------------- impostazioni
W, H = 900, 400
GROUND_Y = 320
FPS = 60

GRAVITY = 0.85
JUMP_SPEED = -15.5
START_SPEED = 7.0
MAX_SPEED = 19.0

# ------------------------------------------------------------ palette fredda
BG_TOP = (8, 14, 36)
BG_BOTTOM = (24, 40, 78)
STAR = (170, 205, 255)
CLOUD = (40, 62, 110)
GROUND_LINE = (58, 134, 255)
GROUND_DOT = (46, 92, 170)
DINO = (111, 255, 233)
DINO_DARK = (50, 190, 190)
CACTUS = (76, 201, 240)
CACTUS_DARK = (40, 140, 200)
BIRD = (167, 139, 250)
BIRD_DARK = (120, 95, 210)
TEXT = (200, 230, 255)
TEXT_DIM = (110, 140, 190)
ACCENT = (111, 255, 233)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Dino Freddo")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas,couriernew,monospace", 22, bold=True)
font_big = pygame.font.SysFont("consolas,couriernew,monospace", 42, bold=True)
font_small = pygame.font.SysFont("consolas,couriernew,monospace", 16)


def make_gradient():
    surf = pygame.Surface((W, H))
    for y in range(H):
        t = y / H
        c = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        pygame.draw.line(surf, c, (0, y), (W, y))
    return surf


BACKGROUND = make_gradient()


# ------------------------------------------------------------------- sfondo
class Parallax:
    """Stelle lontane, nuvole e puntini sul terreno che scorrono."""

    def __init__(self):
        self.stars = [[random.randint(0, W), random.randint(0, GROUND_Y - 80),
                       random.choice([1, 1, 2])] for _ in range(70)]
        self.clouds = [[random.randint(0, W), random.randint(40, 170),
                        random.randint(60, 110)] for _ in range(4)]
        self.dots = [[random.randint(0, W), random.randint(GROUND_Y + 12, H - 10),
                      random.randint(2, 6)] for _ in range(35)]

    def update(self, speed):
        for s in self.stars:
            s[0] -= speed * 0.05 * s[2]
            if s[0] < 0:
                s[0] = W
                s[1] = random.randint(0, GROUND_Y - 80)
        for c in self.clouds:
            c[0] -= speed * 0.25
            if c[0] < -c[2]:
                c[0] = W + random.randint(0, 200)
                c[1] = random.randint(40, 170)
        for d in self.dots:
            d[0] -= speed
            if d[0] < 0:
                d[0] = W + random.randint(0, 100)
                d[1] = random.randint(GROUND_Y + 12, H - 10)

    def draw(self, surf):
        for x, y, size in self.stars:
            pygame.draw.rect(surf, STAR, (int(x), y, size, size))
        for x, y, w in self.clouds:
            x = int(x)
            pygame.draw.rect(surf, CLOUD, (x, y, w, 14), border_radius=7)
            pygame.draw.rect(surf, CLOUD, (x + w // 4, y - 10, w // 2, 14), border_radius=7)
        pygame.draw.line(surf, GROUND_LINE, (0, GROUND_Y), (W, GROUND_Y), 3)
        for x, y, w in self.dots:
            pygame.draw.rect(surf, GROUND_DOT, (int(x), y, w, 2))


# --------------------------------------------------------------------- dino
class Dino:
    STAND = (44, 48)
    DUCK = (58, 30)

    def __init__(self):
        self.x = 80
        self.y = GROUND_Y  # y dei piedi
        self.vy = 0.0
        self.ducking = False
        self.frame = 0.0

    @property
    def on_ground(self):
        return self.y >= GROUND_Y

    @property
    def size(self):
        return self.DUCK if self.ducking and self.on_ground else self.STAND

    @property
    def rect(self):
        w, h = self.size
        return pygame.Rect(self.x, int(self.y - h), w, h)

    @property
    def hitbox(self):
        return self.rect.inflate(-12, -8)

    def jump(self):
        if self.on_ground:
            self.vy = JUMP_SPEED

    def update(self, keys):
        self.ducking = keys[pygame.K_DOWN]
        # scendi in fretta se ti abbassi in aria
        g = GRAVITY * (2.2 if self.ducking and not self.on_ground else 1.0)
        self.vy += g
        self.y += self.vy
        if self.y >= GROUND_Y:
            self.y = GROUND_Y
            self.vy = 0
        self.frame += 0.25

    def draw(self, surf, dead=False):
        r = self.rect
        x, y = r.topleft
        step = int(self.frame) % 2

        def box(c, dx, dy, w, h):
            pygame.draw.rect(surf, c, (x + dx, y + dy, w, h))

        if self.ducking and self.on_ground:
            box(DINO, 0, 10, 8, 6)            # coda
            box(DINO, 4, 8, 40, 16)           # corpo
            box(DINO, 40, 2, 18, 14)          # testa
            box(DINO_DARK, 46, 12, 12, 3)     # bocca
            box(BG_TOP, 50, 5, 3, 3)          # occhio
            box(DINO_DARK, 14, 24 if step else 22, 8, 6 if step else 8)
            box(DINO_DARK, 28, 22 if step else 24, 8, 8 if step else 6)
        else:
            box(DINO, 0, 18, 10, 8)           # coda
            box(DINO, 8, 14, 26, 22)          # corpo
            box(DINO, 24, 0, 20, 18)          # testa
            box(DINO_DARK, 34, 12, 10, 3)     # bocca
            box(DINO_DARK, 30, 26, 8, 4)      # braccino
            if dead:
                pygame.draw.line(surf, BG_TOP, (x + 34, y + 3), (x + 40, y + 9), 2)
                pygame.draw.line(surf, BG_TOP, (x + 40, y + 3), (x + 34, y + 9), 2)  # occhio a X
            else:
                box(BG_TOP, 36, 4, 4, 4)      # occhio
            if self.on_ground:
                box(DINO_DARK, 14, 36, 8, 12 if step else 8)
                box(DINO_DARK, 26, 36, 8, 8 if step else 12)
            else:
                box(DINO_DARK, 14, 36, 8, 12)
                box(DINO_DARK, 26, 36, 8, 12)


# ---------------------------------------------------------------- ostacoli
class Cactus:
    def __init__(self, x):
        self.count = random.choice([1, 1, 2, 3])
        self.h = random.randint(40, 70)
        self.w = 22 * self.count + 6 * (self.count - 1)
        self.x = float(x)

    @property
    def rect(self):
        return pygame.Rect(int(self.x), GROUND_Y - self.h, self.w, self.h)

    @property
    def hitbox(self):
        return self.rect.inflate(-8, -6)

    def update(self, speed):
        self.x -= speed

    def draw(self, surf):
        for i in range(self.count):
            bx = int(self.x) + i * 28
            top = GROUND_Y - self.h
            pygame.draw.rect(surf, CACTUS, (bx + 7, top, 9, self.h), border_radius=4)
            # braccia
            pygame.draw.rect(surf, CACTUS, (bx, top + 14, 7, 6))
            pygame.draw.rect(surf, CACTUS, (bx, top + 8, 5, 12), border_radius=2)
            pygame.draw.rect(surf, CACTUS, (bx + 16, top + 20, 7, 6))
            pygame.draw.rect(surf, CACTUS, (bx + 18, top + 12, 5, 14), border_radius=2)
            pygame.draw.rect(surf, CACTUS_DARK, (bx + 12, top + 2, 2, self.h - 4))


class Bird:
    W, H = 46, 30

    def __init__(self, x):
        self.x = float(x)
        # alto: colpisce il dino in piedi, ma passa sopra se ti abbassi
        # basso: colpisce anche se abbassato, quindi va saltato
        self.y = random.choice([GROUND_Y - 62, GROUND_Y - 62, GROUND_Y - 38])
        self.frame = 0.0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), self.y, self.W, self.H)

    @property
    def hitbox(self):
        return self.rect.inflate(-10, -12)

    def update(self, speed):
        self.x -= speed * 1.12
        self.frame += 0.18

    def draw(self, surf):
        x, y = int(self.x), self.y
        up = int(self.frame) % 2 == 0
        pygame.draw.rect(surf, BIRD, (x + 8, y + 12, 30, 10), border_radius=5)   # corpo
        pygame.draw.rect(surf, BIRD, (x, y + 14, 12, 5))                          # becco
        pygame.draw.rect(surf, BIRD_DARK, (x + 2, y + 17, 8, 2))
        pygame.draw.rect(surf, BIRD, (x + 34, y + 10, 12, 6))                     # coda
        pygame.draw.rect(surf, BG_TOP, (x + 10, y + 14, 3, 3))                    # occhio
        wy = y - 2 if up else y + 20
        pygame.draw.polygon(surf, BIRD_DARK,
                            [(x + 16, y + 14 if up else y + 20), (x + 30, y + 14 if up else y + 20),
                             (x + 26, wy), (x + 18, wy)])


# ------------------------------------------------------------------- gioco
class Game:
    def __init__(self):
        self.hi = 0
        self.bg = Parallax()
        self.reset()

    def reset(self):
        self.dino = Dino()
        self.obstacles = []
        self.speed = START_SPEED
        self.distance = 0.0
        self.next_spawn = 500
        self.over = False
        self.flash = 0

    @property
    def score(self):
        return int(self.distance / 10)

    def spawn(self):
        x = W + 40
        if self.score > 250 and random.random() < 0.3:
            self.obstacles.append(Bird(x))
        else:
            self.obstacles.append(Cactus(x))
        # distanza minima di sicurezza proporzionale alla velocita
        gap = random.randint(int(self.speed * 22), int(self.speed * 42))
        self.next_spawn = self.distance + gap + 200

    def update(self):
        keys = pygame.key.get_pressed()
        if self.over:
            self.bg.update(0)
            return

        self.dino.update(keys)
        self.speed = min(MAX_SPEED, self.speed + 0.0035)
        self.distance += self.speed
        self.bg.update(self.speed)

        if self.distance >= self.next_spawn:
            self.spawn()

        for o in self.obstacles:
            o.update(self.speed)
        self.obstacles = [o for o in self.obstacles if o.rect.right > -20]

        hb = self.dino.hitbox
        if any(hb.colliderect(o.hitbox) for o in self.obstacles):
            self.over = True
            self.hi = max(self.hi, self.score)

        # lampeggio ogni 100 punti
        if self.score and self.score % 100 == 0 and self.flash == 0:
            self.flash = 20
        if self.flash:
            self.flash -= 1

    def draw(self, started=True):
        screen.blit(BACKGROUND, (0, 0))
        if self.flash and self.flash % 6 < 3:
            veil = pygame.Surface((W, H), pygame.SRCALPHA)
            veil.fill((111, 255, 233, 25))
            screen.blit(veil, (0, 0))

        self.bg.draw(screen)
        for o in self.obstacles:
            o.draw(screen)
        self.dino.draw(screen, dead=self.over)

        # punteggio
        hi_txt = font.render(f"HI {self.hi:05d}", True, TEXT_DIM)
        sc_txt = font.render(f"{self.score:05d}", True, TEXT)
        screen.blit(hi_txt, (W - 280, 20))
        screen.blit(sc_txt, (W - 120, 20))

        if not started:
            t = font.render("premi SPAZIO per iniziare", True, TEXT)
            screen.blit(t, t.get_rect(center=(W // 2, 130)))

        if self.over:
            t = font_big.render("G A M E   O V E R", True, ACCENT)
            screen.blit(t, t.get_rect(center=(W // 2, 130)))
            s = font_small.render("premi SPAZIO o R per ricominciare", True, TEXT)
            screen.blit(s, s.get_rect(center=(W // 2, 175)))

        pygame.display.flip()


def main():
    game = Game()
    started = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if game.over:
                    if event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_UP):
                        hi = game.hi
                        game.reset()
                        game.hi = hi
                else:
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        started = True
                        game.dino.jump()

        if started:
            game.update()
        game.draw(started)

        clock.tick(FPS)


if __name__ == "__main__":
    main()
