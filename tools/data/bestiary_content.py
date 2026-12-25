"""Rodiny a podoby pro tábory, generátor map i sprity."""
import json
from pathlib import Path

FAMILIES = [
    ("slime", "slime", "enemies", "Sliz", "Slime"),
    ("slime_blue", "slime_blue", "enemies", "Křišťálový sliz", "Crystal slime"),
    ("bug", "bug", "enemies", "Brouk", "Beetle"),
    ("wolf", "wolf", "enemies", "Vlk", "Wolf"),
    ("skeleton", "skeleton", "enemies", "Kostlivec", "Skeleton"),
    ("goblin", "goblin", "enemies", "Skřet", "Goblin"),
    ("bandit", "enemy_bandit", "characters", "Bandita", "Bandit"),
    ("golem", "golem", "enemies", "Golem", "Golem"),
]
# D-270: monstra z divočiny. Nemají značku v mapách (značky FAMILIES se nesmí posunout), hledají se podle id.
# Poslední sloupec = podoby (pořadí v THEMES), po jedné z každé síly.
WILD_FAMILIES = [
    ("boar", "Kanec", "Boar", (0, 7, 8)),
    ("spider", "Pavouk", "Spider", (2, 5, 9)),
    ("mushroom", "Houbák", "Shroom", (3, 5, 10)),
    ("treant", "Pařezák", "Treant", (1, 7, 11)),
    ("bat", "Netopýr", "Bat", (2, 7, 9)),
    ("scorpion", "Štír", "Scorpion", (1, 5, 8)),
    ("crab", "Krab", "Crab", (1, 4, 10)),
    ("snake", "Kobra", "Cobra", (1, 7, 9)),
    ("toad", "Ropušák", "Toad", (0, 5, 11)),
    ("wisp", "Bludička", "Wisp", (0, 6, 11)),
    ("ghost", "Přízrak", "Ghost", (3, 7, 9)),
    ("harpy", "Harpyje", "Harpy", (2, 4, 10)),
    ("imp", "Rarach", "Imp", (2, 6, 9)),
    ("salamander", "Lávový ještěr", "Lava lizard", (3, 7, 10)),
    ("gargoyle", "Chrlič", "Gargoyle", (0, 4, 8)),
    ("yeti", "Yetti", "Yeti", (3, 7, 8)),
    ("ogre", "Zlobr", "Ogre", (0, 5, 11)),
    ("mimic", "Mimik", "Mimic", (3, 6, 9)),
    ("armor", "Oživlé brnění", "Living armour", (1, 7, 8)),
    ("bear", "Medvěd", "Bear", (2, 4, 9)),
    ("mantis", "Kudlanka", "Mantis", (1, 5, 11)),
    ("eyeball", "Zírač", "Gazer", (3, 7, 10)),
]
THEMES = [
    ("Trní", "Briar", "forest", "leaf", "glow", "thorn", 4, 1),
    ("Jantaru", "Amber", "umber", "rust", "gold", "crown", 4, 2),
    ("Popela", "Ash", "slate", "ash", "cream", "horns", 0, 3),
    ("Ledu", "Frost", "navy", "sky", "ice", "spires", 1, 2),
    ("Jisker", "Storm", "abyss", "denim", "yellow", "bolts", 3, 4),
    ("Jedové mlhy", "Venom", "forest", "teal", "mint", "drops", 2, 1),
    ("Přízraků", "Wraith", "plum", "violet", "pink", "halo", 0, 3),
    ("Krvavého měsíce", "Blood moon", "wine", "red", "salmon", "crescent", 2, 1),
    ("Obsidánu", "Obsidian", "night", "dusk", "orange", "plates", 3, 4),
    ("Prázdnoty", "Void", "plum", "orchid", "cyan", "eyes", 1, 0),
    ("Runové bouře", "Rune storm", "ocean", "teal", "ice", "runes", 4, 2),
    ("Žhavé výhně", "Forge", "wine", "brick", "amber", "flames", 2, 1),
]
CAMPS = ("forest", "mountains", "swamp", "abyss", "citadel", "tower",
         "compiler_gate", "warehouses", "memory_forge", "court", "tool_workshop", "academy")
MARKER_START = 0xE100


def variants():
    for index, (cs, en, _, _, _, _, weakness, resist) in enumerate(THEMES):
        for family_index, (family, sprite, directory, noun_cs, noun_en) in enumerate(FAMILIES):
            number = index * len(FAMILIES) + family_index
            yield {
                "marker": chr(MARKER_START + number),
                "id": f"{family}_{index + 1:02}",
                "family": family,
                "sprite": sprite,
                "directory": directory,
                "name_cs": f"{noun_cs} {cs}",
                "name_en": f"{en} {noun_en.lower()}",
                "theme": index,
                "weakness": weakness,
                "resist": resist,
                "rank": index // 4,
            }
    for family, noun_cs, noun_en, looks in WILD_FAMILIES:
        for index in looks:
            cs, en, weakness, resist = THEMES[index][0], THEMES[index][1], THEMES[index][6], THEMES[index][7]
            yield {
                "marker": f"{family}_{index + 1:02}",
                "id": f"{family}_{index + 1:02}",
                "family": family,
                "sprite": family,
                "directory": "enemies",
                "name_cs": f"{noun_cs} {cs}",
                "name_en": f"{en} {noun_en.lower()}",
                "theme": index,
                "weakness": weakness,
                "resist": resist,
                "rank": index // 4,
            }


def build():
    path = Path(__file__).resolve().parents[2] / "game/data/bestiary.json"
    value = {entry["marker"]: entry for entry in variants()}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
