import logic
import numpy as np

# Siirrä kuningasta
def move_king(pos: logic.Position, target: logic.Position):
    # Rivi- ja sarake-ero
    row_diff, col_diff = abs(target.row - pos.row), abs(target.col - pos.col)
    valid_diffs = [0, 1]

    # Kuningas saa liikkua vain yhden ruudun, mihin tahansa suuntaan (kunhan ei ole shakissa)
    return row_diff in valid_diffs and col_diff in valid_diffs

def find_king(piece_color):
    row, col = np.argwhere(logic.board == f"{piece_color}K")[0]
    return logic.Position(int(row), int(col))


# Tarkistetaan onko kuningas shakissa
def king_in_check(king_pos: logic.Position, piece_color):
    for (row, col), value in np.ndenumerate(logic.board):
        # Jos ruutu on tyhjä tai oma, niin voidaan se skipata
        if value[0] in (piece_color, "-"):
            continue

        pos = logic.Position(row, col)
        piece_type = value[1]

        if piece_type == "p":
            direction = -1 if value[0] == "w" else 1
            if king_pos.row == row + direction and abs(king_pos.col - col) == 1:
                return True
        elif logic.MOVE_RULES[piece_type](pos, king_pos):
            return True

    return False