# Shakki

Kahden pelaajan shakkipeli Pythonilla. Peliä pelataan hiirellä pygame-ikkunassa, ja siirtosäännöt on toteutettu itse ilman shakkikirjastoja.

## Ominaisuudet

- Kaikkien nappuloiden liikkeet ja syönti
- Shakin, shakkimatin ja pattitilanteen tunnistus
- Laittomien siirtojen esto (kuningas ei voi jäädä shakkiin)
- Ohestalyönti (en passant)
- Linnoitus (lyhyt ja pitkä)
- Sotilaan korotus: pelaaja valitsee kuningattaren, tornin, lähetin tai ratsun
- Valitun nappulan sallittujen siirtojen korostus
- Sivupalkki, jossa vuoro, siirtonumero ja molempien syömät nappulat

## Vaatimukset

- Python 3.10 tai uudempi
- [pygame](https://www.pygame.org/) tai [pygame-ce](https://pyga.me/) (pygame-ce piirtää SVG-kuvat teräviksi)
- numpy
- requests (nappuloiden kuvat ladataan netistä ensimmäisellä käynnistyksellä)

Asennus:

```bash
pip install pygame numpy requests
```

## Käynnistys

```bash
python main.py
```

Korvaa `main.py` pääohjelmasi tiedostonimellä. Ensimmäisellä käynnistyksellä nappuloiden kuvat ladataan kansioon `chess_assets/`, jonka jälkeen peli toimii myös ilman nettiyhteyttä.

## Pelaaminen

1. Klikkaa oman väriset nappulaa. Sen sallitut siirrot korostuvat (harmaa piste = tyhjä ruutu, punainen rengas = syötävä nappula).
2. Klikkaa korostettua ruutua siirtääksesi nappulan.
3. Klikkaa valittua nappulaa uudelleen perutaksesi valinnan.
4. **Linnoitus:** valitse kuningas ja klikkaa ruutua kaksi saraketta sivulle (g- tai c-linja).
5. **Korotus:** kun sotilas pääsee viimeiselle riville, sivupalkkiin ilmestyy valintaruudut. Klikkaa haluamaasi nappulaa.

Peli päättyy shakkimattiin tai patiin, ja tulos näkyy sivupalkissa.

## Projektin rakenne

```
.
├── main.py            # Pygame-pääohjelma: tapahtumat, valinta, sivupalkki
├── logic.py           # Pelitila ja säännöt: siirrot, laillisuus, matti ja patti
├── board.py           # Laudan, korostusten ja tekstin piirto, koot ja värit
├── piece_images.py    # Nappuloiden kuvien lataus ja piirto
├── urls.py            # Nappuloiden kuvien osoitteet
├── chess_assets/      # Ladatut kuvat (syntyy automaattisesti)
└── pieces/
    ├── pawn.py        # Sotilas, ohestalyönti, korotus
    ├── rook.py        # Torni ja tornin liikkumislaput
    ├── bishop.py      # Lähetti
    ├── knight.py      # Ratsu
    ├── queen.py       # Kuningatar
    └── king.py        # Kuningas, linnoitus, shakin tunnistus
```

## Miten se toimii

- Lauta on 8x8 numpy-taulukko. Nappulat ovat kaksimerkkisiä koodeja: ensimmäinen kirjain on väri (`w` tai `b`) ja toinen tyyppi (`p`, `R`, `N`, `B`, `Q`, `K`). Tyhjä ruutu on `--`.
- Rivi 0 on laudan yläreuna (musta) ja rivi 7 alareuna (valkoinen).
- Siirto hyväksytään kahdessa vaiheessa: `follows_piece_rules` tarkistaa nappulan liikesäännöt ja `is_legal` kokeilee siirtoa laudalla ja varmistaa, ettei oma kuningas jää shakkiin.
- `game_over` käy läpi vuorossa olevan pelaajan kaikki siirrot. Jos laillisia siirtoja ei ole, kyseessä on matti (kuningas shakissa) tai patti.
- Pelitila (`board`, `turn`, `move_count`, `previous_move`) on `logic.py`:n moduulitason muuttujissa. `logic.reset_game()` palauttaa sen alkutilaan.