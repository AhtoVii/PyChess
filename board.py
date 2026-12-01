import pygame
import logic

WIDTH, HEIGHT = 1280, 800
SQUARE_SIZE = 100
BOARD_SIZE = SQUARE_SIZE * 8

LIGHT_COLOR, DARK_COLOR = (255, 255, 255), (110, 150, 86)
SELECT_COLOR = "yellow"     # Valitun ruudun reunus
MOVE_COLOR = "grey"         # Pallo tyhjällä, sallitulla ruudulla
CAPTURE_COLOR = "red"       # Rengas syötävän nappulan ympärillä
SIDE_BAR_COLOR_LIGHT, SIDE_BAR_COLOR_DARK = (140, 140, 140), (50, 50, 50)

MOVE_DOT_RADIUS = 16
CAPTURE_RING_RADIUS = SQUARE_SIZE // 2 - 4
CAPTURE_RING_WIDTH = 5
LABEL_MARGIN = 8

_font = None


def get_font():
    """Luo fontin kerran ensimmäisellä käyttökerralla (pygame.init() on silloin jo kutsuttu)."""
    global _font
    if _font is None:
        _font = pygame.font.Font(None, 36)
    return _font


def draw_text(screen, font, text, position, color="white"):
    """Piirtää tekstin annettuun kohtaan."""
    screen.blit(font.render(text, True, color), position)


def square_color(row, col):
    return LIGHT_COLOR if (row + col) % 2 == 0 else DARK_COLOR


def draw_board(screen):
    """Piirtää laudan, koordinaattimerkinnät ja sivupalkin."""
    font = get_font()

    for row in range(8):
        for col in range(8):
            rect = (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
            pygame.draw.rect(screen, square_color(row, col), rect)

    # Kirjaimet alarivillä ja numerot vasemmassa reunassa.
    # Merkintä saa vastakkaisen värin kuin ruutu, jonka päällä se on.
    for col, letter in enumerate(logic.LETTERS):
        color = DARK_COLOR if square_color(7, col) == LIGHT_COLOR else LIGHT_COLOR
        pos = ((col + 1) * SQUARE_SIZE - 22, BOARD_SIZE - 25)
        draw_text(screen, font, letter, pos, color)

    for row, number in enumerate(logic.NUMS):
        color = DARK_COLOR if square_color(row, 0) == LIGHT_COLOR else LIGHT_COLOR
        draw_text(screen, font, str(number), (LABEL_MARGIN, row * SQUARE_SIZE + LABEL_MARGIN), color)

    # Oikea sivupalkki
    sidebar = (BOARD_SIZE, 0, WIDTH - BOARD_SIZE, HEIGHT)
    pygame.draw.rect(screen, SIDE_BAR_COLOR_DARK, sidebar)
    pygame.draw.rect(screen, SIDE_BAR_COLOR_LIGHT, sidebar, 5)


def draw_highlights(screen, selected, moves, grid):
    """Korostaa valitun ruudun ja sen sallitut siirrot.

    selected: olio, jolla on row ja col (esim. logic.Position), tai None
    moves:    lista (row, col)-pareja
    grid:     pelilauta, josta nähdään onko kohderuudussa nappula
    """
    if selected is not None:
        rect = (selected.col * SQUARE_SIZE, selected.row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
        pygame.draw.rect(screen, SELECT_COLOR, rect, 4)

    for row, col in moves:
        center = (col * SQUARE_SIZE + SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2)
        if grid[row][col] == "--":
            pygame.draw.circle(screen, MOVE_COLOR, center, MOVE_DOT_RADIUS)
        else:
            pygame.draw.circle(screen, CAPTURE_COLOR, center, CAPTURE_RING_RADIUS, CAPTURE_RING_WIDTH)