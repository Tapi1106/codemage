"""Volné nahrávky (jen CC0) pro zvuk filmů před bossy: stažení, ověření licence a výřezy do recordings/.

  py -3.12 -m sound.fetch_cc0 prepare                (z tools/cinematics) – stáhne a vyřízne všechno z tabulek FX, VOICE a FILM
  py -3.12 -m sound.fetch_cc0 freesound <složka> 123456 234567 …   – jen stáhne náhledy daných zvuků (průzkum)

Freesound: bere se veřejný náhled ve vysoké kvalitě (bez přihlášení); licence se čte ze stránky zvuku a jiná než CC0 se nestáhne.
FreePD (stránka zavřená, hudba CC0): soubory z kopie na archive.org (archive.org/details/freepd); licence ověřena na archivované stránce
FreePD (web.archive.org, „Creative Commons 0“ a seznam skladeb; stránky epic, horror, scoring, misc, romantic, upbeat). Jména autorů hudby se do repozitáře nepíšou (pravidlo zadavatele). Klient se hlásí obecně, bez osobních údajů.
Do repozitáře jdou jen použité výřezy (OGG): efekty mono do recordings/fx/, hlasy tvorů mono do recordings/, hudba stereo do recordings/film/. Původ a licence každého
souboru je v CREDITS.md – při změně tabulek ho dopiš.
"""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

RECORDINGS = Path(__file__).resolve().parent / "recordings"
CACHE = Path(os.environ.get("CINE_FETCH_CACHE", RECORDINGS.parents[3] / "build" / "fetch_cc0"))   # stažené originály (mimo git)
CC0 = "creativecommons.org/publicdomain/zero/1.0"
AGENT = "Mozilla/5.0"
FREEPD = "https://archive.org/download/freepd/"

