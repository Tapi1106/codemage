"""Rodiny a podoby pro tábory, generátor map i sprity."""
import json
from pathlib import Path

FAMILIES = [
    ("slime", "slime", "enemies", "Sliz", "Slime"),
    ("slime_blue", "slime_blue", "enemies", "Křišťálový sliz", "Crystal slime"),
    ("bug", "bug", "enemies", "Brouk", "Beetle"),
    ("wolf", "wolf", "enemies", "Vlk", "Wolf"),
    ("skeleton", "enemy_skeleton", "characters", "Kostlivec", "Skeleton"),
    ("goblin", "enemy_goblin", "characters", "Skřet", "Goblin"),
    ("bandit", "enemy_bandit", "characters", "Bandita", "Bandit"),
    ("golem", "golem", "enemies", "Golem", "Golem"),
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


def build():
    path = Path(__file__).resolve().parents[2] / "game/data/bestiary.json"
    value = {entry["marker"]: entry for entry in variants()}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
