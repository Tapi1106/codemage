> Stav 2026-12-15: S1–S5 hotovo v základu (D-224–D-226). Přechod mezi kraji je výměna dat regionu se zachovaným terénem, ne zcela plynulý (viz D-226).

# Jeden velký svět (D-223 a dál) – plán

Zadavatel (15. 12. 2026): celá hra jako **jedna velká mapa**, ne jednotlivé mapy. Království musí být obří
a epická (hradby, domy, hrad), každé jiné layoutem i stylem. Vesnice mají propracované cesty, lesy a pole.
Mapa je větší, kolem je obří scenérie a z cest je hezký výhled.

Odpovědi na otázky:
- **Rozsah:** celá hra, tedy všech 17 regionů 1. i 2. dějství.
- **Bossové:** arény zůstávají jako samostatné scény s cinematicem. Brána do arény stojí ve světě.
- **Postup:** svět je vidět celý, ale cestu do dalšího regionu hlídá stráž. Pustí hráče dál až po poražení Strážce předchozího regionu.

## Architektura
- **Data světa** (`tools/maps/world.py`):
  - `game/data/maps/world.txt` je jedna textová mapa složená z map regionů. Každý region je vložený beze změny na svůj počátek (origin).
  - `world.heights` drží výšky celého světa. Regiony mají svoje výšky z `tools/heights_dump.gd`, mezi nimi je generovaná krajina.
  - `world.json` popisuje sektory: jméno, scénu, origin, velikost, číslo regionu, hudbu, osvětlení, portály do arén a stráže na cestách.
- **Streamování** (`GridWorld`): data celé mapy jsou v paměti. Terén, objekty a kolize se staví po blocích 32 × 32 kolem hráče.
- **Herní scéna** `scenes/main/world.tscn` (Game ve „světovém režimu"):
  - Region, hudba, osvětlení a mlha se řídí sektorem pod hráčem a plynule se prolínají.
  - Nepřátelé daleko od hráče spí.
- **Uložené hry:** pozice v původní regionální scéně se převede na `origin + pozice`. Návrat z arény přistane u brány arény ve světě.
- **Výhledy:** hrubý model terénu celého světa (LOD) a vzdálené dominanty (hrady, katedrály, hory) jsou vidět i za hranicí stavěných bloků.
- **Regionální scény** zůstávají kvůli testům a arénám. Nová hra a menu vedou do světa.

## Etapy
1. **S1** Složení světa v Pythonu: rozmístění regionů, krajina mezi nimi, obří království (`tools/maps/kingdoms.py`) a stráže.
2. **S2** Streamování `GridWorld` po blocích.
3. **S3** Světový režim `Game`: sektory, dynamický region, hudba a světlo, portály arén, stráže, spánek nepřátel, převod uložených her, regionální prvky (terénní úkoly, dobrodružství…) po sektorech.
4. **S4** Vzdálený výhled: LOD terénu a dominanty.
5. **S5** Menu, nová hra, mapa světa a obelisky.
6. **S6** Testy, výkon, dokumentace, push.

## Stav
- Hotovo:
  - modely království (`tools/art/kingdom_models.py`),
  - generátor království (`tools/maps/kingdoms.py`, zatím pro samostatné mapy),
  - podpora `.heights` a dávkové kreslení architektury v `GridWorld`.
