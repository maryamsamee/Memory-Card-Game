import pygame
import sys
import random
import os

pygame.init()
pygame.mixer.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

pygame.mixer.music.load(os.path.join(BASE_DIR, "sounds", "bg_music.ogg"))
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Memory Game")
WHITE = (255, 255, 255)

background = pygame.image.load(os.path.join(BASE_DIR, "images", "background.jpg"))
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
card_back = pygame.image.load(os.path.join(BASE_DIR, "images", "back.jpg"))

CARD_SIZE = 110
GAP = 20

LEVELS = {
    1: {"rows": 2, "cols": 3, "pairs": 3},
    2: {"rows": 3, "cols": 4, "pairs": 6},
    3: {"rows": 4, "cols": 4, "pairs": 8},
}

ALL_ICONS = [
    ("cat", "cat.png"),
    ("milk", "milk.png"),
    ("icecream", "icecream.png"),
    ("waffle", "waffle.png"),
    ("sushi", "sushi.png"),
    ("chocolate", "chocolate.png"),
    ("donut", "donut.png"),
    ("cake", "cake.png"),
]


class Card:
    def __init__(self, name, image, x, y):
        self.name = name
        self.image = pygame.transform.scale(image, (CARD_SIZE, CARD_SIZE))
        self.rect = pygame.Rect(x, y, CARD_SIZE, CARD_SIZE)
        self.flipped = False
        self.matched = False

    def draw(self):
        if self.flipped or self.matched:
            screen.blit(self.image, self.rect)
        else:
            screen.blit(pygame.transform.scale(card_back, (CARD_SIZE, CARD_SIZE)), self.rect)

cards = []
flipped_cards = []
can_click = True
check_time = 0
clock = pygame.time.Clock()
level = 1
show_win = False

def setup_level(level):
    global cards, flipped_cards, can_click
    global ROWS, COLS, start_x, start_y, board_width, board_height

    config = LEVELS[level]
    ROWS = config["rows"]
    COLS = config["cols"]
    pairs = config["pairs"]

    selected = ALL_ICONS[:pairs]
    icons = []

    for name, file in selected:
        img = pygame.image.load(os.path.join(BASE_DIR, "images", file))
        icons.append((name, img))
        icons.append((name, img))

    random.shuffle(icons)

    board_width = COLS * CARD_SIZE + (COLS - 1) * GAP
    board_height = ROWS * CARD_SIZE + (ROWS - 1) * GAP
    start_x = (WIDTH - board_width) // 2
    start_y = (HEIGHT - board_height) // 2

    cards.clear()
    flipped_cards.clear()
    can_click = False

    if level > 1:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((255, 182, 193))
        screen.blit(overlay, (0, 0))

        font_level = pygame.font.SysFont(None, 80)
        text = font_level.render(f"LEVEL {level}", True, (255, 255, 255))
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - text.get_height()//2))

        pygame.display.update()
        pygame.time.delay(1200)


    index = 0
    for r in range(ROWS):
        for c in range(COLS):
            name, img = icons[index]
            x = start_x + c * (CARD_SIZE + GAP)
            y = start_y + r * (CARD_SIZE + GAP)
            cards.append(Card(name, img, x, y))
            index += 1


    for card in cards:
        card.flipped = True
    screen.blit(background, (0, 0))
    pygame.draw.rect(
        screen, WHITE,
        (start_x - 20, start_y - 20, board_width + 40, board_height + 40),
        border_radius=12
    )

    for card in cards:
        card.draw()

    pygame.display.update()
    pygame.time.delay(1500)

    for card in cards:
        card.flipped = False

    can_click = True

def level_completed():
    return all(card.matched for card in cards)

setup_level(level)


while True:
    screen.blit(background, (0, 0))

    pygame.draw.rect(
        screen, WHITE,
        (start_x - 20, start_y - 20, board_width + 40, board_height + 40),
        border_radius=12
    )
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and can_click:
            for card in cards:
                if card.rect.collidepoint(event.pos):
                    if not card.flipped and not card.matched:
                        card.flipped = True
                        flipped_cards.append(card)

                        if len(flipped_cards) == 2:
                            can_click = False
                            check_time = pygame.time.get_ticks()

    if len(flipped_cards) == 2:
        if pygame.time.get_ticks() - check_time > 700:
            c1, c2 = flipped_cards

            if c1.name == c2.name:
                c1.matched = True
                c2.matched = True
            else:
                c1.flipped = False
                c2.flipped = False

            flipped_cards.clear()
            can_click = True

    if level_completed():
        pygame.time.delay(800)

        if level < 3:
            level += 1
            setup_level(level)
        else:
            show_win = True
            pygame.mixer.music.fadeout(1500)


    if show_win:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((255, 182, 193))
        screen.blit(overlay, (0, 0))

        font_big = pygame.font.SysFont(None, 80)
        font_small = pygame.font.SysFont(None, 36)

        text1 = font_big.render("YOU WIN !", True, (255, 255, 255))
        text2 = font_small.render("Congratulations!", True, (255, 255, 255))

        screen.blit(text1, (WIDTH//2 - text1.get_width()//2, HEIGHT//2 - 60))
        screen.blit(text2, (WIDTH//2 - text2.get_width()//2, HEIGHT//2 + 10))

        pygame.display.update()
        continue

    for card in cards:
        card.draw()
        
    pygame.display.update()
    clock.tick(60)