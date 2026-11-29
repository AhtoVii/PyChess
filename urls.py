BASE = "https://raw.githubusercontent.com/lichess-org/lila/master/public/piece/cburnett/"

# Järjestys: mustat ensin, sitten valkoiset. Kummassakin: queen, king, rook, bishop, knight, pawn
image_urls = [BASE + name + ".svg" for name in (
    "bQ", "bK", "bR", "bB", "bN", "bP",
    "wQ", "wK", "wR", "wB", "wN", "wP",
)]