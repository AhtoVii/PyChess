import pygame

WIDTH, HEIGHT = 1280, 800  # Resoluutio
SQUARE_SIZE = 100  # Ruudun koko
BOARD_SIZE = SQUARE_SIZE * 8  # Koko pelilaudan koko

LIGHT_COLOR, DARK_COLOR = (255, 255, 255), (110, 150, 86)
SELECT_COLOR = "yellow"      # Valitun ruudun reunus
MOVE_COLOR = "grey"       # Pallo tyhjällä, sallitulla ruudulla
CAPTURE_COLOR = "red"  # Reunus ruudulla, jossa on syötävä nappula


def draw_board(screen):
    """Piirtää ruudukon ja sivupalkin."""
    screen.fill(DARK_COLOR)

    for i in range(32):
        x = (i % 4) * SQUARE_SIZE * 2 + (SQUARE_SIZE if i // 4 % 2 else 0)  # Ruudun x-koordinaatti
        y = (i // 4) * SQUARE_SIZE  # Ruudun y-koordinaatti
        pygame.draw.rect(screen, LIGHT_COLOR, (x, y, SQUARE_SIZE, SQUARE_SIZE))

    # Sivupalkki ja yläreuna (piirretään vain kerran, ei jokaisen ruudun jälkeen)
    pygame.draw.rect(screen, "gray", [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE])
    pygame.draw.rect(screen, "light gray", [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE], 5)
    pygame.draw.rect(screen, "gray", [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE])
    pygame.draw.rect(screen, "light gray", [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE], 5)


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
        x, y = col * SQUARE_SIZE, row * SQUARE_SIZE
        if grid[row][col] == "--":
            center = (x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2)
            pygame.draw.circle(screen, MOVE_COLOR, center, 12)
        else:
            pygame.draw.rect(screen, CAPTURE_COLOR, (x, y, SQUARE_SIZE, SQUARE_SIZE), 4)


def draw_text(screen, font, text, position, color="black"):
    """Piirtää tekstin annettuun kohtaan."""
    screen.blit(font.render(text, True, color), position)