#: Efekty: jméno → (Freesound id, od s, do s). Výřez se bere z náhledu HQ, převede na mono 48 kHz.
FX = {
    # --- vlk ---
    "wolf_growl": (472401, 0.0, 11.2),           # vrčení vlka (21_Lobo_gruñendo)
    "whoosh_dark": (522691, 0.0, 6.7),           # temný švih s dopadem (Woosh, Dark, Impact, Deep, Ghost)
    # --- golem (sníh, kámen, led) ---
    "avalanche_hit": (457528, 0.0, 2.26),        # rána laviny s nástupem (Avalanche Hit)
    "rock_destroy": (524312, 0.0, 2.5),          # roztříštění skály, ostrý nástup (Rock destroy)
    "giant_step": (721601, 0.0, 1.46),           # dupnutí obra (Giant step)
    # --- hydra (voda, bahno) ---
    "jump_splash": (320330, 1.5, 10.0),          # skok do vody, dvě šplouchnutí (jump into water splash sound)
    # --- stín, rytíř, archivář (oheň, vítr, kámen, kov, papír) ---
    "sword_draw": (417033, 0.0, 2.17),           # pomalé tasení meče (Slow Sword Draw)
    # --- mág (kouzlo) ---
    "magic_blast": (802725, 4.0, 7.0),           # kouzelný výšleh (Magic - Blast or Whoosh)
    # --- druhé kolo: hotové filmové údery, nájezdy, závany (archivář) ---
    "impact_deep": (754422, 0.0, 7.9),           # hluboký filmový úder s dlouhým dozněním (Deep Cinematic Impact 3)
    "whoosh_cape": (475894, 0.0, 6.9),           # mohutný švih látky s dozněním – vír papírů (WHOOSH - EPIC - Steel Cape)
    "riser_mid": (647535, 2.0, 10.0),            # nájezd 2 s do vrcholu, pak doznění (Riser_mid_03)
    "dark_hit": (684804, 0.0, 12.0),             # temný úder s dlouhým dozněním (Dark Hit 1)
    "storm_gust": (830009, 6.0, 12.5),           # skutečný poryv bouře, sílí a sám odezní (Storm Amy Gust)
    "hit_verb_dark": (701308, 0.0, 4.6),         # úder v temném dozvuku (Hit reverb (dark))
    "whoosh_impact": (879270, 0.0, 5.2),         # švih a dopad s dozněním (Whoosh Impact)
    # --- druhé kolo: vlk ---
    "rev_boom": (879264, 0.0, 6.4),              # obrácený úder, vrchol v 1,6 s (Reverse Boom)
    "cine_impact_1": (754420, 0.0, 7.9),         # hluboký filmový úder s dozněním (Deep Cinematic Impact 1)
    "heavy_whoosh": (730959, 1.0, 5.0),          # jeden těžký švih (Heavy Whoosh)
    "boom_tail": (879262, 0.0, 11.8),            # úder s dlouhým ocasem (Cinematic Boom Long Tail)
    # --- druhé kolo: golem ---
    "debris_crash": (703247, 0.0, 4.7),          # rána padající suti (Big falling debris)
    "quake_crack": (222521, 0.0, 8.0),           # praskání půdy a kamene (Cracking Earthquake)
    "thunder_crack": (574412, 0.0, 12.0),        # skutečný blízký hrom: nájezd 2,5 s, prásknutí, dlouhé dunění (Thunder big crack explosive)
    "avalanche_roar": (702903, 0.0, 10.0),       # hukot laviny (Avalanche, snowstorm, huge, low frequency)
    "avalanche_hit2": (162674, 0.0, 6.1),        # nápor laviny s dozněním (avl05)
    # --- druhé kolo: hydra ---
    "low_impact": (408141, 0.0, 7.0),            # hluboký úder (Cinematic Low Pitch Impact)
    "huge_impact": (273918, 0.0, 10.1),          # obrovský úder s dozněním (Huge Impact #2)
    # --- druhé kolo: strážce ---
    "drone_sweep": (580505, 0.0, 11.8),          # filmový dron s náběhem – portál (cinematic drone sweep)
    "metal_riser": (545798, 0.0, 4.2),           # kovový hororový nájezd (Metallic Horror Riser)
    "quake_rumble": (529244, 0.0, 11.5),         # dunění zemětřesení (FX - Earthquake)
    "dramatic_hit": (222517, 0.0, 7.0),          # dramatický úder (Dramatic Hit)
    "bay_hit": (347561, 0.0, 11.6),              # nájezd 1,7 s a filmový úder s dozněním (Micheal Bay Hit)
    "strong_gust": (655669, 0.5, 13.0),          # skutečný velmi silný poryv větru (Super strong gust of wind)
    "riser_slam": (770200, 0.0, 8.0),            # nájezd a dopad s dozněním (Riser Slam Boom)
    # --- druhé kolo: mág ---
    "pass_whoosh": (848212, 0.0, 5.0),           # filmový průlet (Whoosh, Futuristic, Synthetic, Pass-By)
    "braam_long": (886284, 0.0, 14.1),           # dlouhý braam (Braam 2_G)
    "accent_dark": (869757, 0.0, 8.1),           # temný nájezd do vrcholu v 5 s (Dark Suspense Accent)
    "electric_punch": (826215, 0.0, 6.7),        # elektrický dlouhý úder (ELECTRIC LONG BOOMY PUNCH)
    "synth_boom": (845165, 0.0, 7.2),            # hluboký syntetický úder (Cinematic Boom, Deep Synth Hit Stab)
    # --- druhé kolo: rytíř ---
    "cine_impact_4": (754423, 0.0, 8.0),         # hluboký filmový úder (Deep Cinematic Impact 4)
    "cine_impact_5": (754424, 0.0, 6.8),         # hluboký filmový úder (Deep Cinematic Impact 5)
    "braam_hit": (431316, 0.0, 7.8),             # braam s úderem (BRAAM-HIT)
    "rafaga": (390688, 6.0, 13.1),               # skutečný poryv větru, sílí v 8,8 s (RafagaViento)
    "sword_heavy": (588278, 2.6, 7.8),           # dva těžké střety mečů (heavy sword against sword or shield)
    # --- druhé kolo: stín ---
    "sub_drop": (856174, 0.0, 4.0),              # hluboký propad s duněním (Subterranean Deep Sub-Bass Rumble Drop)
    "cine_impact_2": (754421, 0.0, 7.6),         # hluboký filmový úder (Deep Cinematic Impact 2)
    # --- druhé kolo: poslední boss ---
    "portal_swirl": (880777, 0.0, 3.3),          # vír portálu (Magic Vortex Swirl)
    # --- druhé kolo: hydra – vynoření a útok ---
    "water_surge": (484197, 0.0, 8.0),           # masa vody se vzdouvá a valí, vrchol 4,5 s (Thằn Lằn Khổng Lộ Nước)
    "dive_splash": (529794, 0.0, 5.0),           # skutečný velký skok do vody z pěti metrů (5 meters dive)
    "splash_loud": (676380, 0.0, 2.0),           # jeden hlasitý šplouch (Văng Nước - Lớn Tiếng)
    "whoosh_boom": (118934, 0.0, 4.2),           # švih a hluboký úder (whoosh+boom)
    "whoosh_low": (398638, 0.0, 2.7),            # hluboký švih (Low frequency whoosh)
    "warp_sweep": (747183, 0.0, 7.6),            # portál se zavře – táhlý sjezd (Warp Sweep)
}

