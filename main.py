import pygame

import board
import logic
import pieces

pygame.init()

screen = pygame.display.set_mode((board.WIDTH, board.HEIGHT))
pygame.display.set_caption("Shakki")
font = pygame.font.Font(None, 36)

pieces.load_images()

timer = pygame.time.Clock()
FPS = 60

selected = None                      # Valitun nappulan ruutu (logic.Position) tai None
valid_moves = []                     # Valitun nappulan sallitut kohteet: [(rivi, sarake), ...]
captured_by = {"w": [], "b": []}     # captured_by["w"] = nappulat, jotka valkoinen on syönyt
winner = ""
game_over = logic.GameResult.ONGOING  # Peli on käynnissä, tasapeli tai shakkimatti

# Liikesäännöt nappulatyypeittäin (sotilas käsitellään erikseen, koska se tarvitsee lisätietoa)
MOVE_RULES = {
    "R": logic.move_rook,
    "B": logic.move_bishop,
    "Q": logic.move_queen,
    "N": logic.move_knight,
    "K": logic.move_king,
}

def current_color():
    return "w" if logic.turn == logic.Turn.WHITE else "b"


def follows_piece_rules(piece, pos, target):
    color, kind = piece[0], piece[1]

    if not logic.can_move(target, color):
        return False

    if kind == "p":
        starting_square = abs(8 - pos.row)
        pawn_moved = starting_square not in (2, 7)
        return logic.move_pawn(pawn_moved, color, pos, target)

    return MOVE_RULES[kind](pos, target)


def is_valid_move(pos, target):
    piece = logic.board[pos.row][pos.col]
    return follows_piece_rules(piece, pos, target) and logic.is_legal(piece, pos, target, piece[0])


def get_valid_moves(pos):
    moves = []
    for row in range(8):
        for col in range(8):
            if is_valid_move(pos, logic.Position(row, col)):
                moves.append((row, col))
    return moves


def square_from_mouse(mouse_pos):
    x, y = mouse_pos
    if x >= board.BOARD_SIZE or y >= board.BOARD_SIZE:
        return None
    return logic.Position(y // board.SQUARE_SIZE, x // board.SQUARE_SIZE)


def make_move(pos, target):
    global selected, valid_moves, game_over, winner

    piece = logic.board[pos.row][pos.col]
    taken = logic.board[target.row][target.col]
    if taken != "--":
        captured_by[piece[0]].append(str(taken))

    logic.move_piece(piece, pos, target)  # Tämä vaihtaa myös vuoron

    selected, valid_moves = None, []

    # Vuoro on nyt vaihtunut: jos uudella pelaajalla ei ole siirtoja, peli on ohi
    next_color = current_color()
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
    if piece != "--" and piece[0] == current_color():
        if selected is not None and (selected.row, selected.col) == (square.row, square.col):
            selected, valid_moves = None, []
        else:
            selected, valid_moves = square, get_valid_moves(square)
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
        side = "Valkoisen" if current_color() == "w" else "Mustan"
        status = f"{(logic.move_count + 1) // 2}. siirto - {side} vuoro"
    board.draw_text(screen, font, status, (x, 25))

    board.draw_text(screen, font, "Valkoinen on syönyt:", (x, 120))
    pieces.draw_captured(screen, captured_by["w"], (x, 160))

    board.draw_text(screen, font, "Musta on syönyt:", (x, 320))
    pieces.draw_captured(screen, captured_by["b"], (x, 360))


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and game_over == logic.GameResult.ONGOING:
            handle_click(square_from_mouse(event.pos))

    board.draw_board(screen)
    pieces.draw_pieces(screen, logic.board)
    board.draw_highlights(screen, selected, valid_moves, logic.board)
    draw_sidebar()

    pygame.display.flip()
    timer.tick(FPS)

pygame.quit()
