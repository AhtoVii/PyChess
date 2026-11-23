import pygame

import board
import pieces

pygame.init()

screen = pygame.display.set_mode((board.WIDTH, board.HEIGHT))
pygame.display.set_caption("Shakki")

timer = pygame.time.Clock()
fps = 60

running = True
selected_square = None

while running:
# event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    board.draw_board(screen)
    pieces.draw_pieces(screen)

    pygame.display.flip()
    
    timer.tick(60)

pygame.quit()