#: Hlasy bossů z hotových nahrávek tvorů (jen CC0): jméno → (Freesound id, od s, do s). Výřez mono do recordings/ (vedle zvířat).
VOICE = {
    "throat_chant": (609180, 0.0, 9.4),          # hrdelní zpěv tvora – nelidský hlas Archiváře (Creature Shaman throat Sing Chant)
    "sea_monster": (341173, 0.0, 8.0),           # hluboké zavrčení z hlubiny – tělo hlasu (Deep sea monster)
    "beast_breath": (844096, 0.0, 7.0),          # těžký dech šelmy – nádech před hlasem (heavy_breathing_beast)
    "dragon_deep": (563681, 0.0, 11.0),          # golem: hluboký dlouhý řev (Dragon Roar longform deep)
    "dragon_roar1": (651817, 0.0, 5.8),          # golem: ostrý řev (Dragon roar 1)
    "deep_growl": (222523, 0.0, 5.8),            # golem, rytíř: hluboké zavrčení (Deep Monster Growl)
    "monster_roar": (618192, 0.0, 4.5),          # strážce: první hlava (Monster Roar)
    "low_roar": (497056, 0.0, 4.4),              # strážce: druhá hlava (Low Monster Roar)
    "dragon_ire": (532156, 0.0, 4.0),            # strážce: hrudník (dragon breathe ire)
    "alien_vocal": (803044, 0.0, 8.0),           # mág: cizí nelidský hlas (Creature Monster Alien Vocal FX)
    "demon_grumble": (232145, 0.0, 8.0),         # mág: bručení pod hlasem (Demon Grumble/Whisper)
    "devil_beast": (815464, 0.0, 6.0),           # rytíř: nelidský hlas v přilbě (DEVIL BEAST)
    "growl_low": (368255, 0.0, 5.0),             # stín: tiché hluboké zavrčení (Deep Growl)
    "dragon_big": (467228, 1.0, 4.8),            # hydra: jeden velký dračí řev (Dragon Roar short)
    "dragon_body": (563688, 0.3, 3.2),           # hydra: hluboké tělo řevu (Dragon quick roar)
    "monster_screech": (565024, 2.0, 7.0),       # poslední boss: skřek tvora (Monster screech)
    "monster_low": (132871, 0.0, 7.3),           # poslední boss: hluboké tělo řevu (Monster Low Roar)
    "monster_rattle": (496080, 0.0, 3.0),        # poslední boss: chřestění kusadel (Voice_Monster_Rattle)
}

