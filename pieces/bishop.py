from __future__ import annotations

import logic

# Siirrä lähettiä
def move_bishop(pos: logic.Position, target: logic.Position):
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
        if logic.board[temp_row][temp_col] != "--":
            return False
        temp_row += row_step
        temp_col += col_step

    # Kaikki onnistui
    return True
