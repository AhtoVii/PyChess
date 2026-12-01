import logic

EXIT_CODES = ["quit", "exit", "leave", "poistu", "lopeta", "sulje"]
PIECE_TYPES = ["p", "R", "B", "N", "Q", "K"]

def get_position_by_notation(notation):
    return logic.Position(8 - int(notation[1]), logic.LETTERS.index(notation[0]))


def print_prompt():
    name = "Valkoinen" if logic.turn == logic.Turn.WHITE else "Musta"
    print(f"{(logic.move_count + 1) // 2}. {name}->", end=" ")

def draw_board():
    print("   " + "  ".join(logic.LETTERS))
    print("-" * 28)
    for number, row in zip(logic.NUMS, logic.board):
        print(f"{number} | {' '.join(row)} |")
    print("-" * 28)

def parse_move(text):
    if len(text) == 4:
        text = "p" + text
    if len(text) != 5 or text[0] not in PIECE_TYPES:
        return None

    kind, src, dst = text[0], text[1:3], text[3:5]
    for square in (src, dst):
        if square[0] not in logic.LETTERS or square[1] not in str(logic.NUMS):
            return None
    return kind, get_position_by_notation(src), get_position_by_notation(dst)

def main():
    while True:
        draw_board()
        color = logic.current_color()
        side = "Valkoisen" if color == "w" else "Mustan"

        result = logic.game_over(color)
        if result == logic.GameResult.CHECKMATE:
            print("Peli ohi! Voittaja:", "Valkoinen" if color == "b" else "Musta")
            break
        if result == logic.GameResult.DRAW:
            print("Peli ohi! Tasapeli")
            break

        print_prompt()
        text = input().strip()

        if text.lower() in EXIT_CODES:
            break

        parsed = parse_move(text)
        if parsed is None:
            print("Syötä siirto muodossa: [p]a2a4")
            continue

        kind, pos, target = parsed
        piece = logic.board[pos.row][pos.col]

        if piece == "--" or piece[0] != color:
            print(f"{side} vuoro, valitse oma nappulasi")
            continue
        if piece[1] != kind:
            print("Ruudussa ei ole kyseistä nappulaa")
            continue
        if not logic.follows_piece_rules(piece, pos, target):
            print("Siirto ei ole sallittu")
            continue
        if not logic.is_legal(piece, pos, target, color):
            print("Kuningas jäisi shakkiin")
            continue

        logic.move_piece(piece, pos, target)

if __name__ == "__main__":
    main()