#: Hudba: jméno → (soubor v kopii FreePD na archive.org, od s, do s). Jen výřez, který film potřebuje.
FILM = {
    "night_attack": ("epic/Night Attack.mp3", 55.0, 153.2),      # vlk: plíživé napětí 78–110 s, velký nástup 110,14 s, úder 125,65 s
    "ice_and_snow": ("scoring/Ice and Snow.mp3", 0.0, 66.0),     # golem: tiché smyčce, nádech 41–44 s, velký nástup 44,82 s
    "satin_danger": ("horror/Satin Danger.mp3", 28.0, 84.0),     # hydra: plíživé napětí, ticho 41–44 s, nástupy 50,52 / 58,66 s, vrchol 62,42 s
    "rulers_of_our_lands": ("epic/Rulers of Our Lands.mp3", 46.0, 106.0),   # strážce: stálý tep, nádech 81–83,5 s, úder 86,31 s
    "mothership": ("epic/Mothership.mp3", 50.0, 108.0),          # mág: tiché cizí napětí, nástup 83,0 s
    "behind_the_sword": ("misc/Behind the Sword.mp3", 12.0, 72.0),   # rytíř: tichý začátek, nástup 41,87 s, údery 48,16 / 54,17 / 58,66 s
    "cursed_intro": ("horror/Cursed Intro.mp3", 0.0, 60.0),      # archivář: temný celek, nástup 33,26 s (na vír i na rozlet), údery 38,79 / 42,49 / 53,10 s
    "the_abyss": ("horror/The Abyss.mp3", 0.0, 52.0),           # stín: od 2,75 s souvislý růst, nástup 26,67 s, údery 29,74 / 33,83 s, tep po 2,05 s
    "alien_invasion": ("horror/Alien Invasion.mp3", 18.0, 72.0),
    # --- příběhové a živlové filmy (sound/film_score.py): jen hudba, výřez jen pro film ---
    "heroic_adventure": ("epic/Heroic Adventure.mp3", 0.0, 134.0),          # úvod světa: velký začátek, tišší střed, pauza 99,5 s a vrchol 100,15 s
    "go_on_without_me": ("epic/Go On Without Me.mp3", 61.0, 131.0),         # strážce paměti: tichá elegie, vrchol 119,25 s, pak ztišení
    "night_vigil": ("epic/Night Vigil.mp3", 0.0, 62.0),                      # odraz v tůni: noční napětí, ticho 35,5–38 s, úder 46 s
    "lovely_piano_song": ("romantic/Lovely Piano Song.mp3", 24.0, 94.0),    # táborák: tichý klavír, vrchol 80 s, přirozený konec 92 s
    "motions": ("upbeat/Motions.mp3", 37.0, 102.0),                        # život se vrací: klavír a smyčce, pauza 66,5 s a nástup 68,25 s, vrchol 97 s, konec 100,5 s
    "romantic_inspiration": ("romantic/Romantic Inspiration.mp3", 84.0, 150.0),   # návrat domů: roste, vrchol 122,5 s, konec 149,5 s
    "lonely_mountain": ("epic/Lonely Mountain.mp3", 87.0, 153.0),           # brána 2. dějství: tiché napětí, vrchol 129,5 s
    "emotional_blockbuster_2": ("epic/Emotional Blockbuster 2.mp3", 14.0, 104.0),   # závěr: pauza 40,5 s, nástup 41,5 s, vrchol 59 s, tichá koda od 96,15 s
    "shining_stars": ("romantic/Shining Stars.mp3", 95.0, 140.0),          # po titulcích: hlasy, klavír a orchestr; vrchol 106 s, ztišení 118–125, nástupy 125 / 134,85 s, konec 139,5 s
    "magical_transition": ("misc/Magical Transition.mp3", 7.0, 30.0),       # arkána: vrchol 9,75 s, doznění 25–29 s
    "action_strike": ("scoring/Action Strike.mp3", 110.0, 133.0),           # oheň: vrchol 128 s, konec 131 s
    "the_ice_giants": ("epic/The Ice Giants.mp3", 18.0, 41.0),              # led: nástupy 33,65 / 36,5 s, konec 39,5 s
    "hit_n_smash": ("epic/Hit n Smash.mp3", 99.0, 130.0),                   # blesk: vrchol 112 s, konec 129,5 s
    "strength_of_the_titans": ("epic/Strength of the Titans.mp3", 34.0, 58.0),   # země: těžký tep, poslední úder 54,5 s, konec 56,5 s
    "brewing_potions": ("misc/Brewing Potions.mp3", 69.0, 92.0),            # jed: vrchol 86,5 s, doznění do 91,5 s
    "the_range": ("epic/The Range.mp3", 62.0, 85.0),                       # vítr: majestátní lesní roh, široký prostor, konec 84 s
    "painting_room": ("misc/Painting Room.mp3", 79.0, 102.0),              # světlo: jemná keltská harfa, roste k vrcholu 98 s, konec 101 s
    "dark_hallway": ("misc/Dark Hallway.mp3", 23.0, 47.0),                  # stín: vrchol 32 s, nástup 37,35 s, konec 45,5 s   # poslední boss: řídký cizí tep, nástupy 40,83 / 49,24 / 60,06 / 69,66 s, tep 1,2 s
}


def _get(url: str) -> bytes:
    return subprocess.run(["curl", "-sL", "-A", AGENT, url], capture_output=True, check=True).stdout


