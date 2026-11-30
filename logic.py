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

# Rivin ja sarakkeen luokka
class Position:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col

# Ottaa shakkiruudun esim a1 ja palauttaa sen indeksin 0, 0
def get_position_by_notation(notation):
    return Position(abs(int(notation[1]) - 8), LETTERS.index(notation[0]))

# Piirrä taulu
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

# Tarkistetaan voiko ruutuun siirtyä
def can_move(target: Position, piece_color):
    target = board[target.row][target.col]

    # Onko ruutu tyhjä eli '--' tai onko siinä vastustajan nappula, joka ei ole kuningas
    return target == "--" or (target[0] != piece_color and target[1] != "K")

# Siirrä sotilasta
def move_pawn(pawn_moved, piece_color, pos: Position, target: Position):
    # Jos valkoinen niin liikutaan ylöspäin muuten alaspäin (koska 0 rivi on ylhäällä ja 7 alhaalla niin miinustetaan)
    direction = -1 if piece_color == "w" else 1

    # Paljonko nykyisellä rivillä ja rivillä johon pyritään siirtymään on eroa
    row_diff = target.row - pos.row

    # Tehdään sama kuin riville, mutta muutetaan se positiiviseksi luvuksi
    col_diff = abs(target.col - pos.col)

    # Ruutu johon pyritään
    target = board[target.row][target.col]

    # Yritetään syödä
    if col_diff == 1 and row_diff == direction:
        # Ruutu ei ole tyhjä ja on vastustajan
        return target != "--" and target[0] != piece_color

    # Jos yritetään liikkua eri sarakkeelle, joka on tyhjä
    if col_diff != 0 or target != "--":
        return False

    # Liikutaan yksi ruutu eteenpäin
    if row_diff == direction:
        return True

    # Jos sotilas ei ole vielä liikkunut se voi liikkua kaksi ruutua eteenpäin
    if not pawn_moved and row_diff == 2 * direction:
        intermediate_row = pos.row + direction # Tämä ruutu on se, jonka yli hypätään
        return board[intermediate_row][pos.col] == "--" # Väliruudun täytyy olla tyhjä

    # Jos tänne asti päästiin jotain meni pieleen
    return False

def try_promote(pos: Position):
    piece_color, piece_type = board[pos.row][pos.col][0], board[pos.row][pos.col][1]

    if piece_type != "p":
        return

    if piece_color == "w" and pos.row == 0:
        board[pos.row][pos.col] = "wQ"
    elif piece_color == "b" and pos.row == 7:
        board[pos.row][pos.col] = "bQ"


# Siirrä tornia
def move_rook(pos: Position, target: Position):
    # Jos liikutaan samalla rivillä
    if pos.row == target.row:
        col_temp = pos.col # Tehdään kopio sarakkeesta, jolla käydään ruudut läpi

        # Käydään sarakkeet nykyisestä kohdesarakkeeseen
        while col_temp != target.col:
            col_temp += 1 if target.col > col_temp else -1 # Liikutaanko vasen vai oikea?

            if board[pos.row][col_temp] != "--" and col_temp != target.col: # Jos yritetään siirtyä nappulan yli
                return False

    # Jos liikutaan samalla sarakkeella
    elif pos.col == target.col:
        row_temp = pos.row # Tehdään kopio rivistä, jolla käydään ruudut läpi

        # Käydään rivit nykyisestä kohderiviin
        while row_temp != target.row:
            row_temp += 1 if target.row > row_temp else -1 # Liikutaanko ylös vai alas?

            if board[row_temp][pos.col] != "--" and row_temp != target.row: # Jos yritetään siirtyä nappulan yli
                return False

    # Jos liikutaan sääntöjen vastaisesti
    else:
        return False

    # Kaikki onnistui
    return True


