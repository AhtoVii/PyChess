import logic

# Piirrä taulu
def draw_board():
    print("  ", end="")
    for letter in logic.LETTERS:
        print("  " + letter, end="")
    print()

    for letter in logic.LETTERS:
        print("---", end="")
    print("-----")

    for i, row in enumerate(logic.board):

        print(logic.NUMS[i], end= " ")
        print("|", end=" ")
        for col in row:
            print(col, end=" ")

        print("|", end="")
        print()

    for letter in logic.LETTERS:
        print("---", end="")
    print("-----")

def main():
    while True:
        draw_board()

        piece_color = "w" if logic.turn == logic.Turn.WHITE else "b" 

        if logic.game_over(piece_color) == logic.GameResult.CHECKMATE:
            
            print(f"Peli ohi! Voittaja: {"Valkoinen" if piece_color == "b" else "Musta"}")
            break
        elif logic.game_over(piece_color) == logic.GameResult.DRAW:
            print("Peli ohi! Tasapeli")
            break

        logic.print_prompt()

        selected = input()

        if len(selected) < 4 or len(selected) > 5:
            print("Syötä siirto muodossa: [p]a2a4")
            continue

        if selected.lower() in logic.EXIT_CODES:
            break

        selected = list(selected)

        # Jos nappulatyyppiä ei ole annettu, oletetaan että kyseessä on sotilas
        if len(selected) == 4:
            selected.insert(0, "p")

        if selected[0] not in ["p", "R", "B", "N", "Q", "K"]:
            print("Nappulatyyppiä ei tunnistettu")
            continue

        if selected[1] not in logic.LETTERS or selected[3] not in logic.LETTERS:
            print("Ruutua ei tunnistettu")
            continue

        if selected[2] not in [str(n) for n in logic.NUMS] or selected[4] not in [str(n) for n in logic.NUMS]:
            print("Ruutua ei tunnistettu")
            continue
        
        position = (selected[1], selected[2])

        pos: logic.Position =  logic.get_position_by_notation(position)

        piece = logic.board[pos.row][pos.col]

        square_to_move = (selected[3], selected[4])

        target: logic.Position = logic.get_position_by_notation(square_to_move)

        if piece_color != piece[0]:
            print(f"{"Valkoisen" if logic.turn == logic.Turn.WHITE else "Mustan"} vuoro")
            continue

        if logic.can_move(target, piece_color):

            piece_type = piece[1]

            if piece_type == "p":
                starting_square = abs(8 - pos.row)
                pawn_moved = False if starting_square == 2 or starting_square == 7 else True

                if logic.move_pawn(pawn_moved, piece_color, pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                    continue
                else:
                    print(f"Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "R":
                if logic.move_rook(pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                    
                else:
                    print(f"Torni ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "B":
                if logic.move_bishop(pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                    
                else:
                    print(f"Lähettiläs ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "Q":
                if logic.move_queen(pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                else:
                    print(f"Kuningatar Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "N":
                if logic.move_knight(pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                else:
                    print(f"Ratsu Ei voi siirtyä ruutuun {square_to_move}")
                    continue

            elif piece_type == "K":
                if logic.move_king(pos, target):
                    if not logic.is_legal(piece, pos, target, piece_color):
                        print("Kuningas on shakissa")
                        continue
                    else:
                        logic.move_piece(piece, pos, target)
                else:
                    print(f"Kuningas Ei voi siirtyä ruutuun {square_to_move}")
                    continue

        else:
            print(f"Ei voi siirtyä ruutuun {square_to_move}")
            continue

if __name__ == "__main__":
    main()