def freesound(sound_id: int, folder: Path) -> dict:
    """Stránka zvuku → kontrola licence → náhled HQ MP3 + popis (fs_<id>.json). Hotové se nestahuje znovu."""
    folder.mkdir(parents=True, exist_ok=True)
    note = folder / f"fs_{sound_id}.json"
    if note.exists() and (folder / f"fs_{sound_id}.mp3").exists():
        return json.loads(note.read_text(encoding="utf-8"))
    page = _get(f"https://freesound.org/s/{sound_id}/").decode("utf-8", "replace")
    licenses = set(re.findall(r"creativecommons\.org/(?:licenses|publicdomain)/[a-z\-]+/\d\.\d", page))
    if licenses != {CC0}:
        raise ValueError(f"Freesound {sound_id}: licence {sorted(licenses) or 'nenalezena'} – smí se použít jen CC0.")
    title = re.search(r"<title>Freesound - (.*?) by (.*?)</title>", page, re.S)
    preview = re.search(r"https://cdn\.freesound\.org/previews/\d+/\d+_\d+-hq\.mp3", page)
    if not title or not preview:
        raise ValueError(f"Freesound {sound_id}: na stránce chybí název nebo náhled.")
    target = folder / f"fs_{sound_id}.mp3"
    target.write_bytes(_get(preview.group(0)))
    info = {"id": sound_id, "title": html.unescape(title.group(1).strip()), "author": html.unescape(title.group(2).strip()),
            "license": "CC0", "url": f"https://freesound.org/s/{sound_id}/", "seconds": _seconds(target), "preview": preview.group(0)}
    note.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return info


def _seconds(path: Path) -> float:
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True).stdout.strip()
    return round(float(probe or 0), 2)


def freepd(name: str, folder: Path) -> Path:
    """Skladba z kopie FreePD na archive.org (stažená jednou do mezipaměti)."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / Path(name).name
    if not target.exists():
        target.write_bytes(_get(FREEPD + urllib.parse.quote(name)))
    return target


def cut(src: Path, dst: Path, a: float, b: float, channels: int) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(src), "-map", "0:a:0", "-map_metadata", "-1", "-ac", str(channels),
                    "-ar", "48000", "-c:a", "libvorbis", "-q:a", "5", str(dst)], check=True)


def prepare() -> None:
    for name, (sound_id, a, b) in FX.items():
        info = freesound(sound_id, CACHE / "freesound")
        target = RECORDINGS / "fx" / f"{name}.ogg"
        if not target.exists():
            cut(CACHE / "freesound" / f"fs_{sound_id}.mp3", target, a, b, 1)
        print(f"fx/{name}.ogg  {b - a:5.1f} s  ← Freesound {sound_id} „{info['title']}“ ({info['author']}), CC0")
    for name, (sound_id, a, b) in VOICE.items():
        info = freesound(sound_id, CACHE / "freesound")
        target = RECORDINGS / f"{name}.ogg"
        if not target.exists():
            cut(CACHE / "freesound" / f"fs_{sound_id}.mp3", target, a, b, 1)
        print(f"{name}.ogg  {b - a:5.1f} s  ← Freesound {sound_id} „{info['title']}“ ({info['author']}), CC0")
    for name, (file, a, b) in FILM.items():
        src = freepd(file, CACHE / "freepd")
        target = RECORDINGS / "film" / f"{name}.ogg"
        if not target.exists():
            cut(src, target, a, b, 2)
        print(f"film/{name}.ogg  {b - a:5.1f} s  ← FreePD „{Path(file).stem}“ (archive.org/details/freepd), CC0")
    total = sum(p.stat().st_size for p in RECORDINGS.rglob("*.ogg"))
    print(f"nahrávky celkem {total / 1e6:.1f} MB")


def main() -> None:
    if sys.argv[1:2] == ["prepare"]:
        prepare()
        return
    if sys.argv[1:2] == ["freesound"]:
        folder = Path(sys.argv[2])
        for arg in sys.argv[3:]:
            try:
                info = freesound(int(arg), folder)
                print(f"{info['id']:>7} {info['seconds']:6.1f} s  {info['title']}  [{info['author']}]  {info['license']}")
            except (ValueError, subprocess.CalledProcessError) as exc:
                print(f"{arg:>7} CHYBA: {exc}")
        return
    print(__doc__)


if __name__ == "__main__":
    main()
