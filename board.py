
import pygame
import logic

WIDTH, HEIGHT = 1280, 800  # Resoluutio
SQUARE_SIZE = 100  # Ruudun koko
BOARD_SIZE = SQUARE_SIZE * 8  # Koko pelilaudan koko

LIGHT_COLOR, DARK_COLOR = (255, 255, 255), (110, 150, 86)
SELECT_COLOR = "yellow"      # Valitun ruudun reunus
MOVE_COLOR = "grey"       # Pallo tyhjällä, sallitulla ruudulla
CAPTURE_COLOR = "red"  # Reunus ruudulla, jossa on syötävä nappula

SIDE_BAR_COLOR_LIGHT, SIDE_BAR_COLOR_DARK = (140, 140, 140), (50, 50, 50) 

# Piirtää tekstin annettuun kohtaan.
def draw_text(screen, font, text, position, color="white"):
    screen.blit(font.render(text, True, color), position)

def draw_board(screen):
    # Piirtää ruudukon ja sivupalkin.
    screen.fill(DARK_COLOR)

    font = pygame.font.Font(None, 36)
    for row in range(8):
        for col in range(8):
            x = col * SQUARE_SIZE
            y = row * SQUARE_SIZE
            color = LIGHT_COLOR if (row + col) % 2 == 0 else DARK_COLOR
            pygame.draw.rect(screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))

    # Kirjaimet alarivillä.
    for col, letter in enumerate(logic.LETTERS):
        x = col * SQUARE_SIZE
        y = 7 * SQUARE_SIZE
        color = DARK_COLOR if col % 2 != 0 else LIGHT_COLOR
        draw_text(screen, font, letter, (x + SQUARE_SIZE - 22, y + SQUARE_SIZE - 25), color=color)

    # Numerot vasemmassa reunassa.
    for row, number in enumerate(logic.NUMS):
        x = 0
        y = row * SQUARE_SIZE
        color = DARK_COLOR if row % 2 == 0 else LIGHT_COLOR
        draw_text(screen, font, str(number), (x + 8, y + 8), color=color)

    # Sivupalkki ja yläreuna (piirretään vain kerran, ei jokaisen ruudun jälkeen)
    pygame.draw.rect(screen, SIDE_BAR_COLOR_DARK, [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE])
    pygame.draw.rect(screen, SIDE_BAR_COLOR_LIGHT, [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE], 5)
    pygame.draw.rect(screen, SIDE_BAR_COLOR_DARK, [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE])
    pygame.draw.rect(screen, SIDE_BAR_COLOR_LIGHT, [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE], 5)


def draw_highlights(screen, selected, moves, grid):
    # Korostaa valitun ruudun ja sen sallitut siirrot.

    # selected: olio, jolla on row ja col (esim. logic.Position), tai None
    # moves:    lista (row, col)-pareja
    # grid:     pelilauta, josta nähdään onko kohderuudussa nappula
    
    if selected is not None:
        rect = (selected.col * SQUARE_SIZE, selected.row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
        pygame.draw.rect(screen, SELECT_COLOR, rect, 4)

    for row, col in moves:
        x, y = col * SQUARE_SIZE, row * SQUARE_SIZE
        center = (x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2)
        if grid[row][col] == "--":
            pygame.draw.circle(screen, MOVE_COLOR, center, 16)
        else:
            pygame.draw.circle(screen, CAPTURE_COLOR, center, SQUARE_SIZE / 2, 5)
