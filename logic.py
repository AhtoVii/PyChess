from dataclasses import dataclass
from enum import Enum

import numpy as np

import pieces.pawn as pawn
import pieces.rook as rook
import pieces.bishop as bishop
import pieces.king as king
import pieces.queen as queen
import pieces.knight as knight

def initial_board():
    return np.array([
        ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
        ["bp", "bp", "bp", "bp", "bp", "bp", "bp", "bp"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["--", "--", "--", "--", "--", "--", "--", "--"],
        ["wp", "wp", "wp", "wp", "wp", "wp", "wp", "wp"],
        ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"],
    ])


class Turn(Enum):
    WHITE = 0
    BLACK = 1

class GameResult(Enum):
    ONGOING = 1
    CHECKMATE = 2
    DRAW = 3

@dataclass(frozen=True)
class Position:
    row: int
    col: int

# --- Pelitila ---
board = initial_board()
turn = Turn.WHITE
move_count = 1
previous_move = None  # (pos, target), jotta ohestalyönti voidaan tunnistaa

LETTERS = ["a", "b", "c", "d", "e", "f", "g", "h"]
NUMS = list(range(8, 0, -1))

# Liikesäännöt nappulatyypeittäin (sotilas ja linnoitus käsitellään erikseen)
MOVE_RULES = {
    "R": rook.move_rook,
    "B": bishop.move_bishop,
    "Q": queen.move_queen,
    "N": knight.move_knight,
    "K": king.move_king,
}

def reset_game():
    """Palauttaa koko pelitilan alkutilaan (uusi peli)."""
    global turn, move_count, previous_move
    board[:] = initial_board()
    turn = Turn.WHITE
    move_count = 1
    previous_move = None
    for color in ("w", "b"):
        king.king_moved[color] = False
        rook.left_rook_moved[color] = False
        rook.right_rook_moved[color] = False

def current_color():
    return "w" if turn == Turn.WHITE else "b"

# --- Siirtosäännöt ---
def can_move(target: Position, piece_color):
    """Ruutu on tyhjä tai siinä on vastustajan nappula, joka ei ole kuningas."""
    square = board[target.row][target.col]
    return square == "--" or (square[0] != piece_color and square[1] != "K")

def is_en_passant(piece, pos: Position, target: Position):
    """Sotilas siirtyy vinoon tyhjään ruutuun (kutsu ennen siirron tekemistä)."""
    return piece[1] == "p" and pos.col != target.col and board[target.row][target.col] == "--"

def follows_piece_rules(piece, pos: Position, target: Position):
    color, kind = piece[0], piece[1]

    if not can_move(target, color):
        return False

    if kind == "p":
        return pawn.move_pawn(color, pos, target)

    # Linnoitus: kuningas liikkuu kaksi saraketta samalla rivillä
    if kind == "K" and pos.row == target.row and abs(pos.col - target.col) == 2:
        side = {6: "king", 2: "queen"}.get(target.col)
        return pos.col == 4 and side is not None and king.can_castle(color, side)

    return MOVE_RULES[kind](pos, target)

def apply_move(piece, pos: Position, target: Position):
    """Siirtää nappulan laudalla (myös ohestalyönnin poisto). Ei vaihda vuoroa."""
    if is_en_passant(piece, pos, target):
        board[pos.row][target.col] = "--"
    board[target.row][target.col] = piece
    board[pos.row][pos.col] = "--"

def is_legal(piece, pos: Position, target: Position, piece_color):
    """Kokeilee siirtoa ja kertoo, jäisikö oma kuningas shakkiin."""
    board_before = board.copy()
    try:
        apply_move(piece, pos, target)
        king_pos = target if piece[1] == "K" else king.find_king(piece_color)
        return not king.king_in_check(king_pos, piece_color)
    finally:
        board[:] = board_before

def is_valid_move(pos: Position, target: Position):
    piece = board[pos.row][pos.col]
    return follows_piece_rules(piece, pos, target) and is_legal(piece, pos, target, piece[0])

def get_valid_moves(pos: Position):
    return [(row, col)
            for row in range(8)
            for col in range(8)
            if is_valid_move(pos, Position(row, col))]

# --- Siirron suorittaminen ---
def mark_rook_gone(color, row, col):
    """Linnoitusoikeus menetetään, kun kulmatorni liikkuu tai se syödään."""
    if row != (7 if color == "w" else 0):
        return
    if col == 0:
        rook.left_rook_moved[color] = True
    elif col == 7:
        rook.right_rook_moved[color] = True

def move_piece(piece, pos: Position, target: Position, promote_to="Q"):
    global turn, move_count, previous_move

    color, kind = piece[0], piece[1]
    captured = board[target.row][target.col]

    # Päivitetään linnoituslippuja ennen siirtoa
    if kind == "K":
        king.king_moved[color] = True
    elif kind == "R":
        mark_rook_gone(color, pos.row, pos.col)
    if captured[1] == "R":
        mark_rook_gone(captured[0], target.row, target.col)

    apply_move(piece, pos, target)

    # Linnoitus: siirretään torni kuninkaan toiselle puolelle
    if kind == "K" and abs(pos.col - target.col) == 2:
        king_side = target.col == 6
        rook_from = 7 if king_side else 0
        rook_to = 5 if king_side else 3
        board[target.row][rook_to] = board[target.row][rook_from]
        board[target.row][rook_from] = "--"

    if pawn.can_promote(target):
        pawn.promote(target, promote_to)

    previous_move = (pos, target)
    turn = Turn.BLACK if turn == Turn.WHITE else Turn.WHITE
    move_count += 1

# --- Pelin loppu ---
def has_legal_moves(color):
    for (row, col), piece in np.ndenumerate(board):
        if piece[0] == color and get_valid_moves(Position(row, col)):
            return True
    return False

def game_over(color):
    if has_legal_moves(color):
        return GameResult.ONGOING
    if king.king_in_check(king.find_king(color), color):
        return GameResult.CHECKMATE
    return GameResult.DRAW  # Patti