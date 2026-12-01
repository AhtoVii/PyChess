from __future__ import annotations

import logic

def check_passant(pos: logic.Position, target: logic.Position, piece_color):
    if logic.previous_move is None:
        return False

    prev_pos, prev_target = logic.previous_move
    prev_piece = logic.board[prev_target.row][prev_target.col]

    # Edellisen siirron täytyy olla vastustajan sotilas
    if prev_piece[1] != "p" or prev_piece[0] == piece_color:
        return False

    # Sotilaan täytyy olla liikkunut kaksi ruutua
    if abs(prev_pos.row - prev_target.row) != 2:
        return False

    # Vastustajan sotilaan täytyy olla omalla rivillä, viereisessä sarakkeessa
    if prev_target.row != pos.row or abs(prev_target.col - pos.col) != 1:
        return False

    # Siirrytään eteenpäin vastustajan sotilaan sarakkeeseen
    direction = -1 if piece_color == "w" else 1
    return target.row == pos.row + direction and target.col == prev_target.col

def needs_promotion(piece, target: logic.Position):
    return piece[1] == "p" and target.row == (0 if piece[0] == "w" else 7)

def can_promote(pos: logic.Position):
    piece_color, piece_type = logic.board[pos.row][pos.col][0], logic.board[pos.row][pos.col][1]

    if piece_type != "p":
        return False

    # Jos valkoinen sotilas pääsee yläriville
    if piece_color == "w" and pos.row == 0:
        return True

    # Jos musta pääsee alariville
    elif piece_color == "b" and pos.row == 7:
        return True
    
    return False
    
def promote(pos: logic.Position, promote_to):
    piece_color = logic.board[pos.row][pos.col][0]

    logic.board[pos.row][pos.col] = f"{piece_color}{promote_to}"

# Siirrä sotilasta
def move_pawn(piece_color, pos: logic.Position, target: logic.Position):
    # Jos valkoinen niin liikutaan ylöspäin muuten alaspäin (koska 0 rivi on ylhäällä ja 7 alhaalla niin miinustetaan)
    direction = -1 if piece_color == "w" else 1

    # Paljonko nykyisellä rivillä ja rivillä johon pyritään siirtymään on eroa
    row_diff = target.row - pos.row

    # Tehdään sama kuin riville, mutta muutetaan se positiiviseksi luvuksi
    col_diff = abs(target.col - pos.col)

    # Ruutu johon pyritään
    target_square = logic.board[target.row][target.col]

    # Yritetään syödä normaalisti
    if col_diff == 1 and row_diff == direction:
        # Ruutu ei ole tyhjä ja on vastustajan
        if target_square != "--" and target_square[0] != piece_color:
            return True
        # Tarkistetaan passant
        elif check_passant(pos, target, piece_color):
            return True
        else:
            return False

    # Jos yritetään liikkua eri sarakkeelle, joka on tyhjä
    if col_diff != 0 or target_square != "--":
        return False

    # Liikutaan yksi ruutu eteenpäin
    if row_diff == direction:
        return True

    start_row = 6 if piece_color == "w" else 1
    # Jos sotilas ei ole vielä liikkunut se voi liikkua kaksi ruutua eteenpäin
    if pos.row == start_row and row_diff == 2 * direction:
        intermediate_row = pos.row + direction # Tämä ruutu on se, jonka yli hypätään
        return logic.board[intermediate_row][pos.col] == "--" # Väliruudun täytyy olla tyhjä

    # Jos tänne asti päästiin jotain meni pieleen
    return False