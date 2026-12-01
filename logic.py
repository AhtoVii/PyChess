import numpy as np
from enum import Enum

import pieces.pawn as pawn
import pieces.rook as rook
import pieces.bishop as bishop
import pieces.king as king
import pieces.queen as queen
import pieces.knight as knight

board = np.array([
    ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
    ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["--", "--", "--", "--", "--", "--", "--", "--"],
    ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
    ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
])

# Liikesäännöt nappulatyypeittäin (sotilas käsitellään erikseen, koska se tarvitsee lisätietoa)
MOVE_RULES = {
    "R": rook.move_rook,
    "B": bishop.move_bishop,
    "Q": queen.move_queen,
    "N": knight.move_knight,
    "K": king.move_king,
}

LETTERS = ["a", "b", "c", "d", "e", "f", "g", "h"]
NUMS = [n for n in range(8, 0, -1)]

previous_move = None  # Tallentaa edellisen siirron, jotta voidaan tarkistaa onko passant mahdollinen

class Turn(Enum):
    WHITE = 0
    BLACK = 1

class GameResult(Enum):
    ONGOING = 1
    CHECKMATE = 2
    DRAW = 3

# Rivin ja sarakkeen luokka
class Position:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col

# Tarkistetaan voiko ruutuun siirtyä
def can_move(target: Position, piece_color):
    target = board[target.row][target.col]

    # Onko ruutu tyhjä eli '--' tai onko siinä vastustajan nappula, joka ei ole kuningas
    return target == "--" or (target[0] != piece_color and target[1] != "K")

def current_color():
    return "w" if turn == Turn.WHITE else "b"

def follows_piece_rules(piece, pos, target):
    color, kind = piece[0], piece[1]

    if not can_move(target, color):
        return False

    if kind == "p":
        return pawn.move_pawn(color, pos, target)

    if kind == "K":
        col_diff = abs(pos.col - target.col)
        if col_diff == 2 and pos.row == target.row:
            side = "king" if target.col == 6 else "queen" if target.col == 2 else "" 
            return king.can_castle(color, side)

    return MOVE_RULES[kind](pos, target)

def is_valid_move(pos, target):
    piece = board[pos.row][pos.col]
    return follows_piece_rules(piece, pos, target) and is_legal(piece, pos, target, piece[0])


def get_valid_moves(pos):
    moves = []
    for row in range(8):
        for col in range(8):
            if is_valid_move(pos, Position(row, col)):
                moves.append((row, col))
    return moves

turn = Turn.WHITE

move_count = 1

# Tulosta joka siirron jälkeen
def print_prompt():
    global move_count
    prompt = f"{move_count}. {"Valkoinen->" if turn == Turn.WHITE else "Musta->"}"
    print(prompt, end=" ")
    
# Liikuta nappulaa
def move_piece(piece, pos: Position, target: Position, promote_to="Q"):
    global turn, move_count, previous_move

    if piece[1] == "p" and pos.col != target.col and board[target.row][target.col] == "--":
        board[pos.row][target.col] = "--"  # Poistetaan syötävä nappula, jos kyseessä on passant

    if piece[1] == "K" and abs(pos.col - target.col) == 2:
        king_side = target.col == 6
        rook_start_col = 7 if king_side else 0
        rook_target_col = 5 if king_side else 3

        rook = board[target.row][rook_start_col]
        
        board[target.row][target.col] = piece
        board[pos.row][pos.col] = "--"

        board[target.row][rook_target_col] = rook
        board[target.row][rook_start_col] = "--"

    if piece[1] == "K":
        king.king_moved[piece[0]] = True
    elif piece[1] == "R" and pos.col == 0:
        rook.left_rook_moved[piece[0]] = True
    elif piece[1] == "R" and pos.col == 7:
        rook.left_rook_moved[piece[7]] = True

    # Asetetaan nappula uuteen ruutuun
    board[target.row][target.col] = piece

    # Vanha ruutu tyhjäksi
    board[pos.row][pos.col] = "--"

    # Korota sotilas kun se saavuttaa vastakkaisen reunan
    if pawn.can_promote(target):
        pawn.promote(target, promote_to)

    # Tallennetaan edellinen siirto
    previous_move = (pos, target)

    turn = Turn.BLACK if turn == Turn.WHITE else Turn.WHITE

    move_count += 1

# Tarkista onko siirto sallittu
def is_legal(piece, pos: Position, target: Position, piece_color):
    # Luodaan kopio taulusta, joka palautetaan kun ollaan testattu siirtämistä
    board_before = board.copy()
    try:
        # Passant
        if piece[1] == "p" and pos.col != target.col and board[target.row][target.col] == "--":
            board[pos.row][target.col] = "--"

        # Yritetään siirtyä uuteen ruutuun
        board[target.row][target.col] = piece
        board[pos.row][pos.col] = "--"

        # Etsitään kuninkaan sijainti
        king_pos = target if piece[1] == "K" else king.find_king(piece_color)

        # Tarkistetaan onko kuningas shakissa
        if king.king_in_check(king_pos, piece_color):
            return False
    finally:
        # Palautetaan entinen taulu kaikissa tapauksissa
        board[:] = board_before

    return True

def game_over(piece_color):
    for (row, col), piece in np.ndenumerate(board):
        if piece[0] != piece_color:
            continue

        pos = Position(row, col)

        for target_row in range(8):
            for target_col in range(8):
                if is_valid_move(pos, Position(target_row, target_col)):
                    return GameResult.ONGOING

    king_pos = king.find_king(piece_color)

    if not king.king_in_check(king_pos, piece_color):
        return GameResult.DRAW  # Pattitilanne

    return GameResult.CHECKMATE