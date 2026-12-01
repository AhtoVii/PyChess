from __future__ import annotations

import logic

# Siirrä ratsua
def move_knight(pos: logic.Position, target: logic.Position):
    # Rivi- ja sarake-ero
    row_diff, col_diff = abs(target.row - pos.row), abs(target.col - pos.col)
    valid_diffs = [1, 2]

    # Ratsun täytyy liikkua L-muodossa, eli kaksi ruutua tiettyyn suuntaan ja sitten yksi ruutu sivulle
    return row_diff in valid_diffs and col_diff in valid_diffs and row_diff != col_diff