# Siirrä lähettiä
def move_bishop(pos: Position, target: Position):
    # Riviero
    row_diff = target.row - pos.row

    # Sarake-ero
    col_diff = target.col - pos.col

    # Jos ei liikuttu yhtäkään riviä tai jos ei liikuttu: rivi -> sarake -> rivi -> sarake... muodossa
    if row_diff == 0 or abs(row_diff) != abs(col_diff):
        return False

    # Kumpaan suuntaan astutaan (vasen, oikea)
    row_step = 1 if row_diff > 0 else -1

    # Kumpaan suuntaan astutaan (ylös, alas)
    col_step = 1 if col_diff > 0 else -1

    # Väliaikaiset ruudut, joilla käydään nykyisestä ruudusta, kohteruutuun
    temp_row, temp_col = pos.row + row_step, pos.col + col_step

    # Käydään ruudut läpi
    while (temp_row, temp_col) != (target.row, target.col):
        # Jos yritetään astua jonkin ruudun yli
        if board[temp_row][temp_col] != "--":
            return False
        temp_row += row_step
        temp_col += col_step

    # Kaikki onnistui
    return True

# Siirrä kuningatarta
def move_queen(pos: Position, target: Position):
    # Kuningatar toimii yhdistämällä tornin ja lähetin logiikan
    return move_bishop(pos, target) or move_rook(pos, target)

# Siirrä ratsua
def move_knight(pos: Position, target: Position):
    # Rivi- ja sarake-ero
    row_diff, col_diff = abs(target.row - pos.row), abs(target.col - pos.col)
    valid_diffs = [1, 2]

    # Ratsun täytyy liikkua L-muodossa, eli kaksi ruutua tiettyyn suuntaan ja sitten yksi ruutu sivulle
    return row_diff in valid_diffs and col_diff in valid_diffs and row_diff != col_diff

# Siirrä kuningasta
def move_king(pos: Position, target: Position):
    # Rivi- ja sarake-ero
    row_diff, col_diff = abs(target.row - pos.row), abs(target.col - pos.col)
    valid_diffs = [0, 1]

    # Kuningas saa liikkua vain yhden ruudun, mihin tahansa suuntaan (kunhan ei ole shakissa)
    return row_diff in valid_diffs and col_diff in valid_diffs

# Tarkistetaan onko kuningas shakissa
def king_in_check(king_pos: Position, piece_color):
    # Käydään koko taulu läpi
    for (row, col), value in np.ndenumerate(board):
        # Jos ruutu on tyhjä tai oma, niin voidaan se skipata
        if value == "--" or value[0] == piece_color:
            continue

        # Nykyinen sijainti
        pos = Position(row, col)

        # Nappulan tyyppi eli p, R, B...
        piece_type = value[1]

        if piece_type == "p":
            # Jos nappula on sotilas katsotaan voiko se syödä kuninkaan
            direction = -1 if value[0] == "w" else 1
            if king_pos.row == row + direction and abs(king_pos.col - col) == 1:
                return True
        elif piece_type == "R" and move_rook(pos, king_pos):
            return True
        elif piece_type == "B" and move_bishop(pos, king_pos):
            return True
        elif piece_type == "N" and move_knight(pos, king_pos):
            return True
        elif piece_type == "Q" and move_queen(pos, king_pos):
            return True
        elif piece_type == "K" and move_king(pos, king_pos):
            return True

    # Jos tänne päästiin, niin kuningas ei ole shakissa
    return False


# Pidetään koko pelin kirjaa, kumman vuoro on
turn = Turn.WHITE

# Lasketaan siirtomäärä
move_count = 1

# Pelin tulos
match_result = ""

# Tulosta joka siirron jälkeen
def print_prompt():
    global move_count
    prompt = f"{move_count}. {"Valkoinen->" if turn == Turn.WHITE else "Musta->"}"
    print(prompt, end=" ")

# Liikuta nappulaa
def move_piece(piece, pos: Position, target: Position):
    global turn, move_count

    # Asetetaan nappula uuteen ruutuun
    board[target.row][target.col] = piece

    # Vanha ruutu tyhjäksi
    board[pos.row][pos.col] = "--"

    # Korota sotilas kun se saavuttaa vastakkaisen reunan
    try_promote(target)

    # Vuoro vaihtuu
    turn = Turn.BLACK if turn == Turn.WHITE else Turn.WHITE

    # Siirtomäärä kasvaa
    move_count += 1

