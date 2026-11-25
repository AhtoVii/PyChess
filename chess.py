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

class Position:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col

def get_position_by_notation(notation):
    return Position(LETTERS.index(notation[0]), (abs(int(notation[1]) - 8)))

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

def can_move(pos: Position, piece_color):
    return board[pos.row][pos.col] == "--" or piece_color != board[pos.row][pos.col][0]

def move_pawn(pawn_moved, piece_color, pos: Position, to_pos: Position):
    if piece_color == "w" and pos.row < to_pos.row:
        return False

    if piece_color == "b" and pos.row > to_pos.row:
        return False

    col_diff = abs(to_pos.col - pos.col)
    row_diff = abs(to_pos.row - pos.row)

    try_capture = col_diff == 1 and row_diff == 1 and piece_color != board[to_pos.row][to_pos.col][0] and board[to_pos.row][to_pos.col] != "--"

    if try_capture:
        return True
    
    if not pawn_moved:
        if col_diff == 0 and row_diff <= 2:
            if board[to_pos.row - 1][to_pos.col] != "--" or board[to_pos.row][to_pos.col] != "--":
                return False
             
            return True
    else:        
        if col_diff == 0 and row_diff <= 1:
            if board[to_pos.row][to_pos.col] != "--":
                return False

            return True

    return False

def move_rook(pos: Position, to_pos: Position):
    if pos.row == to_pos.row:
        col_temp = pos.col
        
        while col_temp != to_pos.col:
            col_temp += 1 if to_pos.col > col_temp else -1

            if board[pos.row][col_temp] != "--" and col_temp != to_pos.col:
                return False
                                
    elif pos.col == to_pos.col:
        row_temp = pos.row

        while row_temp != to_pos.row:
            row_temp += 1 if to_pos.row > row_temp else -1

            if board[row_temp][pos.col] != "--" and row_temp != pos.row:
                return False
            
    else:
        return False

    return True


def move_bishop(pos: Position, to_pos: Position):
    constraint = (pos.row != to_pos.row) and (pos.col != to_pos.col)

    if not constraint:
        return False

    while (constraint):
        pos.row += 1 if to_pos.row > pos.row else -1
        pos.col += 1 if to_pos.col > pos.col else -1

        if (pos.row == to_pos.row) ^ (pos.col == to_pos.col):
            return False

        if board[pos.row][pos.col] != "--" and (pos.row != to_pos.row and pos.col != to_pos.col):
            return False

        if pos.row == to_pos.row and pos.col == to_pos.col:
            break   

    return True

def move_queen(pos: Position, to_pos: Position):
    return move_bishop(pos, to_pos) or move_rook(pos, to_pos)

def move_knight(pos: Position, to_pos: Position):
    row_diff, col_diff = abs(to_pos.row - pos.row), abs(to_pos.col - pos.col)
    valid_diffs = [1, 2]

    return row_diff in valid_diffs and col_diff in valid_diffs and row_diff != col_diff

def move_king(pos: Position, to_pos: Position):
    row_diff, col_diff = abs(to_pos.row - pos.row), abs(to_pos.col - pos.col)
    valid_diffs = [0, 1]

    return row_diff in valid_diffs and col_diff in valid_diffs

def king_in_check(king_pos: Position, pawn_moved, piece_color):
    for (row, col), value in np.ndenumerate(board):
        if value == "--":
            continue

        if board[row][col][0] != piece_color:
            if move_pawn(pawn_moved, piece_color, row, col, king_pos.row, king_pos.col):
                return True
            if move_rook(Position(row, col), king_pos):
                return True
            if move_bishop(Position(row, col), king_pos):
                return True
            if move_knight(Position(row, col), king_pos):
                return True
            if move_queen(Position(row, col), king_pos):
                return True
            if move_king(Position(row, col), king_pos):
                return True    

    return False


turn = Turn.WHITE
move_count = 1

def print_prompt():
    global move_count
    prompt = f"{move_count}. {"Valkoinen->" if turn == Turn.WHITE else "Musta->"}"
    print(prompt, end=" ")

def move_piece(piece, pos: Position, to_pos: Position):
    global turn, move_count

    board[to_pos.row][to_pos.col] = piece
        
    board[pos.row][pos.col] = "--"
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

        pos: Position =  get_position_by_notation(position)

        piece = board[pos.row][pos.col]

        square_to_move = (selected[3], selected[4])

        to_pos: Position = get_position_by_notation(square_to_move)

        king_pos = np.where(board == f"{piece_color}K")

        print(pos.row, pos.col, to_pos.row, to_pos.col)

        if piece_color != piece[0]:
            print(f"{"Valkoisen" if turn == Turn.WHITE else "Mustan"} vuoro")
            continue

        if can_move(to_pos.row, to_pos.col, piece_color):
            piece_type = piece[1]

            if piece_type != "p":
                if king_in_check(Position(king_pos[0][0], king_pos[1][0]), False, piece_color):
                    print("Kuningas on shakissa")
                    continue

            if piece_type == "p":
                starting_square = abs(8 - pos.row)
                pawn_moved = False if starting_square == 2 or starting_square == 7 else True
                if king_in_check(Position(king_pos[0][0], king_pos[1][0]), pawn_moved, piece_color):
                    print("Kuningas on shakissa")
                    continue

                if move_pawn(pawn_moved, piece_color, pos.row, pos.col, to_pos.row, to_pos.col):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "R":
                if move_rook(pos, to_pos):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Torni ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "B":
                if move_bishop(pos, to_pos):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Lähettiläs ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "Q":
                if move_queen(pos, to_pos):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Kuningatar Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "N":
                if move_knight(pos, to_pos):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Ratsu Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "K":
                if move_king(pos, to_pos):
                    move_piece(piece, pos, to_pos)
                    continue
                else:
                    print(f"Kuningas Ei voi siirtyä ruutuun {square_to_move}")
                    continue

        else:
            print(f"Ei voi siirtyä ruutuun {square_to_move}")
            continue

main()