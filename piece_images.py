import os

import pygame
import requests

import urls
from board import SQUARE_SIZE

# --- Vakiot ---
PIECE_NAMES = ['queen', 'king', 'rook', 'bishop', 'knight', 'pawn']
COLORS = ['black', 'white']       # Samassa järjestyksessä kuin urls.image_urls (mustat ensin)
BG_TOLERANCE = 50                 # Kuinka lähellä taustaväriä oleva pikseli poistetaan (0-255)

PIECE_SIZE = (100, 100)           # Nappulan koko laudalla
SIDEBAR_SIZE = (45, 45)           # Sivupalkin pienoiskuvan koko
ASSET_DIR = "chess_assets"

# Kuvan siirtymä ruudun sisällä, jotta nappula on keskellä: {"pawn": (x, y), ...}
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
    """Lataa SVG-kuvan annettuun kokoon (pygame-ce piirtää suoraan teräväksi)."""
    if hasattr(pygame.image, "load_sized_svg"):
        return pygame.image.load_sized_svg(path, size)
    return pygame.transform.smoothscale(pygame.image.load(path).convert_alpha(), size)


def remove_background(img):
    """Tekee vasemman yläkulman värin kaltaiset pikselit läpinäkyviksi."""
    background = img.get_at((0, 0))
    tolerance = (BG_TOLERANCE, BG_TOLERANCE, BG_TOLERANCE, 255)
    mask = pygame.mask.from_threshold(img, background, tolerance)
    mask.invert()  # Maski kattaa nyt nappulan eikä taustaa
    return mask.to_surface(setsurface=img, unsetcolor=(0, 0, 0, 0))


def load_piece(url):
    """Palauttaa (lautakuva, sivupalkin kuva) annetusta osoitteesta."""
    path = download_image(url)

    # SVG-kuvat ovat valmiiksi läpinäkyviä, joten taustan poistoa ei tarvita
    if path.lower().endswith(".svg"):
        return load_svg(path, PIECE_SIZE), load_svg(path, SIDEBAR_SIZE)

    img = remove_background(pygame.image.load(path).convert_alpha())
    return (pygame.transform.smoothscale(img, PIECE_SIZE),
            pygame.transform.smoothscale(img, SIDEBAR_SIZE))


def load_images():
    """Lataa kaikki nappuloiden kuvat. Kutsu kerran pygame.init():n jälkeen."""
    keys = [(color, name) for color in COLORS for name in PIECE_NAMES]
    for key, url in zip(keys, urls.image_urls):
        images[key] = load_piece(url)


# --- Haku ---
def image_key(piece):
    """Muuttaa logiikan nappulakoodin (esim. 'wK') avaimeksi (väri, nimi)."""
    return COLOR_NAMES[piece[0]], TYPE_NAMES[piece[1]]


def get_image(piece, small=False):
    """Palauttaa nappulan kuvan koodilla (esim. 'wQ'). small=True antaa sivupalkin kuvan."""
    return images[image_key(piece)][1 if small else 0]


# --- Piirtäminen ---
def draw_pieces(screen, grid):
    """Piirtää kaikki nappulat logiikan pelilaudalta (grid[rivi][sarake], '--' = tyhjä)."""
    for row in range(8):
        for col in range(8):
            piece = grid[row][col]
            if piece == "--":
                continue

            offset_x, offset_y = OFFSETS.get(image_key(piece)[1], DEFAULT_OFFSET)
            screen.blit(get_image(piece),
                        (col * SQUARE_SIZE + offset_x, row * SQUARE_SIZE + offset_y))


def draw_captured(screen, captured_pieces, position, per_row=8):
    """Piirtää syödyt nappulat pieninä kuvina riveihin."""
    x0, y0 = position
    gap = 5
    for i, piece in enumerate(captured_pieces):
        x = x0 + (i % per_row) * (SIDEBAR_SIZE[0] + gap)
        y = y0 + (i // per_row) * (SIDEBAR_SIZE[1] + gap)
        screen.blit(get_image(piece, small=True), (x, y))