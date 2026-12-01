import pygame

import board
import logic
import piece_images

pygame.init()

screen = pygame.display.set_mode((board.WIDTH, board.HEIGHT))
pygame.display.set_caption("Shakki")
font = pygame.font.Font(None, 36)

piece_images.load_images()

timer = pygame.time.Clock()
FPS = 60

selected = None                      # Valitun nappulan ruutu (logic.Position) tai None
valid_moves = []                     # Valitun nappulan sallitut kohteet: [(rivi, sarake), ...]
captured_by = {"w": [], "b": []}     # captured_by["w"] = nappulat, jotka valkoinen on syönyt
winner = ""
game_over = logic.GameResult.ONGOING  # Peli on käynnissä, tasapeli tai shakkimatti

promotion_pending = None   # (pos, target) kun korotusta odotetaan, muuten None
promotion_rects = []       # [(pygame.Rect, "Q"), ...] klikkausalueet

def reset_game():
    global selected, valid_moves, captured_by, winner, game_over, promotion_pending, promotion_rects
    selected = None
    valid_moves = []
    captured_by = {"w": [], "b": []}
    winner = ""
    game_over = logic.GameResult.ONGOING

    promotion_pending = None
    promotion_rects = []      

def square_from_mouse(mouse_pos):
    x, y = mouse_pos
    if x >= board.BOARD_SIZE or y >= board.BOARD_SIZE:
        return None
    return logic.Position(y // board.SQUARE_SIZE, x // board.SQUARE_SIZE)

def make_move(pos, target):
    global selected, valid_moves, promotion_pending

    piece = logic.board[pos.row][pos.col]

    if logic.pawn.needs_promotion(piece, target):
        promotion_pending = (pos, target)
        selected, valid_moves = None, []
        return

    finish_move(pos, target)

def finish_move(pos, target, promote_to="Q"):
    global selected, valid_moves, game_over, winner

    piece = logic.board[pos.row][pos.col]
    taken = logic.board[target.row][target.col]

    # Syönti (tavallinen tai ohestalyönti)
    if taken != "--":
        captured_by[piece[0]].append(str(taken))
    elif logic.is_en_passant(piece, pos, target):
        captured_by[piece[0]].append(str(logic.board[pos.row][target.col]))

    logic.move_piece(piece, pos, target, promote_to)  # Vaihtaa myös vuoron

    selected, valid_moves = None, []

    # Vuoro on vaihtunut: tarkista onko uudella pelaajalla siirtoja
    next_color = logic.current_color()
    game_over = logic.game_over(next_color)
    if game_over == logic.GameResult.CHECKMATE:
        winner = "Valkoinen" if next_color == "b" else "Musta"
    elif game_over == logic.GameResult.DRAW:
        winner = "Tasapeli"

def handle_click(square):
    global selected, valid_moves

    if square is None:
        return

    piece = logic.board[square.row][square.col]

    # Klikattiin oman puolen nappulaa: valitaan se (tai poistetaan valinta, jos se oli jo valittu)
    if piece != "--" and piece[0] == logic.current_color():
        if selected is not None and (selected.row, selected.col) == (square.row, square.col):
            selected, valid_moves = None, []
        else:
            selected, valid_moves = square, logic.get_valid_moves(square)
        return

    # Klikattiin sallittua kohderuutua: siirretään
    if selected is not None and (square.row, square.col) in valid_moves:
        make_move(selected, square)
    else:
        selected, valid_moves = None, []


def draw_sidebar():
    x = board.BOARD_SIZE + 25

    if game_over == logic.GameResult.CHECKMATE:
        status = f"Peli ohi! Voittaja: {winner}"
    elif game_over == logic.GameResult.DRAW:
        status = "Peli ohi! Tasapeli"
    else:
        side = "Valkoisen" if logic.current_color() == "w" else "Mustan"
        status = f"{(logic.move_count + 1) // 2}. siirto - {side} vuoro"
    board.draw_text(screen, font, status, (x, 25))

    board.draw_text(screen, font, "Valkoinen on syönyt:", (x, 120))
    piece_images.draw_captured(screen, captured_by["w"], (x, 160))

    board.draw_text(screen, font, "Musta on syönyt:", (x, 320))
    piece_images.draw_captured(screen, captured_by["b"], (x, 360))

def draw_promotion_choices():
    global promotion_rects
    promotion_rects = []

    if promotion_pending is None:
        return

    x = board.BOARD_SIZE + 25
    y = 500
    pos = promotion_pending[0]
    color = logic.board[pos.row][pos.col][0]

    board.draw_text(screen, font, "Valitse korotus:", (x, y - 40))

    for i, kind in enumerate(["Q", "R", "B", "N"]):
        rect = pygame.Rect(x + i * (board.SQUARE_SIZE + 10), y,
                           board.SQUARE_SIZE, board.SQUARE_SIZE)
        pygame.draw.rect(screen, (220, 220, 220), rect)
        screen.blit(piece_images.get_image(f"{color}{kind}"), rect)
        promotion_rects.append((rect, kind))

def handle_promotion_click(mouse_pos):
    global promotion_pending, game_over, winner

    for rect, kind in promotion_rects:
        if rect.collidepoint(mouse_pos):
            pos, target = promotion_pending
            promotion_pending = None
            finish_move(pos, target, kind)   # tee siirto ja vaihda vuoro
            return


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_over == logic.GameResult.ONGOING:
            if promotion_pending:
                handle_promotion_click(event.pos)
            else:
                handle_click(square_from_mouse(event.pos))
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            promotion_pending = None
        
        elif event.type == pygame.KEYDOWN and pygame.K_SPACE:
            logic.reset_game()
            reset_game()

    board.draw_board(screen)
    piece_images.draw_pieces(screen, logic.board)
    board.draw_highlights(screen, selected, valid_moves, logic.board)
    draw_sidebar()
    draw_promotion_choices()

    pygame.display.flip()
    timer.tick(FPS)

pygame.quit()
