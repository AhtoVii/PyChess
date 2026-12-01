from __future__ import annotations

import logic

left_rook_moved = {"w": False, "b": False}
right_rook_moved = {"w": False, "b": False}

# Siirrä tornia
def move_rook(pos: logic.Position, target: logic.Position):
    # Jos liikutaan samalla rivillä
    if pos.row == target.row:
        col_temp = pos.col # Tehdään kopio sarakkeesta, jolla käydään ruudut läpi

        # Käydään sarakkeet nykyisestä kohdesarakkeeseen
        while col_temp != target.col:
            col_temp += 1 if target.col > col_temp else -1 # Liikutaanko vasen vai oikea?

            if logic.board[pos.row][col_temp] != "--" and col_temp != target.col: # Jos yritetään siirtyä nappulan yli
                return False

    # Jos liikutaan samalla sarakkeella
    elif pos.col == target.col:
        row_temp = pos.row # Tehdään kopio rivistä, jolla käydään ruudut läpi

        # Käydään rivit nykyisestä kohderiviin
        while row_temp != target.row:
            row_temp += 1 if target.row > row_temp else -1 # Liikutaanko ylös vai alas?

            if logic.board[row_temp][pos.col] != "--" and row_temp != target.row: # Jos yritetään siirtyä nappulan yli
                return False

    # Jos liikutaan sääntöjen vastaisesti
    else:
        return False

    # Kaikki onnistui
    return True