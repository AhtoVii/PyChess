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

def can_move(m_row, m_col, piece_color):
    return board[m_row][m_col] == "--" or piece_color != board[m_row][m_col][0]

def move_pawn(pawn_moved, piece_color, row, col, m_row, m_col):
    if piece_color == "w" and row < m_row:
        return False

    if piece_color == "b" and row > m_row:
        return False

    col_diff = abs(m_col - col)
    row_diff = abs(m_row - row)

    try_capture = col_diff == 1 and row_diff == 1 and piece_color != board[m_row][m_col][0] and board[m_row][m_col] != "--"

    if try_capture:
        return True
    
    if not pawn_moved:
        if col_diff == 0 and row_diff <= 2:
            if board[m_row - 1][m_col] != "--" or board[m_row][m_col] != "--":
                return False
             
            return True
    else:        
        if col_diff == 0 and row_diff <= 1:
            if board[m_row][m_col] != "--":
                return False

            return True

    return False

def move_rook(row, col, m_row, m_col):
    if row == m_row:
        col_temp = col
        
        while col_temp != m_col:
            col_temp += 1 if m_col > col_temp else -1

            if board[row][col_temp] != "--" and col_temp != m_col:
                return False
                                
    elif col == m_col:
        row_temp = row

        while row_temp != m_row:
            row_temp += 1 if m_row > row_temp else -1

            if board[row_temp][col] != "--" and row_temp != m_row:
                return False
            
    else:
        return False

    return True


def move_bishop(row, col, m_row, m_col):
    constraint = (row != m_row) and (col != m_col)

    if not constraint:
        return False

    while (constraint):
        row += 1 if m_row > row else -1
        col += 1 if m_col > col else -1

        if (row == m_row) ^ (col == m_col):
            return False

        if board[row][col] != "--" and (row != m_row and col != m_col):
            return False

        if row == m_row and col == m_col:
            break   

    return True

def move_queen(row, col, m_row, m_col):
    return move_bishop(row, col, m_row, m_col) or move_rook(row, col, m_row, m_col)

def move_knight(row, col, m_row, m_col):
    row_diff, col_diff  = abs(m_row - row), abs(m_col - col)
    valid_diffs = [1, 2]

    return row_diff in valid_diffs and col_diff in valid_diffs and row_diff != col_diff

def move_king(row, col, m_row, m_col):
    row_diff, col_diff = abs(m_row - row), abs(m_col - col)
    valid_diffs = [0, 1]

    return row_diff in valid_diffs and col_diff in valid_diffs


turn = Turn.WHITE
move_count = 1

def print_prompt():
    global move_count
    prompt = f"{move_count}. {"Valkoinen->" if turn == Turn.WHITE else "Musta->"}"
    print(prompt, end=" ")

def move_piece(piece, row, col, m_row, m_col):
    global turn, move_count

    board[m_row][m_col] = piece
        
    board[row][col] = "--"
    turn = Turn.BLACK if turn == Turn.WHITE else Turn.WHITE
    
    move_count += 1

def main():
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
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "R":
                if move_rook(row, col, m_row, m_col):
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Torni ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "B":
                if move_bishop(row, col, m_row, m_col):
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Lähettiläs ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "Q":
                if move_queen(row, col, m_row, m_col):
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Kuningatar Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "N":
                if move_knight(row, col, m_row, m_col):
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Ratsu Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "K":
                if move_king(row, col, m_row, m_col):
                    move_piece(piece, row, col, m_row, m_col)
                    continue
                else:
                    print(f"Kuningas Ei voi siirtyä ruutuun {square_to_move}")
                    continue

        else:
            print(f"Ei voi siirtyä ruutuun {square_to_move}")
            continue

main()