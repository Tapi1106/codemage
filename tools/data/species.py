"""Druhy divočiny z D-279 → game/data/monsters/species.json. Vlastnosti vychází ze síly (1–6) a povahy druhu,
velikost a nápřah z kresby (tools/art/wildlife.py, casters.py), takže rána vždy padne na snímek úderu.

    py -3.12 tools/data/species.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "art"))
from casters import CASTERS      # noqa: E402
from wildlife import WILDLIFE    # noqa: E402

LOOKS = {**WILDLIFE, **CASTERS}
ELEMENTS = {"arcane": 0, "fire": 1, "ice": 2, "lightning": 3, "earth": 4, "poison": 5, "wind": 6, "light": 7, "shadow": 8, "-": -1}
SLASH = {0: "#e590e6", 1: "#f06e3c", 2: "#6fd0f0", 3: "#ffd84a", 4: "#d99a6c", 5: "#9bd45c", 6: "#8fe0c8", 7: "#ffe9a0", 8: "#a95bd1", -1: "#f4f1ea"}
HP = (28, 36, 54, 76, 88, 96)
DAMAGE = (7, 9, 12, 15, 16, 18)
XP = (12, 17, 24, 31, 38, 46)
SOURCE = (None, None, "veteran", "elite", "elite", "elite")

# povaha: násobek výdrže, rychlost, pauza mezi útoky, násobek síly, výpad, dosah, dohled
ROLES = {
    "fast": (0.75, 3.2, 1.0, 0.85, 8.0, 1.1, 8.0), "normal": (1.0, 2.3, 1.35, 1.0, 5.0, 1.2, 7.5),
    "heavy": (1.5, 1.4, 2.0, 1.3, 4.0, 1.7, 7.0), "charge": (1.15, 2.4, 1.8, 1.15, 11.0, 2.3, 8.5),
    "fly": (0.8, 2.8, 1.15, 0.9, 8.0, 1.2, 9.0), "shoot": (0.8, 1.9, 1.9, 0.9, 0.0, 6.0, 9.0),
    "sniper": (0.65, 1.7, 2.3, 1.15, 0.0, 7.5, 10.5), "root": (1.1, 1.0, 1.9, 1.0, 0.0, 6.5, 9.0),
}

# druh | česky | anglicky | povaha | síla | kde žije | slabina | odolnost | největší smečka | střela | druhý element | střel
TABLE = """
hedgehog|Ježek ostnáč|Spiny hedgehog|normal|1|meadow forest|fire|earth|3
hare|Válečný zajíc|War hare|fast|1|meadow|lightning|-|3
rooster|Bojový kohout|Battle rooster|fast|1|meadow|ice|-|3
goose|Rozzuřená husa|Angry goose|fast|1|meadow shore|fire|ice|4
scarecrow|Strašák|Scarecrow|normal|2|meadow|fire|poison|2
badger|Jezevec|Badger|normal|2|meadow forest|fire|earth|2
bison|Zubr|Bison|charge|3|meadow|ice|earth|3
dandelion|Vzteklá pampeliška|Furious dandelion|root|1|meadow|fire|earth|3|wind
wasp|Obří vosa|Giant wasp|fly|1|meadow forest|ice|poison|4
gnome|Zahradní trpaslík|Garden gnome|shoot|1|meadow|poison|earth|3|earth
cricket|Cvrček houslista|Fiddler cricket|shoot|2|meadow|fire|wind|2|wind
ladybug|Tanková beruška|Tank ladybug|heavy|1|meadow forest|ice|-|2
kite|Utržený drak|Runaway kite|shoot|2|meadow sand|fire|wind|2|wind|lightning
sunflower|Slunečnice|Sunblaster|root|3|meadow|shadow|light|2|light
mouse|Myší rytíř|Mouse knight|fast|2|meadow|lightning|-|3
piggy|Prasátko pokladnička|Piggy bank|shoot|3|meadow|lightning|fire|1|earth||3
fox|Liška podšitá|Sly fox|fast|1|forest meadow|ice|-|2
owl|Moudrá sova|Wise owl|fly|2|forest|light|shadow|2
squirrel|Zlá veverka|Mean squirrel|shoot|1|forest|fire|earth|3|earth
snail|Bludišťový šnek|Maze snail|heavy|1|forest swamp|fire|poison|2
caterpillar|Housenka|Caterpillar|normal|1|forest swamp|fire|poison|3
moth|Můra umrlčí|Death moth|shoot|2|forest dark|fire|shadow|3|shadow
lynx|Rys|Lynx|charge|3|forest mountain|fire|ice|1
beehive|Chodící úl|Walking hive|shoot|3|forest|fire|poison|1|poison||3
leshy|Hejkal|Leshy|heavy|4|forest|fire|earth|1
woodpecker|Datel kladivář|Hammer woodpecker|fly|1|forest|ice|-|2
acorn|Žaludový panáček|Acorn lad|shoot|1|forest|fire|earth|4|earth
pixie|Zlomyslná víla|Wicked pixie|shoot|2|forest meadow|shadow|light|3|light
centipede|Stonožka|Centipede|fast|2|forest swamp dark|ice|poison|2
dryad|Dryáda lučištnice|Dryad archer|sniper|3|forest|fire|earth|2|poison|earth
chameleon|Chameleon|Chameleon|shoot|2|forest swamp|ice|poison|2|poison
satyr|Faun|Satyr|shoot|3|forest meadow|earth|wind|2|wind|poison
firefly|Světluška|Firefly|shoot|2|forest swamp|shadow|light|3|light|lightning
eagle|Skalní orel|Rock eagle|fly|2|mountain|lightning|wind|2
troll|Skalní troll|Rock troll|heavy|4|mountain forest|light|earth|1
cyclops|Kyklop|Cyclops|heavy|5|mountain sand|shadow|earth|1
boulder|Valoun|Rolling boulder|charge|2|mountain|wind|earth|3
frostling|Mrazík|Frostling|shoot|2|mountain|fire|ice|3|ice
mammoth|Mamut|Mammoth|heavy|5|mountain meadow|fire|ice|2
walrus|Mrož|Walrus|heavy|3|shore mountain|lightning|ice|2
snowman|Sněhulák|Snowman|shoot|2|mountain|fire|ice|2|ice|wind
crystal|Krystalovec|Crystalline|sniper|4|mountain|earth|light|2|light|lightning
storm|Bouřkový mrak|Storm cloud|shoot|4|mountain meadow|earth|lightning|2|lightning|wind
penguin|Tučňák generál|General penguin|shoot|3|mountain shore|fire|ice|4|ice
dwarf|Trpaslík dynamitník|Dynamite dwarf|shoot|3|mountain|poison|earth|3|fire|earth
wyvern|Bouřkový wyvern|Storm wyvern|sniper|5|mountain meadow|ice|lightning|1|lightning|ice
gnoll|Gnol|Gnoll|normal|4|mountain meadow|lightning|-|3
turtle|Pevnostní želva|Fortress turtle|heavy|2|shore swamp|lightning|ice|1
jellyfish|Medúza|Jellyfish|shoot|2|shore|earth|lightning|3|lightning
octopus|Chobotnice|Octopus|shoot|3|shore|lightning|poison|2|poison|ice
vodnik|Vodník|Vodyanoy|normal|3|shore swamp|lightning|ice|2
heron|Volavka|Spear heron|normal|1|shore swamp|fire|-|2
swordfish|Mečoun|Swordfish|charge|3|shore|lightning|ice|2
hermit|Poustevníček|Hermit crab|heavy|1|shore|lightning|ice|3
seahorse|Mořský koník|Seahorse|shoot|1|shore|lightning|ice|3|ice
puffer|Čtverzubec|Pufferfish|shoot|2|shore|ice|poison|3|poison||3
siren|Siréna|Siren|sniper|4|shore|earth|arcane|1|arcane
shark|Žralok souše|Land shark|charge|4|shore sand|lightning|ice|2
pelican|Pelikán|Pelican|shoot|1|shore|lightning|wind|2|ice
clam|Zéva|Pearl clam|root|2|shore|earth|ice|2|light
merman|Rybí válečník|Merman|shoot|4|shore|lightning|ice|3|ice|earth
mummy|Mumie|Mummy|normal|3|sand dark|fire|shadow|3
scarab|Zlatý skarab|Golden scarab|shoot|2|sand|ice|fire|3|fire
vulture|Sup|Vulture|fly|1|sand mountain|lightning|poison|3
cactus|Kaktusák|Cactus boxer|normal|2|sand|fire|lightning|2
sandworm|Písečný červ|Sandworm|heavy|4|sand|ice|earth|1
jackal|Šakal strážce|Guardian jackal|fast|3|sand|light|shadow|3
djinn|Džin|Djinn|shoot|5|sand|earth|wind|1|wind|fire
sphinx|Sfinga|Sphinx|sniper|6|sand dark|shadow|arcane|1|arcane
dust_devil|Písečný vír|Dust devil|shoot|2|sand|ice|wind|2|wind
camel|Uražený velbloud|Offended camel|shoot|1|sand|ice|fire|2|poison
obelisk|Sluneční obelisk|Sun obelisk|root|4|sand|shadow|light|1|light|lightning
gecko|Límcová ještěrka|Frilled lizard|fast|1|sand|ice|fire|3
leech|Obří pijavice|Giant leech|normal|1|swamp shore|fire|poison|3
mosquito|Komár|Giant mosquito|fly|1|swamp shore|fire|poison|4
hag|Bažinná babice|Swamp hag|shoot|4|swamp dark|light|poison|1|poison|fire
eel|Elektrický úhoř|Electric eel|shoot|3|swamp shore|earth|lightning|2|lightning
mudman|Bahňák|Mudman|heavy|3|swamp|ice|earth|2
flytrap|Masožravka|Flytrap|normal|2|swamp forest|fire|poison|2
newt|Axolotl|Axolotl|shoot|1|swamp shore|lightning|ice|3|ice|fire
plague|Morový doktor|Plague doctor|shoot|4|swamp dark|light|poison|1|poison|wind
platypus|Ptakopysk detektiv|Detective platypus|normal|2|swamp shore|fire|poison|2
basilisk|Bazilišek|Basilisk|sniper|5|swamp dark forest|light|poison|1|poison|ice
dragonfly|Vážka|Voltfly|shoot|2|swamp shore|earth|lightning|3|lightning
zombie|Umrlec|Zombie|normal|2|dark swamp|fire|poison|4
vampire|Upír|Vampire|fast|5|dark|light|shadow|2
lich|Černokněžník|Lich|sniper|6|dark|light|ice|1|ice|lightning|3
skull|Létající lebka|Flying skull|fly|2|dark|light|ice|3
reaper|Smrťák|Reaper|heavy|6|dark swamp fire|light|shadow|1
raven|Havran zkázy|Doom raven|fly|1|dark forest|light|shadow|3
candle|Svícnový duch|Candle spirit|shoot|2|dark fire|ice|fire|3|fire
puppet|Loutka bez vodiče|Loose puppet|fast|3|dark|fire|-|2
broom|Zlé koště|Evil broom|normal|1|dark|fire|wind|3
banshee|Bánší|Banshee|shoot|4|dark swamp|light|shadow|1|shadow
cat|Černá kočka|Black cat|shoot|2|dark forest|light|shadow|2|shadow
hourglass|Přesýpací hodiny|Hourglass|shoot|4|dark|earth|arcane|2|arcane
mirror|Prokleté zrcadlo|Cursed mirror|root|5|dark sand|earth|light|1|light|shadow
void|Prázdno|Void|sniper|6|dark sand|light|shadow|1|shadow|light|3
terminal|Rozbitý terminál|Broken terminal|shoot|3|dark|ice|lightning|2|lightning|earth
bell|Umíráček|Death knell|heavy|4|dark|lightning|wind|1
coffin|Chodící rakev|Walking coffin|normal|3|dark|fire|shadow|2
lantern|Hřbitovní lucerna|Graveyard lantern|shoot|3|dark fire|ice|fire|3|fire|shadow
sword|Živý meč|Living sword|fly|4|dark|lightning|fire|3
phoenix|Ohnivák|Phoenix|shoot|5|fire mountain|ice|fire|1|fire|wind|3
drake|Dráček|Drakeling|shoot|3|fire mountain|ice|fire|3|fire
ember|Ohnivec|Ember|normal|2|fire|ice|fire|3
cauldron|Živý kotel|Living cauldron|shoot|3|fire swamp|ice|poison|2|poison|fire
minotaur|Minotaur|Minotaur|charge|5|fire mountain|ice|earth|1
cerberus|Kerberos|Cerberus|shoot|6|fire dark|ice|fire|1|fire||3
demon|Démon|Demon|shoot|6|fire dark|light|fire|1|shadow|fire|3
bomb|Chodící bomba|Walking bomb|shoot|2|fire|ice|earth|3|fire
furnace|Rozžhavená pec|Red-hot furnace|shoot|4|fire|ice|fire|1|fire|earth|3
cannon|Živé dělo|Living cannon|sniper|4|fire|ice|earth|1|fire|lightning
robot|Strážný robot|Guard robot|shoot|4|fire dark|earth|lightning|2|lightning|fire
drone|Dron|Drone|shoot|3|fire dark|earth|wind|3|lightning|light
"""


def species() -> dict:
    found = {}
    for line in TABLE.strip().splitlines():
        cells = [cell.strip() for cell in line.split("|")]
        name, cs, en, role, tier, homes, weak, resist, pack = cells[:9]
        shot, mix, volley = (cells[9:] + ["", "", ""])[:3]
        tier = int(tier) - 1
        hp, speed, cooldown, damage, lunge, reach, sight = ROLES[role]
        _, size, _, scale, windup = LOOKS[name]
        weak, resist = ELEMENTS[weak], ELEMENTS[resist]
        color = SLASH[ELEMENTS[shot] if shot else resist]
        row = {"sprite": name, "hp": round(HP[tier] * hp), "speed": speed, "weakness": weak, "resist": resist,
               "damage": round(DAMAGE[tier] * damage * (0.8 if volley else 1.0)), "range": reach, "sight": sight, "cooldown": cooldown,
               "size": size, "name": cs, "name_en": en, "xp": round(XP[tier] * (1.25 if role == "heavy" or mix else 1.0)), "side_view": True,
               "windup": windup, "lunge": lunge, "slash": color, "body": 0.8 if size > 72 else 0.7,
               "tier": tier + 1, "homes": homes.split(), "pack": int(pack)}
        if role == "root":
            row["still"] = True
        if shot:
            row["ranged"] = ELEMENTS[shot]
        if mix:
            row["mix"] = ELEMENTS[mix]
        if volley:
            row["volley"] = int(volley)
        if SOURCE[tier]:
            row["source"] = SOURCE[tier]
        assert name not in found, name
        found[name] = row
    assert set(found) == set(LOOKS), set(LOOKS) ^ set(found)
    return found


if __name__ == "__main__":
    rows = species()
    path = ROOT / "game" / "data" / "monsters" / "species.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text("{\n" + ",\n".join(f'"{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in rows.items()) + "\n}\n", encoding="utf-8", newline="\n")
    shooters = [r for r in rows.values() if "ranged" in r]
    print(len(rows), "druhů, střelců", len(shooters), ", míchá", sum("mix" in r for r in shooters))
    for e, k in ELEMENTS.items():
        print(" ", e, sum(r["ranged"] == k for r in shooters), end="")
    print()
    for biome in ("meadow", "forest", "mountain", "shore", "sand", "swamp", "dark", "fire"):
        print(biome, [sum(biome in r["homes"] and r["tier"] == t for r in rows.values()) for t in range(1, 7)])
