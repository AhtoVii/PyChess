import pygame

WIDTH, HEIGHT = 1280, 800 # Resoluutio
SQUARE_SIZE = 100 # Ruudun koko
BOARD_SIZE = SQUARE_SIZE * 8 # Koko pelilaudan koko

LIGHT_COLOR, DARK_COLOR = (175, 175, 175), (90, 130, 66)

'''
       PELILAUTA
0,0                  0,7
Rb Nb Bb Qb Kb Bb Nb Rb
Pb Pb Pb Pb Pb Pb Pb Pb
-- -- -- -- -- -- -- --
-- -- -- -- -- -- -- --
-- -- -- -- -- -- -- --
-- -- -- -- -- -- -- --
Pw Pw Pw Pw Pw Pw Pw Pw
Rw Nw Bw Qw Kw Bw Nw Rw
7,0                  7,7
'''

# Pelilaudan piirtäminen
def draw_board(screen):
    screen.fill(DARK_COLOR)

    for i in range(32):
        x = (i % 4) * SQUARE_SIZE * 2 + (SQUARE_SIZE if i // 4 % 2 else 0) # Lasketaan ruudun x-koordinaatti
        y = (i // 4) * SQUARE_SIZE # Lasketaan ruudun y-koordinaatti
        pygame.draw.rect(screen, LIGHT_COLOR, (x, y, SQUARE_SIZE, SQUARE_SIZE)) # Piirretään ruutu

        # Piirretään sivupalkki ja yläreuna
        pygame.draw.rect(screen, "gray", [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE])
        pygame.draw.rect(screen, "light gray", [0, BOARD_SIZE, WIDTH, HEIGHT - BOARD_SIZE], 5)
        pygame.draw.rect(screen, "gray", [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE])
        pygame.draw.rect(screen, "light gray", [BOARD_SIZE, 0, WIDTH - BOARD_SIZE, BOARD_SIZE], 5)