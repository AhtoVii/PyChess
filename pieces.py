import os
import pygame
import requests
import urls

BACK_ROW = ['rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook']
PIECE_NAMES = ['queen', 'king', 'rook', 'bishop', 'knight', 'pawn']

# Asetetaan pelin aloituspaikat
def starting_position(back_y, pawn_y):
    pieces = BACK_ROW + ['pawn'] * 8 # Luodaan lista, jossa on takarivin nappulat ja 8 sotilasta

    # Luodaan lista, jossa on nappuloiden sijainnit
    locations = [(x, back_y) for x in range(8)] + [(x, pawn_y) for x in range(8)]
    return pieces, locations

white_pieces, white_locations = starting_position(0, 1)
black_pieces, black_locations = starting_position(7, 6)

captured_pieces_white, captured_pieces_black = [], []

turn_step = 0 # 0 = valkoinen valitsee nappulan, 1 = valkoinen valitsee kohteen, 2 = musta valitsee nappulan, 3 = musta valitsee kohteen
selection = 100 # Nappulan indeksi, jota ollaan valitsemassa
valid_moves =  [] # Lista, johon tallennetaan nappulan mahdolliset siirrot

counter, winner, game_over = 0, '', False # Laskuri, voittaja ja pelin tila

# Ladataan nappuloiden kuvat ja skaalataan ne sopivaan kokoon
def load_piece(url, size):
    os.makedirs("chess_assets", exist_ok=True) # Luodaan kansio, johon kuvat tallennetaan, jos sitä ei ole olemassa
    filename = os.path.join("chess_assets", url.split("/")[-1]) # Luodaan tiedostonimi, johon kuva tallennetaan

    if not os.path.exists(filename): # Jos kuvaa ei ole olemassa, ladataan se
        with open(filename, "wb") as f: # Avataan tiedosto kirjoitustilassa ja kirjoitetaan siihen kuvan sisältö
            f.write(requests.get(url).content)

    img = pygame.image.load(filename) # Ladataan kuva Pygameen
    img.set_colorkey(img.get_at((0, 0))) # Asetetaan kuvan läpinäkyvä väri (ensimmäinen pikseli)
    return pygame.transform.scale(img, size), pygame.transform.scale(img, (45, 45)) # Palautetaan skaalattu kuva ja pienennetty versio, jota käytetään sivupalkissa


images = {}

# Ladataan kuvat kaikille nappuloille
for i, (color, name) in enumerate((c, n) for c in ('white', 'black') for n in PIECE_NAMES):
    size = (75, 75) if name == 'pawn' else (100, 100) # Asetetaan nappulan koko (sotilas on pienempi kuin muut nappulat)
    images[(color, name)] = load_piece(urls.image_urls[i], size) # Tallennetaan kuvat sanakirjaan, jossa avaimena on (väri, nimi) ja arvona on tuple, jossa on skaalattu kuva ja pienennetty versio

# Piirretään nappulat pelilaudalle ja sivupalkkiin
def draw_side(screen, color, pieces, locations, active, highlight):
    for i, (name, (x, y)) in enumerate(zip(pieces, locations)): # Käydään läpi nappulat ja niiden sijainnit

        offset = (16, 24) if name == 'pawn' else (2, 2) # Asetetaan nappulan kuvan offset, jotta se on keskitetty ruutuun
        screen.blit(images[(color, name)][0], (x * 100 + offset[0], y * 100 + offset[1])) # Piirretään nappula pelilaudalle
        if active and selection == i: # Jos nappula on aktiivinen ja valittu, piirretään sen ympärille korostus
            pygame.draw.rect(screen, highlight, [x * 100 + 1, y * 100 + 1, 100, 100], 2) # Piirretään korostus ruudun ympärille

# Piirretään nappulat pelilaudalle
def draw_pieces(screen):
    draw_side(screen, 'white', white_pieces, white_locations, turn_step < 2, 'red')
    draw_side(screen, 'black', black_pieces, black_locations, turn_step >= 2, 'blue')