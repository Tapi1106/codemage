"""Filmová hudba příběhových a živlových filmů (zadání zvuk_bossu2.md a rozhodnutí z 31. 12.: „k těm filmům všem jinačí hudbu“).

Každý film má vlastní skladbu z archivu FreePD (CC0, sound/fetch_cc0.py FILM, výřez v sound/recordings/film), kterou nese
od začátku do konce: nic jiného v těchto filmech nezní (žádné efekty, kroky, hlasy ani smích). Předpis je týž Film jako
u bossů (sound/boss_score.py): úseky skladby (Piece) s časem ve filmu a místem ve skladbě, případný střih mezi úseky
(prolnutí xfade), náběhy a jízda hlasitosti. Vrchol skladby má sedět na hlavní okamžik filmu, konec má doznít.

Výsledek: −18 LUFS, špička −2,5 dBTP (sound/mix.py: score → render). META["sound"]["music"] scény se u filmů odsud
nepoužije – předpis ji přebíjí, build.py nic dalšího nepotřebuje.
"""
from __future__ import annotations

from .boss_score import Film, Piece, Result, render as _render

#: Předpisy: id scény → Film (boss="", bez cues a řevu). Časy jsou absolutní (shift 0), podle scén v tools/cinematics/scenes.
def _film(music: str, *pieces: Piece, level_range: float = 10.0) -> Film:
    return Film(boss="", moments={}, shift=0.0, music=music, pieces=pieces, cues=(), level_range=level_range)


