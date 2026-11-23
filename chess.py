import numpy as np
from enum import Enum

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


LETTERS = ["a", "b", "c", "d", "e", "f", "g", "h"]
NUMS = [n for n in range(8, 0, -1)]
EXIT_CODES = ["quit", "exit", "leave", "poistu", "lopeta", "sulje"]

class Turn(Enum):
    WHITE = 0
    BLACK = 1

def get_position_by_notation(notation):
    return (LETTERS.index(notation[0]), (abs(int(notation[1]) - 8)))

def draw_board():

    print("  ", end="")
    for letter in LETTERS:
        print("  " + letter, end="")
    print()

    for letter in LETTERS:
        print("---", end="")
    print("-----")

    for i, row in enumerate(board):

        print(NUMS[i], end= " ")
        print("|", end=" ")
        for col in row:
            print(col, end=" ")

        print("|", end="")
        print()

    for letter in LETTERS:
        print("---", end="")
    print("-----")

def print_prompt():
    prompt = "Valkoinen->" if turn == Turn.WHITE else "Musta->"
    print(prompt, end=" ")

def can_move(m_row, m_col, piece_color):
    return board[m_row][m_col] == "--" or piece_color != board[m_row][m_col][0]

def move_pawn(pawn_moved, piece_color, row, col, m_row, m_col):
    if not pawn_moved:
        print("1")
        if abs(m_row - row) < 3 and col == m_col:
            return True
    else:
        print("2")
        if abs(m_row - row) < 2:
            if (col != m_col):
                square_to_step = board[m_row][m_col] 
                if square_to_step[0] != piece_color and square_to_step != "--": 
                    return True
            else:
                return True

    return False

def move_rook(piece_color, row, col, m_row, m_col):
    row_temp = row

    if col == m_col:
        while abs(row_temp - m_row) > 0:
            # JATKA TÄSTÄ
            row_temp -= 1


turn = Turn.WHITE

def move_piece(row, col, m_row, m_col):
    global turn
    board[m_row][m_col] = piece
        
    board[row][col] = "--"
    turn = Turn.BLACK if turn == Turn.WHITE else Turn.WHITE

while True:
    draw_board()
    print_prompt()

    selected = input()

    if selected.lower() in EXIT_CODES:
        break

    piece_color = "w" if turn == Turn.WHITE else "b" 

    selected = list(selected)

    if len(selected) == 4:
        selected.insert(0, "p")

    matches = np.argwhere(board == f"{piece_color}{selected[0]}")

    position = (selected[1], selected[2])

    col, row =  get_position_by_notation(position)

    piece = board[row][col]

    square_to_move = (selected[3], selected[4])

    m_col, m_row = get_position_by_notation(square_to_move)

    if piece_color != piece[0]:
        print(f"{"Valkoisen" if turn == Turn.WHITE else "Mustan"} vuoro")
        continue

    if can_move(m_row, m_col, piece_color):
        piece_type = piece[1]

        if piece_type == "p":
            starting_square = abs(8 - row)
            pawn_moved = False if starting_square == 2 or starting_square == 7 else True
            if move_pawn(pawn_moved, piece_color, row, col, m_row, m_col):
                move_piece(row, col, m_row, m_col)
                continue
            else:
                print(f"Ei voi siirtyä ruutuun {square_to_move}")
                continue

        move_piece(row, col, m_row, m_col)