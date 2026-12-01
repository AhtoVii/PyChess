from __future__ import annotations

import logic
from pieces import bishop, rook

# Siirrä kuningatarta
def move_queen(pos: logic.Position, target: logic.Position):
    # Kuningatar toimii yhdistämällä tornin ja lähetin logiikan
    return bishop.move_bishop(pos, target) or rook.move_rook(pos, target)

