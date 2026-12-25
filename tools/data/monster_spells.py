"""Hacknutelné střely monster (D-275) pro všech sedm jazyků → game/data/monster_spells.json.

Každá střela je krátké kouzlo na jednu věc, kterou už hráč v tom kraji zná. Neupravená vždy ubere @D
(poškození monstra ve hře), @T je třetina, @E jeho element. Upravit jde řádek s [EDIT]: střela se dá zrušit
(poškození 0 nebo hit = false), anebo obrátit zpátky na monstrum.
Spuštění: py -3.12 tools/data/monster_spells.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "game/data/monster_spells.json"

# id: (název cs, en, od kolikáté oblasti, fáze jazyka, nápověda cs, en,
#      {jazyk: ([řádky těla], zásah, poškození)})
SPELLS = {
    "sila": ("Syrová střela", "Raw bolt", 1, 1,
             "Střela ublíží tím, co je v proměnné sila. Co když bude 0? Nebo ji pošli zpátky na monstrum.",
             "The bolt hurts by the value in sila. What if it is 0? Or send it back at the monster.",
             {"cpp": (["int sila = @D;  // [EDIT]"], "true", "sila"), "c": (["int sila = @D;  // [EDIT]"], "1", "sila"),
              "csharp": (["int sila = @D;  // [EDIT]"], "true", "sila"), "java": (["int sila = @D;  // [EDIT]"], "true", "sila"),
              "javascript": (["const sila = @D;  // [EDIT]"], "true", "sila"), "python": (["sila = @D  # [EDIT]"], "True", "sila"),
              "sql": (["UPDATE spell SET damage = @D;  -- [EDIT]"], "", "")}),
    "dosah": ("Mířená střela", "Aimed bolt", 1, 1,
              "Zásah rozhoduje podmínka. Uprav ji, aby neplatila, nebo změň cíl na monstrum.",
              "A condition decides the hit. Edit it so that it is false, or aim at the monster.",
              {"cpp": (["int dosah = 6;", "bool zasah = dosah > 3;  // [EDIT]"], "zasah", "@D"),
               "c": (["int dosah = 6;", "int zasah = dosah > 3;  // [EDIT]"], "zasah", "@D"),
               "csharp": (["int dosah = 6;", "bool zasah = dosah > 3;  // [EDIT]"], "zasah", "@D"),
               "java": (["int dosah = 6;", "boolean zasah = dosah > 3;  // [EDIT]"], "zasah", "@D"),
               "javascript": (["const dosah = 6;", "const zasah = dosah > 3;  // [EDIT]"], "zasah", "@D"),
               "python": (["dosah = 6", "zasah = dosah > 3  # [EDIT]"], "zasah", "@D"),
               "sql": (["UPDATE spell SET damage = @D;", "UPDATE spell SET hit = 6 > 3;  -- [EDIT]"], "", "")}),
    "delitel": ("Dělená střela", "Divided bolt", 2, 2,
                "Celočíselné dělení zahodí zbytek: velký dělitel dá 0. Nebo změň cíl na monstrum.",
                "Integer division drops the remainder: a large divisor gives 0. Or aim at the monster.",
                {"cpp": (["int delitel = 2;  // [EDIT]", "int sila = @D * 2 / delitel;"], "true", "sila"),
                 "c": (["int delitel = 2;  // [EDIT]", "int sila = @D * 2 / delitel;"], "1", "sila"),
                 "csharp": (["int delitel = 2;  // [EDIT]", "int sila = @D * 2 / delitel;"], "true", "sila"),
                 "java": (["int delitel = 2;  // [EDIT]", "int sila = @D * 2 / delitel;"], "true", "sila"),
                 "javascript": (["const delitel = 2;  // [EDIT]", "const sila = Math.trunc(@D * 2 / delitel);"], "true", "sila"),
                 "python": (["delitel = 2  # [EDIT]", "sila = @D * 2 // delitel"], "True", "sila"),
                 "sql": (["UPDATE spell SET damage = @D * 2;", "UPDATE spell SET damage = damage / 2;  -- [EDIT]"], "", "")}),
    "mana": ("Nabitá střela", "Charged bolt", 3, 2,
             "Bez dost many střela neublíží. Kolik many podmínka chce?",
             "Without enough mana the bolt does no harm. How much does the condition want?",
             {"cpp": (["int mana = 30;  // [EDIT]", "int sila = 0;", "if (mana > 20) sila = @D;"], "true", "sila"),
              "c": (["int mana = 30;  // [EDIT]", "int sila = 0;", "if (mana > 20) sila = @D;"], "1", "sila"),
              "csharp": (["int mana = 30;  // [EDIT]", "int sila = 0;", "if (mana > 20) sila = @D;"], "true", "sila"),
              "java": (["int mana = 30;  // [EDIT]", "int sila = 0;", "if (mana > 20) sila = @D;"], "true", "sila"),
              "javascript": (["const mana = 30;  // [EDIT]", "let sila = 0;", "if (mana > 20) sila = @D;"], "true", "sila"),
              "python": (["mana = 30  # [EDIT]", "sila = 0", "if mana > 20:", "    sila = @D"], "True", "sila"),
              "sql": (["UPDATE spell SET damage = 0;", "UPDATE spell SET damage = @D WHERE 30 > 20;  -- [EDIT]"], "", "")}),
    "davka": ("Trojitá dávka", "Triple burst", 4, 3,
              "Cyklus přidává sílu v každém kole. Kolikrát má proběhnout, aby síla zůstala 0?",
              "The loop adds power every round. How many rounds keep the power at 0?",
              {"cpp": (["int sila = 0;", "for (int i = 0; i < 3; i++) {  // [EDIT]", "    sila += @T;", "}"], "true", "sila"),
               "c": (["int sila = 0;", "for (int i = 0; i < 3; i++) {  // [EDIT]", "    sila += @T;", "}"], "1", "sila"),
               "csharp": (["int sila = 0;", "for (int i = 0; i < 3; i++) {  // [EDIT]", "    sila += @T;", "}"], "true", "sila"),
               "java": (["int sila = 0;", "for (int i = 0; i < 3; i++) {  // [EDIT]", "    sila += @T;", "}"], "true", "sila"),
               "javascript": (["let sila = 0;", "for (let i = 0; i < 3; i++) {  // [EDIT]", "    sila += @T;", "}"], "true", "sila"),
               "python": (["sila = 0", "for i in range(3):  # [EDIT]", "    sila += @T"], "True", "sila"),
               "sql": (["CREATE TABLE rany (sila INTEGER);", "INSERT INTO rany VALUES (@T), (@T), (@T);",
                        "UPDATE spell SET damage = (SELECT COALESCE(SUM(sila), 0) FROM rany WHERE sila > 0);  -- [EDIT]"], "", "")}),
    "zasobnik": ("Vybraná střela", "Picked bolt", 6, 5,
                 "V seznamu jsou tři střely a jedna je slepá. Indexy se počítají od nuly.",
                 "There are three bolts in the list and one is a blank. Indexes start at zero.",
                 {"cpp": (["std::vector<int> strely = {@D, 0, @D};", "int sila = strely[0];  // [EDIT]"], "true", "sila"),
                  "c": (["int strely[3] = {@D, 0, @D};", "int sila = strely[0];  // [EDIT]"], "1", "sila"),
                  "csharp": (["var strely = new List<int> { @D, 0, @D };", "int sila = strely[0];  // [EDIT]"], "true", "sila"),
                  "java": (["int[] strely = {@D, 0, @D};", "int sila = strely[0];  // [EDIT]"], "true", "sila"),
                  "javascript": (["const strely = [@D, 0, @D];", "const sila = strely[0];  // [EDIT]"], "true", "sila"),
                  "python": (["strely = [@D, 0, @D]", "sila = strely[0]  # [EDIT]"], "True", "sila"),
                  "sql": (["CREATE TABLE strely (id INTEGER, sila INTEGER);", "INSERT INTO strely VALUES (0, @D), (1, 0), (2, @D);",
                           "UPDATE spell SET damage = (SELECT sila FROM strely WHERE id = 0);  -- [EDIT]"], "", "")}),
}

WRAP = {
    "cpp": ("Spell {n}(Target& t, Target& monstrum) {{", ["Spell s;"], ["s.hit = {hit};", "s.damage = {dmg};", "s.element = Element::@E;", "s.target = t;  // [EDIT]", "return s;"], "}"),
    "c": ("Spell {n}(Target *t, Target *monstrum) {{", ["(void)monstrum;"], ["Spell s = {{{hit}, {dmg}, ELEMENT_@E, t, 0, 0}};", "s.target = t;  // [EDIT]", "return s;"], "}"),
    "csharp": ("Spell {N}(Target t, Target monstrum) {{", [], ["Target cil = t;  // [EDIT]", "return new Spell {{ Hit = {hit}, Damage = {dmg}, Element = Element.@E, Target = cil }};"], "}"),
    "java": ("Spell {n}(Target t, Target monstrum) {{", [], ["Target cil = t;  // [EDIT]", "return new Spell({hit}, {dmg}, Element.@E, cil);"], "}"),
    "javascript": ("function {n}(t, monstrum) {{", [], ["return {{", "    hit: {hit},", "    damage: {dmg},", "    element: Element.@E,", "    target: t,  // [EDIT]", "}};"], "}"),
    "python": ("def {n}(t, monstrum):", [], ["cil = t  # [EDIT]", 'return {{"hit": {hit}, "damage": {dmg}, "element": Element.@E, "target": cil}}'], ""),
}


def source(language, name, body):
    lines, hit, dmg = body
    if language == "sql":
        return "\n".join(["UPDATE spell SET element = '@E';"] + lines + ["UPDATE spell SET target = 'player';  -- [EDIT]"]) + "\n"
    head, first, last, end = WRAP[language]
    out = [head.format(n=name, N=name.capitalize())]
    out += ["    " + x for x in first + lines] + ["    " + x.format(hit=hit, dmg=dmg) for x in last]
    return "\n".join(out + ([end] if end else [])) + "\n"


def main():
    data = {}
    for key, (cs, en, region, phase, hint_cs, hint_en, bodies) in SPELLS.items():
        data[key] = {"name_cs": cs, "name_en": en, "region": region, "phase": phase, "hint_cs": hint_cs, "hint_en": hint_en,
                     "source": {language: source(language, key, body) for language, body in bodies.items()}}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(len(data), "střel ×", len(WRAP) + 1, "jazyků")


if __name__ == "__main__":
    main()
