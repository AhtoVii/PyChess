import os

import pygame
import requests

import urls
from board import SQUARE_SIZE

# --- Vakiot ---
PIECE_NAMES = ['queen', 'king', 'rook', 'bishop', 'knight', 'pawn']
COLORS = ['black', 'white']       # Samassa järjestyksessä kuin urls.image_urls (mustat ensin)
BG_TOLERANCE = 50                 # Kuinka lähellä taustaväriä oleva pikseli poistetaan (0-255)

PIECE_SIZE = (100, 100)           # Tavallisen nappulan koko
PAWN_SIZE = (100, 100)            # Sotilaan koko
SIDEBAR_SIZE = (45, 45)           # Sivupalkin pienoiskuvan koko
ASSET_DIR = "chess_assets"

# Kuvan siirtymä ruudun sisällä, jotta nappula on keskellä
OFFSETS = {}
DEFAULT_OFFSET = (0, 0)

# Logiikan nappulakoodit (esim. "wK", "bp") -> kuvien nimet
COLOR_NAMES = {'w': 'white', 'b': 'black'}
TYPE_NAMES = {'R': 'rook', 'N': 'knight', 'B': 'bishop', 'Q': 'queen', 'K': 'king', 'p': 'pawn'}

# images[(väri, nimi)] = (lautakuva, sivupalkin kuva). Täytetään load_images():lla
images = {}


# --- Kuvien lataus ---
def download_image(url):
    """Lataa kuvan kansioon, jos sitä ei ole vielä, ja palauttaa tiedostopolun."""
    os.makedirs(ASSET_DIR, exist_ok=True)
    path = os.path.join(ASSET_DIR, url.split("/")[-1])

    if not os.path.exists(path):
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        with open(path, "wb") as f:
            f.write(response.content)
    return path


def load_svg(path, size):
    """Lataa SVG-kuvan annettuun kokoon.

    pygame-ce:ssä kuva piirretään suoraan oikeaan kokoon (terävä).
    Alkuperäisessä pygamessa kuva ladataan SVG:n omassa koossa ja skaalataan (voi näyttää pehmeältä).
    """
    if hasattr(pygame.image, "load_sized_svg"):
        return pygame.image.load_sized_svg(path, size)
    return pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), size)


def load_piece(url, size):
    """Palauttaa (lautakuva, sivupalkin kuva) annetusta osoitteesta."""
    path = download_image(url)

    # SVG-kuvat ovat valmiiksi läpinäkyviä, joten niille ei tarvita taustan poistoa
    if path.lower().endswith(".svg"):
        return load_svg(path, size), load_svg(path, SIDEBAR_SIZE)

    img = pygame.image.load(path).convert_alpha()

    # Poistetaan tausta: kaikki pikselit, jotka ovat lähellä vasemman yläkulman väriä, tehdään läpinäkyviksi
    background = img.get_at((0, 0))
    tolerance = (BG_TOLERANCE, BG_TOLERANCE, BG_TOLERANCE, 255)
    mask = pygame.mask.from_threshold(img, background, tolerance)
    mask.invert()  # Nyt maski kattaa nappulan eikä taustaa
    img = mask.to_surface(setsurface=img, unsetcolor=(0, 0, 0, 0))

    return pygame.transform.smoothscale(img, size), pygame.transform.smoothscale(img, SIDEBAR_SIZE)


def load_images():
    """Lataa kaikki nappuloiden kuvat. Kutsu kerran pygame.init():n jälkeen."""
    keys = [(color, name) for color in COLORS for name in PIECE_NAMES]
    for (color, name), url in zip(keys, urls.image_urls):
        size = PAWN_SIZE if name == 'pawn' else PIECE_SIZE
        images[(color, name)] = load_piece(url, size)


def image_key(piece):
    """Muuttaa logiikan nappulakoodin (esim. 'wK') avaimeksi (väri, nimi)."""
    return COLOR_NAMES[piece[0]], TYPE_NAMES[piece[1]]


# --- Piirtäminen ---
def draw_pieces(screen, grid):
    """Piirtää kaikki nappulat logiikan pelilaudalta (grid[rivi][sarake], '--' = tyhjä)."""
    for row in range(8):
        for col in range(8):
            piece = grid[row][col]
            if piece == "--":
                continue

            color, name = image_key(piece)
            offset_x, offset_y = OFFSETS.get(name, DEFAULT_OFFSET)
            screen.blit(images[(color, name)][0],
                        (col * SQUARE_SIZE + offset_x, row * SQUARE_SIZE + offset_y))


def draw_captured(screen, captured_pieces, position, per_row=8):
    """Piirtää syödyt nappulat pieninä kuvina riveihin."""
    x0, y0 = position
    gap = 5
    for i, piece in enumerate(captured_pieces):
        x = x0 + (i % per_row) * (SIDEBAR_SIZE[0] + gap)
        y = y0 + (i // per_row) * (SIDEBAR_SIZE[1] + gap)
        screen.blit(images[image_key(piece)][1], (x, y))