# Tarkista onko siirto sallittu
def is_legal(piece, pos: Position, target: Position, piece_color):
    # Luodaan kopio taulusta, joka palautetaan kun ollaan testattu siirtämistä
    board_before = board.copy()
    try:
        # Yritetään siirtyä uuteen ruutuun
        board[target.row][target.col] = piece
        board[pos.row][pos.col] = "--"

        # Etsitään kuninkaan sijainti
        if piece[1] == "K":
            king_pos = target
        else:
            king_row, king_col = np.argwhere(board == f"{piece_color}K")[0]
            king_pos = Position(int(king_row), int(king_col))

        # Tarkistetaan onko kuningas shakissa
        if king_in_check(king_pos, piece_color):
            return False
    finally:
        # Palautetaan entinen taulu kaikissa tapauksissa
        board[:] = board_before

    return True

def game_over(piece_color):
    for (row, col), value in np.ndenumerate(board):
        if board[row][col] == "--" or board[row][col][0] != piece_color:
            continue

        pos = Position(row, col)

        for (inner_row, inner_col), inner_value in np.ndenumerate(board):
            if board[inner_row][inner_col] == piece_color:
                continue

            piece_type = board[row][col][1]
            inner_pos = Position(inner_row, inner_col)
            piece = f"{piece_color}{piece_type}"

            if not can_move(inner_pos, piece_color):
                continue

            if piece_type == "p" and move_pawn(False, piece_color, pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False
            elif piece_type == "R" and move_rook(pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False
            elif piece_type == "B" and move_bishop(pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False
            elif piece_type == "N" and move_knight(pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False
            elif piece_type == "Q" and move_queen(pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False
            elif piece_type == "K" and move_king(pos, inner_pos):
                if is_legal(piece, pos, inner_pos, piece_color):
                    return False

    return True



def main():
    while True:
        draw_board()

        piece_color = "w" if turn == Turn.WHITE else "b" 

        if game_over(piece_color):
            
            print(f"Peli ohi! Voittaja: {"Valkoinen" if piece_color == "b" else "Musta"}")
            break

        print_prompt()

        selected = input()

        if len(selected) < 4 or len(selected) > 5:
            print("Syötä siirto muodossa: [p]a2a4")
            continue

        if selected.lower() in EXIT_CODES:
            break

        selected = list(selected)

        # Jos nappulatyyppiä ei ole annettu, oletetaan että kyseessä on sotilas
        if len(selected) == 4:
            selected.insert(0, "p")

        if selected[0] not in ["p", "R", "B", "N", "Q", "K"]:
            print("Nappulatyyppiä ei tunnistettu")
            continue

        if selected[1] not in LETTERS or selected[3] not in LETTERS:
            print("Ruutua ei tunnistettu")
            continue

        if selected[2] not in [str(n) for n in NUMS] or selected[4] not in [str(n) for n in NUMS]:
            print("Ruutua ei tunnistettu")
            continue
        
        position = (selected[1], selected[2])

        pos: Position =  get_position_by_notation(position)

        piece = board[pos.row][pos.col]

        square_to_move = (selected[3], selected[4])

        target: Position = get_position_by_notation(square_to_move)

        if piece_color != piece[0]:
            print(f"{"Valkoisen" if turn == Turn.WHITE else "Mustan"} vuoro")
            continue

        if can_move(target, piece_color):

            piece_type = piece[1]

            if piece_type == "p":
                starting_square = abs(8 - pos.row)
                pawn_moved = False if starting_square == 2 or starting_square == 7 else True

                if move_pawn(pawn_moved, piece_color, pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                    continue
                else:
                    print(f"Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "R":
                if move_rook(pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                    
                else:
                    print(f"Torni ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "B":
                if move_bishop(pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                    
                else:
                    print(f"Lähettiläs ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "Q":
                if move_queen(pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                else:
                    print(f"Kuningatar Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "N":
                if move_knight(pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                else:
                    print(f"Ratsu Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "K":
                if move_king(pos, target):
                    if not is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        move_piece(piece, pos, target)
                else:
                    print(f"Kuningas Ei voi siirtyä ruutuun {square_to_move}")
                    continue

        else:
            print(f"Ei voi siirtyä ruutuun {square_to_move}")
            continue

if __name__ == "__main__":
    main()