FILMS: dict[str, Film] = {
    # Úvod světa (137,5 s): list a kapka 0–6, let vesnicí, most 38, řeka 55, město 64–97, okna radnice 104,2, první okno zhasne
    # 105,1, stoupání 116, mraky 125, logo 127–129. Heroic Adventure: velký začátek 0–35 s, tišší střed, půlvteřinová pauza
    # 99,5 s a vrchol od 100,15 s → padne na první zhasnuté okno; konec filmu ve vrcholu se ztiší za 3,5 s.
    "intro_world": _film("heroic_adventure",
                         Piece(0.0, 98.5, start=0.0, fade_in=1.0, note="velký začátek nad vesnicí, tišší let krajinou do města"),
                         Piece(98.5, 137.5, start=93.55, fade_out=3.5, note="pauza a vrchol na první zhasnuté okno, logo")),
    # Strážce paměti (68,6 s): poražený strážce, dítě, rozloučení; dlaň 57,4, jiskry 62,4. Go On Without Me: tichá elegie,
    # vrchol 119,25 s na dlaň, pak se skladba stáhne (odpočinek).
    "memory_guardian": _film("go_on_without_me",
                             Piece(0.0, 68.6, start=0.85, fade_in=1.5, fade_out=2.5, note="elegie, vrchol na dlaň, ztišení ke konci")),
    # Odraz v tůni (59 s): přízrak 27,6, oba 33, kapka smaže přízrak 36,3, nádech 45,8. Night Vigil od 1,5 s: útlum u přízraku,
    # ticho 34–36,5 (přízrak mizí), úder 44,5 s před nádechem.
    "omen_reflection": _film("night_vigil",
                             Piece(0.0, 59.0, start=1.5, fade_in=0.8, fade_out=2.5, note="noční napětí, ticho při smazání přízraku, úder před nádechem")),
    # Táborák (68,6 s): smích 50,4, přípitek 56,4. Lovely Piano Song od 24,4 s: tichý klavír, vrchol 80 s na přípitek, přirozený konec.
    "campfire_ada": _film("lovely_piano_song",
                          Piece(0.0, 68.6, start=0.4, fade_in=1.2, fade_out=1.0, note="tichý klavír, vrchol na přípitek, dohraje s filmem")),
    # Život se vrací (63 s): prázdná cesta, posel 16,2–19, stráže 21,2, vrata se pohnou 26,7, slunce dětem do tváří 29,2, trh 41,2,
    # život 55. Motions (klavír a smyčce) od 37,5 s: pod prázdnou cestou ztišeno o 8 dB, pauza skladby na pohledu dětí (29) a velký
    # nástup 29,8, vrchol 54,5–62 (trh, život), přirozený konec s filmem.
    "life_returns": _film("motions",
                          Piece(0.0, 29.0, start=0.5, fade_in=1.0, ride=((0.0, -8.0), (16.2, -8.0), (26.7, 0.0)),
                                note="klavír pod prázdnou cestou, plný od vrat, pauza na pohledu dětí"),
                          Piece(29.0, 63.0, start=30.45, fade_out=0.8, note="velký nástup, vrchol na trhu a životě, dohraje s filmem")),
    # Návrat domů (65 s): runa se zrodí 34, lampa vzplane 36,5, „Svítí!“ 38,6, světla se šíří 48,4–59,8. Romantic Inspiration
    # od 84,7 s: roste, vrchol 122,5 s na „Svítí!“, přirozený konec 149,5 s.
    "return_home": _film("romantic_inspiration",
                         Piece(0.0, 65.0, start=0.7, fade_in=1.5, fade_out=1.0, note="roste k lampě, vrchol na „Svítí!“, dohraje s filmem")),
    # Brána 2. dějství (64,6 s): ticho v Jádru, runy 12,3, kniha se zavírá 24,3, světlo 32,6, odhalení kraje 41,4, titul 43,6,
    # strážkyně 53,2. Lonely Mountain od 87,3 s: tiché napětí, růst od 34, vrchol 129,5 s na titul.
    "act2_gate": _film("lonely_mountain",
                       Piece(0.0, 64.6, start=0.3, fade_in=2.0, fade_out=2.0, note="tiché napětí v Jádru, růst, vrchol na nový kraj")),
    # Závěr (88 s): dílo dosedne 18,3, světla se vracejí 27,6, „Svět má nového mága“ 40,6, dítě chytí světlo 42,1, lekce 52,5–75,
    # runy opustí dlaně 81,2. Emotional Blockbuster 2 od 14,95 s: pauza 25,5 a nástup 26,55 na vracející se světla, vrchol 44,
    # od 81,2 tichá koda („předej dál“).
    "ending": _film("emotional_blockbuster_2",
                    Piece(0.0, 88.0, start=0.95, fade_in=1.2, fade_out=2.5, note="pauza a nástup na vracející se světla, vrchol, tichá koda")),
    # Po titulcích (44 s): louka, kniha 10,4, svíčky 17,4, list se otáčí 24,5 / 28,1, „Další stránka je ještě prázdná“ 29,3,
    # kurzor 37,6–42. Shining Stars (hlasy, klavír, orchestr) od 95,7 s: vrchol 10,3 na knihu, ztišení pod otáčením listů,
    # nástup 29,3 na prázdnou stránku, poslední nástup 39,15 na kurzor, přirozený konec.
    "post_credits": _film("shining_stars",
                          Piece(0.0, 44.0, start=0.7, fade_in=1.5, fade_out=1.0, note="jemná noc: vrchol na knihu, ztišení u listů, nástupy na stránku a kurzor")),
    # Živly (asi 22 s): jasný začátek, vrchol na kouzlo, doznění s koncem filmu.
    "element_arcane": _film("magical_transition",                     # runa 1,7, hvězdy 5,3, orloj 14,4–17; vrchol 2,25, plno 11,5–16,5, doznění
                            Piece(0.0, 22.0, start=0.5, fade_in=0.6, fade_out=0.8, note="kouzelný nástup, plno nad orlojem, doznění")),
    "element_fire": _film("action_strike",                            # jiskra 4,4, plamen 9,3, kruh 11,35–12,45, vír do hole 17,15; vrchol 17,9, konec 21
                          Piece(0.0, 21.4, start=0.1, fade_in=0.6, fade_out=0.8, note="úderný tep, vrchol na stažení víru, konec")),
    "element_ice": _film("the_ice_giants",                            # dlaň 5,7, mráz běží 7,2, hroty 11, koruna 13,4–14,3; nástupy 7,65 / 15,05, vrchol 17,9
                         Piece(0.0, 21.6, start=0.6, fade_in=0.8, fade_out=0.8, note="ledové napětí, nástup na korunu, vrchol a konec")),
    "element_lightning": _film("hit_n_smash",                         # blesk 12,05 = vrchol skladby; střih na řetěz 14,4 → konec skladby
                               Piece(0.0, 14.4, start=0.95, fade_in=0.5, note="tep, vrchol na blesk"),
                               Piece(14.4, 21.6, start=23.5, fade_out=0.6, note="řetěz a konec skladby")),
    "element_earth": _film("strength_of_the_titans",                  # menhiry 7,2, drny 10,8, koruna 15,2; těžký tep, poslední úder 19,7, konec 21,7
                           Piece(0.0, 22.0, start=0.8, fade_in=0.8, fade_out=0.8, note="těžký tep, poslední úder a konec")),
    "element_poison": _film("brewing_potions",                        # kapka 7,85, bubliny 13,1–14,8, prasknutí 16,55 = vrchol; doznění
                            Piece(0.0, 21.8, start=1.0, fade_in=0.8, fade_out=0.8, note="bublavý tep, vrchol na prasknutí, doznění")),
    "element_wind": _film("the_range",                                # široký prostor, lesní roh; dohraje s filmem (konec skladby 84 s = 22,0)
                          Piece(0.0, 22.0, start=0.2, fade_in=0.8, fade_out=0.6, note="vzdušný lesní roh, dohraje s filmem")),
    "element_light": _film("painting_room",                           # harfa roste od kapky k východu slunce, vrchol 18,7 na ráno, konec 21,8
                           Piece(0.0, 22.0, start=0.3, fade_in=0.8, fade_out=0.6, note="jemná harfa, roste k ránu, dohraje s filmem")),
    "element_shadow": _film("dark_hallway",                           # stín se vzepře 4,6, tvář 7,8 = vrchol, zatmění 13,8 = nástup, klid 18,4, konec
                            Piece(0.0, 22.0, start=0.7, fade_in=0.8, fade_out=0.8, note="temná chodba, vrchol na tvář, nástup na zatmění, konec")),
}


def render(scene_id: str, duration: float) -> Result:
    """Hudba filmu podle předpisu; zpráva má stejný tvar jako u bossů (build.py ji umí vypsat i zkontrolovat)."""
    result = _render(FILMS[scene_id], duration)
    result.report["film"] = scene_id
    return result
