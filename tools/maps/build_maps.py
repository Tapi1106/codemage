#!/usr/bin/env python3
"""Generátor textových map regionů (game/data/maps/*.txt). Legenda viz scripts/world/grid_world.gd.

Mapy se skládají z „razítek“ (domy 3×3 s půdorysem 'h', cesty, potoky…) – výsledek je čitelný text,
který jde dál ručně upravovat.
"""
from __future__ import annotations

import pathlib
import random
import math
import json
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "data"))
from bestiary_content import CAMPS, FAMILIES, MARKER_START

OUT = pathlib.Path(__file__).resolve().parents[2] / "game" / "data" / "maps"


class Grid:
    def __init__(self, w: int, h: int, fill: str = ".") -> None:
        self.w, self.h = w, h
        self.g = [[fill] * w for _ in range(h)]

    def set(self, x: int, z: int, ch: str) -> None:
        if 0 <= x < self.w and 0 <= z < self.h:
            self.g[z][x] = ch

    def get(self, x: int, z: int) -> str:
        return self.g[z][x] if 0 <= x < self.w and 0 <= z < self.h else " "

    def rect(self, x0: int, z0: int, x1: int, z1: int, ch: str) -> None:
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, z, ch)

    def building(self, cx: int, cz: int, ch: str, size: int = 3) -> None:
        r = size // 2
        self.rect(cx - r, cz - r, cx + r, cz + r, "h")
        self.set(cx, cz, ch)

    def line(self, x0: int, z0: int, x1: int, z1: int, ch: str, width: int = 1) -> None:
        steps = max(abs(x1 - x0), abs(z1 - z0)) or 1
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            z = round(z0 + (z1 - z0) * i / steps)
            for dx in range(width):
                for dz in range(width):
                    if self.get(x + dx, z + dz) not in "hHJVFK":
                        self.set(x + dx, z + dz, ch)

    def scatter(self, ch: str, count: int, rnd: random.Random, allowed: str = ".,", area=None) -> None:
        x0, z0, x1, z1 = area or (0, 0, self.w - 1, self.h - 1)
        placed = 0
        tries = 0
        while placed < count and tries < count * 50:
            tries += 1
            x, z = rnd.randint(x0, x1), rnd.randint(z0, z1)
            if self.get(x, z) in allowed:
                self.set(x, z, ch)
                placed += 1

    def save(self, name: str) -> None:
        OUT.mkdir(parents=True, exist_ok=True)
        text = "\n".join("".join(r) for r in self.g) + "\n"
        (OUT / name).write_text(text, encoding="utf-8", newline="\n")
        print(name, self.w, "x", self.h)


def village() -> None:
    """Region 1 – Vesnice Proměnných: tržiště se studnou, hostinec, kovárna, domy, potok s mostem."""
    rnd = random.Random(1)
    g = Grid(44, 32, ".")
    for z in range(g.h):
        for x in range(g.w):
            if rnd.random() < 0.25:
                g.set(x, z, ",")
            elif rnd.random() < 0.04:
                g.set(x, z, "*")
    # okraj: les
    for x in range(g.w):
        for z in (0, 1):
            g.set(x, z, rnd.choice("TYTkY"))
    for z in range(g.h):
        for x in (0, g.w - 1):
            g.set(x, z, rnd.choice("TYk"))
    for x in range(g.w):
        g.set(x, g.h - 1, rnd.choice("k|r"))
    # cesty
    g.line(2, 16, 42, 16, "=", 2)
    g.line(20, 2, 20, 30, "=", 2)
    # potok – kde křižuje cestu, vznikne dřevěný most
    for z in range(2, g.h - 1):
        x = 33 + round(1.5 * __import__("math").sin(z / 3.0))
        for dx in (0, 1):
            g.set(x + dx, z, "B" if g.get(x + dx, z) == "=" else "~")
    # tržiště (dlažba) se studnou a stánky
    g.rect(14, 10, 27, 22, "c")
    g.set(20, 16, "O")
    for (x, z) in [(16, 12), (24, 12), (16, 20), (24, 20)]:
        g.set(x, z, "M")
    for (x, z, ch) in [(15, 14, "u"), (25, 14, "x"), (15, 18, "x"), (25, 18, "u"), (26, 18, "u"), (14, 20, "l"),
                       (27, 12, "l"), (18, 22, "f"), (23, 10, "f")]:
        g.set(x, z, ch)
    # stavby
    g.building(11, 12, "V")      # hostinec
    g.building(11, 20, "F")      # kovárna
    g.building(29, 12, "J")
    g.building(29, 21, "H")
    g.building(6, 6, "H")
    g.building(14, 5, "J")
    g.building(26, 5, "H")
    g.building(6, 26, "J")
    g.building(14, 27, "H")
    g.building(26, 27, "J")
    g.building(39, 8, "H")
    g.building(39, 24, "J")
    # obelisk (fast travel) a dekorace
    g.set(36, 13, "o")
    for (x, z, ch) in [(9, 22, "z"), (8, 15, "y"), (9, 9, "C"), (31, 17, "n"), (22, 23, "n"), (4, 13, "|"), (4, 14, "|"),
                       (4, 15, "|"), (4, 18, "|"), (4, 19, "|"), (17, 7, "u"), (23, 25, "x"), (37, 26, "y")]:
        g.set(x, z, ch)
    g.scatter("T", 14, rnd, ".,", (2, 2, 41, 30))
    g.scatter("k", 18, rnd, ".,", (2, 2, 41, 30))
    g.scatter("r", 6, rnd, ".,", (2, 2, 41, 30))
    # NPC a hráč
    for (x, z, ch) in [(19, 14, "1"), (12, 22, "2"), (22, 18, "3"), (17, 13, "4"), (13, 14, "7")]:
        g.set(x, z, ch)
    # pekař u hostince, učitel v tréninkovém dvoře (západ) se třemi panáky, Oltář Sebe jižně od tržiště
    g.set(13, 9, "8")
    g.rect(2, 9, 8, 13, "=")
    for (x, z) in [(3, 10), (5, 9), (7, 10)]:
        g.set(x, z, "+")
    for x in range(2, 9):
        g.set(x, 8, "|") if g.get(x, 8) in ".,*" else None
    g.set(5, 12, "9")
    g.set(24, 24, "!")
    g.set(26, 10, chr(0xE172))         # porouchaný zvon (D-149)
    g.set(17, 11, "]")                 # nástěnka s výzvami (DESIGN_ONBOARDING §7)
    g.set(21, 17, "@")
    # bedny a brány (D-024)
    for (x, z, ch) in [(8, 24, "$"), (8, 25, "%"), (37, 22, "$"), (3, 28, "$")]:
        g.set(x, z, ch)
    g.set(19, 1, "#"); g.set(20, 1, "P"); g.set(21, 1, "#")          # brána pevnosti (aréna bosse)
    g.set(20, 2, "="); g.set(21, 2, "=")
    g.set(20, 31, "=")                                                 # cesta za město
    # slizové za potokem
    for (x, z) in [(38, 15), (40, 18), (38, 20)]:
        g.set(x, z, "S")
    g.save("village.txt")
    core = Grid(32, 32, ".")
    for z in range(core.h):
        core.g[z] = g.g[z][:core.w]
    village_walls(core, False)
    core.save("village_core.txt")


def village_walls(g: Grid, open_gates: bool) -> None:
    for x in range(32):
        for z in (1, 31):
            if g.get(x, z) != "P":
                g.set(x, z, "#")
    for z in range(2, 31):
        g.set(0, z, "#")
        g.set(31, z, "#")
    for x, z in ((0, 1), (31, 1), (0, 31), (31, 31)):
        g.set(x, z, "Q")
    if open_gates:
        g.set(31, 16, "\ue16b")
        g.set(20, 31, "\ue16b")


def forest() -> None:
    """Region 2 – Les Podmínek: hustý temný jehličnatý les, rozcestí, potok, runové kameny, vlci."""
    rnd = random.Random(2)
    g = Grid(40, 30, "d")
    for z in range(g.h):
        for x in range(g.w):
            r = rnd.random()
            if r < 0.42:
                g.set(x, z, rnd.choice("YYYTk"))
            elif r < 0.5:
                g.set(x, z, ".")
    # rozcestí: tři cesty se sbíhají na mýtině
    g.rect(16, 12, 24, 19, ".")
    g.line(20, 29, 20, 15, "=", 2)
    g.line(20, 15, 3, 4, "=", 2)
    g.line(21, 15, 37, 3, "=", 2)
    g.line(21, 16, 39, 22, "=", 2)
    # rozcestník = runový kámen uprostřed, kolem další
    g.set(20, 14, "N")
    for (x, z) in [(17, 13), (23, 18), (17, 18)]:
        g.set(x, z, "N")
    # potok s mosty
    for x in range(g.w):
        z = 23 + round(1.2 * __import__("math").sin(x / 4.0))
        for dz in (0, 1):
            if g.get(x, z + dz) == "=":
                g.set(x, z + dz, "B")
            else:
                g.set(x, z + dz, "~")
    g.scatter("R", 6, rnd, "d.")
    g.scatter("L", 6, rnd, "d.")
    g.scatter("X", 3, rnd, "d.", (2, 2, 37, 20))
    g.scatter("r", 10, rnd, "d.")
    g.set(18, 16, "o")
    g.set(20, 27, "@")
    g.set(18, 27, chr(0xE169))   # Adin cvičný golem
    # D-149: porouchaný most přes potok (zkratka) a zmatený strážný golem na mýtině
    bz = 23 + round(1.2 * __import__("math").sin(32 / 4.0))
    g.set(32, bz, chr(0xE173))
    g.set(32, bz + 1, chr(0xE175))
    g.set(23, 14, chr(0xE174))
    g.set(20, 29, "P")                                                 # zpět do vesnice
    for (x, z, ch) in [(5, 8, "%"), (34, 6, "^"), (27, 14, "&"), (9, 19, "$")]:
        g.set(x, z, ch)
    for (x, z) in [(10, 9), (29, 8), (32, 18), (8, 16)]:
        g.set(x, z, "v")
    for (x, z) in [(26, 12), (13, 20)]:
        g.set(x, z, "g")
    # Region 2 (M8, D-064): hraničářka, zvěd, dřevorubec, bylinkářka, poustevník a brána na mýtinu s Vlkem
    for (x, z, ch) in [(23, 26, "i"), (23, 21, "}"), (17, 17, ")"), (21, 12, "{"), (19, 10, "("), (38, 3, "P")]:
        g.set(x, z, ch)
    g.set(3, 4, "P")                                                   # do Smyčkových hor (Region 3, po Vlkovi)
    # Střežená truhla u odbočky na severozápad; stráže jsou v dosahu truhly.
    g.line(12, 10, 8, 10, "=", 1)
    g.rect(7, 9, 9, 11, ".")
    g.set(8, 10, "¤")
    g.set(7, 9, "v")
    g.save("forest.txt")


def boss_arena() -> None:
    """Aréna Strážce Typů: nádvoří staré pevnosti na okraji vesnice (hradby, věže, brána, pochodně)."""
    g = Grid(21, 16, "s")
    for z in range(g.h):
        for x in range(g.w):
            if (x + z) % 7 == 0:
                g.set(x, z, "c")
    for x in range(g.w):
        g.set(x, 0, "#")
        g.set(x, 1, "#")
    for z in range(g.h):
        g.set(0, z, "#")
        g.set(g.w - 1, z, "#")
    g.building(2, 2, "Q")
    g.building(18, 2, "Q")
    g.rect(9, 0, 11, 1, "#")
    g.set(10, 1, "P")
    g.set(9, 1, "#")
    g.set(11, 1, "#")
    for (x, z) in [(4, 5), (16, 5), (4, 11), (16, 11)]:
        g.set(x, z, "I")
    for (x, z) in [(7, 3), (13, 3), (2, 8), (18, 8), (2, 13), (18, 13)]:
        g.set(x, z, "t")
    for (x, z, ch) in [(3, 7, "N"), (17, 7, "N"), (6, 13, "x"), (14, 13, "u"), (1, 10, "W"), (19, 10, "W"),
                       (8, 4, "r"), (12, 12, "r"), (15, 4, "f"), (5, 4, "f")]:
        g.set(x, z, ch)
    g.set(10, 5, "G")
    g.set(10, 12, "@")
    for x in range(g.w):
        g.set(x, g.h - 1, "w")
    g.save("boss_r1.txt")


def prologue() -> None:
    """Prolog (DESIGN_ONBOARDING §3): věž mistryně Ady na kraji vesnice, terč, alchymistova dílna s krabičkami,
    Oltář Sebe a potok, kde se objeví první slizové. Cesta na jih vede do Vesnice Proměnných."""
    rnd = random.Random(7)
    g = Grid(26, 21, ".")
    for z in range(g.h):
        for x in range(g.w):
            if rnd.random() < 0.25:
                g.set(x, z, ",")
    for x in range(g.w):
        g.set(x, 0, rnd.choice("TYk"))
        g.set(x, g.h - 1, rnd.choice("TYk"))
    for z in range(g.h):
        g.set(0, z, rnd.choice("TYk"))
        g.set(g.w - 1, z, rnd.choice("TYk"))
    g.building(13, 3, "Q")                    # Adina věž
    g.rect(11, 5, 15, 8, "c")                 # dlažba před věží
    g.line(13, 9, 13, 19, "=", 1)              # cesta k potoku a do vesnice
    g.rect(10, 9, 16, 12, "=")                 # cvičiště s terčem
    g.set(13, 11, "+")                         # terč (cvičný panák)
    # alchymistova dílna: „krabičky“ se štítky (proměnné)
    g.rect(3, 6, 8, 10, "p")
    for (x, z, ch) in [(4, 7, "x"), (5, 7, "x"), (6, 7, "u"), (4, 9, "x"), (7, 9, "u"), (8, 6, "l"), (3, 10, "n")]:
        g.set(x, z, ch)
    g.set(20, 8, "!")                          # Oltář Sebe
    g.rect(18, 7, 22, 9, "c")
    g.set(20, 8, "!")
    for x in range(1, g.w - 1):                # potok (most na cestě)
        g.set(x, 15, "B" if x == 13 else "~")
    for (x, z, ch) in [(9, 4, "T"), (17, 4, "Y"), (2, 13, "k"), (23, 12, "T"), (21, 17, "T"), (4, 18, "Y"),
                       (16, 13, "r"), (8, 13, "k"), (19, 3, "N"), (7, 3, "l"), (18, 5, "l")]:
        g.set(x, z, ch)
    g.scatter("k", 8, rnd, ".,", (2, 16, 23, 19))
    g.set(13, 6, "0")                          # mistryně Ada před dveřmi
    g.set(10, 5, "@")
    g.set(13, g.h - 1, "P")                    # cesta do vesnice
    g.set(13, g.h - 2, "=")
    g.save("prologue.txt")


def boss_arena_forest() -> None:
    """Mýtina Dvouhlavého Vlka (Region 2): rozložení arény Strážce, ale místo hradeb les a kameny."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"#": "Y", "w": "Y", "h": "d", "Q": "T", "s": ".", "c": "=", "I": "R", "f": "k", "t": "L", "W": "k", "x": "r", "u": "r"}
    (OUT / "boss_r2.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def mountains() -> None:
    """Region 3 – Smyčkové hory: kamenité svahy, serpentina vzhůru, horské jezero, důl, golemové."""
    rnd = random.Random(3)
    g = Grid(40, 30, ",")
    for z in range(g.h):
        for x in range(g.w):
            r = rnd.random()
            if r < 0.22 + 0.012 * (g.h - z):      # nahoře víc skal
                g.set(x, z, rnd.choice("RRrrY"))
            elif r < 0.5:
                g.set(x, z, ".")
    # serpentina: cesta se klikatí zdola nahoru (smyčka!)
    for (x0, z0, x1, z1) in [(20, 28, 20, 24), (20, 24, 6, 24), (6, 24, 6, 17), (6, 17, 33, 17), (33, 17, 33, 10),
                             (33, 10, 10, 10), (10, 10, 10, 4), (10, 4, 30, 4), (30, 4, 30, 1)]:
        g.line(x0, z0, x1, z1, "c", 2)
    g.rect(14, 19, 26, 22, ".")                 # tábořiště pastevce
    g.rect(2, 6, 7, 9, "_")                     # vchod do dolu (písek, suť)
    g.rect(24, 12, 30, 15, "~")                 # horské jezero
    g.set(27, 12, "B"); g.set(27, 13, "B")
    g.scatter("N", 4, rnd, ".,", (2, 2, 37, 27))
    g.scatter("X", 4, rnd, ".,", (2, 2, 37, 27))
    g.scatter("L", 5, rnd, ".,")
    g.set(20, 26, "@")
    g.set(20, 29, "P")                                                 # zpět do lesa
    g.set(30, 0, "P")                                                  # aréna Lavinového Golema
    g.line(33, 17, 38, 17, "c", 2)
    g.set(39, 17, "P")                                                 # do Města Funkcí (Region 4, po Golemovi)
    for (x, z, ch) in [(22, 25, "?"), (5, 8, "<"), (18, 20, ">"), (12, 9, ";"), (28, 3, ":")]:
        g.set(x, z, ch)                         # mudrc, horník, pastevkyně, stavitel mostu, strážce průsmyku
    for (x, z, ch) in [(3, 15, "$"), (36, 6, "%"), (15, 2, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(14, 14), (35, 20), (25, 7)]:
        g.set(x, z, "j")
    for (x, z) in [(9, 21), (30, 22), (4, 12), (22, 8)]:
        g.set(x, z, "b")
    g.line(14, 17, 14, 13, "c", 1)
    g.rect(13, 12, 15, 13, "c")
    g.set(14, 13, "¤")
    g.set(13, 12, "b")
    g.save("mountains.txt")


def boss_arena_mountain() -> None:
    """Svah Lavinového Golema (Region 3): rozložení arény Strážce, místo hradeb skály."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"#": "R", "w": "R", "h": "r", "Q": "R", "s": ",", "c": "c", "I": "R", "f": "r", "t": "L", "W": "r", "x": "r", "u": "r", "N": "X"}
    (OUT / "boss_r3.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def city() -> None:
    """Region 4 – Město Funkcí: dlážděné ulice, cechy (každý dům = funkce), náměstí se studnou, Velká knihovna."""
    rnd = random.Random(4)
    g = Grid(40, 30, ".")
    for z in range(g.h):
        for x in range(g.w):
            if rnd.random() < 0.2:
                g.set(x, z, ",")
    for x in range(g.w):
        g.set(x, 0, "#"); g.set(x, 1, "#")
        g.set(x, g.h - 1, "w")
    for z in range(g.h):
        g.set(0, z, "#"); g.set(g.w - 1, z, "#")
    # ulice: hlavní třída sever–jih, příčné ulice
    g.line(20, 2, 20, 28, "c", 2)
    g.line(2, 14, 37, 14, "c", 2)
    g.line(2, 22, 37, 22, "c", 2)
    g.rect(15, 10, 26, 18, "s")                 # náměstí
    g.set(20, 14, "O")
    # Velká knihovna na severu (aréna Archiváře je uvnitř)
    g.building(20, 5, "K", 5)
    g.set(20, 2, "P")
    for (x, z) in [(17, 8), (23, 8)]:
        g.set(x, z, "I")
    # cechy
    for (x, z, ch) in [(8, 7, "J"), (32, 7, "H"), (8, 18, "V"), (32, 18, "F"), (8, 26, "H"), (32, 26, "J"), (14, 26, "J"), (26, 26, "H")]:
        g.building(x, z, ch)
    for (x, z, ch) in [(16, 11, "M"), (24, 11, "M"), (16, 17, "l"), (25, 17, "l"), (12, 13, "u"), (28, 15, "x"), (17, 21, "n"), (23, 23, "n")]:
        g.set(x, z, ch)
    g.scatter("A", 10, rnd, ".,", (2, 2, 37, 27))
    g.scatter("k", 10, rnd, ".,", (2, 2, 37, 27))
    g.set(20, 27, "@")
    g.set(20, 29, "P")                                                 # zpět do hor
    g.set(0, 14, "P"); g.set(1, 14, "c")                               # do Bažiny Polí (Region 5, po Archiváři)
    # knihovnice, písař, alchymistka, posel, architekt (znaky - / [ \\ `)
    for (x, z, ch) in [(22, 12, "-"), (11, 15, "/"), (29, 13, "["), (18, 24, "\\"), (27, 21, "`")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(4, 4, "$"), (36, 4, "%"), (3, 27, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(5, 11), (35, 11), (12, 24)]:
        g.set(x, z, "e")
    g.save("city.txt")


def boss_arena_library() -> None:
    """Síň Archiváře (Region 4): rozložení arény Strážce, místo věží regály (pilíře) a runové kameny."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"Q": "I", "h": "s", "W": "q"}
    (OUT / "boss_r4.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def swamp() -> None:
    """Region 5 – Bažina Polí: bláto a tůně, dřevěné lávky v řadách (pole!), mrtvé stromy, rákosí, slizové."""
    rnd = random.Random(5)
    g = Grid(40, 30, "m")
    for z in range(g.h):
        for x in range(g.w):
            r = rnd.random()
            if r < 0.18:
                g.set(x, z, "~")
            elif r < 0.30:
                g.set(x, z, rnd.choice("kkA"))
            elif r < 0.45:
                g.set(x, z, "d")
    # lávky: hlavní řada a „indexované“ odbočky
    g.line(39, 14, 2, 14, "p", 2)
    for x in (6, 13, 20, 27, 34):
        g.line(x, 14, x, 4, "p", 1)
        g.line(x, 15, x, 25, "p", 1)
    g.rect(16, 3, 24, 6, "d")                    # ostrůvek čarodějnice
    g.rect(28, 22, 36, 26, "d")                  # přístaviště převozníka
    g.set(38, 14, "@")
    g.set(39, 14, "P")                                                  # zpět do města
    g.set(20, 0, "P"); g.set(20, 1, "p"); g.set(20, 2, "p")             # tůň Hydry
    g.line(20, 25, 20, 28, "p", 1)
    g.set(20, 29, "P")                                                  # do Propasti Ukazatelů (Region 6, po Hydře)
    for (x, z, ch) in [(21, 5, "á"), (7, 12, "é"), (26, 16, "í"), (33, 24, "ó"), (13, 20, "ú")]:
        g.set(x, z, ch)                         # čarodějnice, rybář, obchodník, převozník, runař
    for (x, z, ch) in [(3, 6, "$"), (35, 4, "%"), (4, 27, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(10, 8), (30, 9), (17, 22), (24, 18)]:
        g.set(x, z, "S")
    for (x, z) in [(5, 20), (37, 10)]:
        g.set(x, z, "U")
    g.line(27, 20, 30, 20, "p", 1)
    g.rect(29, 19, 31, 21, "d")
    g.set(30, 20, "¤")
    g.set(29, 19, "U")
    g.set(31, 21, "S")
    for x, z in [(37, 16), (33, 13), (25, 16), (21, 13), (14, 16), (9, 13)]:
        g.set(x, z, "t")                   # světla na okrajích hlavní lávky a u obchodníka
    g.save("swamp.txt")


def boss_arena_swamp() -> None:
    """Tůň Hydry (Region 5): rozložení arény Strážce, místo hradeb bláto a rákosí."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"#": "k", "w": "k", "h": "~", "Q": "A", "s": "m", "c": "p", "I": "A", "f": "k", "t": "L", "W": "k", "x": "r", "u": "r", "N": "X"}
    (OUT / "boss_r5.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def abyss() -> None:
    """Region 6 – Propast Ukazatelů: kamenné římsy nad temnou propastí, lávky (ukazatele) přes prázdno, krystaly paměti."""
    rnd = random.Random(6)
    g = Grid(40, 30, "~")                       # propast (temná voda = prázdno)
    # římsy: ostrovy kamenné podlahy
    for (x0, z0, x1, z1) in [(14, 0, 26, 6), (2, 6, 13, 12), (26, 7, 37, 13), (3, 18, 15, 25), (25, 17, 37, 24), (15, 25, 25, 29), (16, 12, 24, 17)]:
        g.rect(x0, z0, x1, z1, "s")
    # lávky přes propast – každá „ukazuje“ na jinou římsu
    for (x0, z0, x1, z1) in [(20, 6, 20, 12), (13, 9, 16, 14), (26, 10, 24, 14), (15, 21, 17, 16), (25, 20, 23, 16), (20, 17, 20, 25)]:
        g.line(x0, z0, x1, z1, "p", 1)
    # okraje říms: zdi, sloupy, pochodně, řetězy, pavučiny, krystaly
    g.scatter("r", 10, rnd, "s")
    g.scatter("X", 7, rnd, "s")
    g.scatter("W", 5, rnd, "s")
    for (x, z) in [(14, 1), (26, 1), (2, 7), (13, 7), (37, 8), (26, 13), (3, 24), (15, 19), (37, 23), (25, 18)]:
        g.set(x, z, "I")
    for (x, z) in [(16, 1), (24, 1), (5, 6), (33, 7), (6, 18), (34, 17), (17, 26), (23, 26)]:
        g.set(x, z, "t")
    for (x, z) in [(9, 12), (30, 13), (11, 25)]:
        g.set(x, z, "q")
    g.set(20, 0, "P")                                                   # zpět do bažiny
    g.set(20, 2, "@")
    g.set(20, 29, "P"); g.set(20, 28, "c")                              # síň Stínu Dangling
    g.set(38, 10, "p"); g.set(39, 10, "P")                              # do Citadely Tříd (Region 7, po Stínu)
    for (x, z, ch) in [(22, 4, "ě"), (7, 9, "š"), (31, 10, "č"), (9, 21, "ř"), (31, 20, "ž")]:
        g.set(x, z, ch)                         # strážkyně, kartograf, kovářka, sběratel, lampář
    for (x, z, ch) in [(3, 11, "$"), (36, 12, "%"), (4, 19, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(11, 8), (33, 11), (6, 23), (29, 22), (18, 14)]:
        g.set(x, z, "e")
    for (x, z) in [(28, 19), (12, 20)]:
        g.set(x, z, "b")
    g.save("abyss.txt")


def boss_arena_abyss() -> None:
    """Síň Stínu Dangling (Region 6): rozložení arény Strážce, místo hradeb zdi kobky, uprostřed krystaly."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"#": "D", "w": "D", "h": "~", "Q": "I", "c": "s", "f": "W", "W": "q", "x": "X", "u": "r"}
    (OUT / "boss_r6.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def citadel() -> None:
    """Region 7 – Citadela Tříd: hradby, nádvoří, cvičiště s figurínami, zbrojnice, kaple a donjon s trůnním sálem."""
    rnd = random.Random(7)
    g = Grid(40, 30, ".")
    g.scatter(",", 140, rnd, ".")
    g.scatter("T", 14, rnd, ".,", (0, 0, 39, 29))
    # hradby
    for x in range(5, 39):
        g.set(x, 2, "#"); g.set(x, 28, "#")
    for z in range(2, 29):
        g.set(5, z, "#"); g.set(38, z, "#")
    for (x, z) in [(5, 2), (38, 2), (5, 28), (38, 28)]:
        g.set(x, z, "Q")
    g.rect(6, 3, 37, 27, "c")                   # nádvoří
    g.line(0, 15, 5, 15, "c", 1)
    g.set(5, 15, "E")                           # brána na západě
    g.set(0, 15, "P")                           # zpět do Propasti
    g.set(38, 22, "E"); g.set(39, 22, "P")      # východní branka do Věže Šablon (Region 8, po Rytíři)
    g.set(2, 15, "@")
    # donjon s trůnním sálem (aréna Rytíře Dědičnosti)
    g.building(21, 6, "K", 4)
    g.set(21, 3, "P")
    g.line(21, 4, 21, 9, "c", 1)
    for (x, z) in [(18, 10), (24, 10)]:
        g.set(x, z, "f")
    # cvičiště, zbrojnice, kaple, stáje
    g.rect(8, 18, 16, 25, "_")
    for (x, z) in [(10, 20), (13, 20), (10, 23), (13, 23)]:
        g.set(x, z, "+")
    g.building(31, 7, "F")
    g.building(32, 22, "J")
    g.building(10, 7, "H")
    g.set(26, 16, "O")
    for (x, z) in [(7, 4), (36, 4), (7, 26), (36, 26), (15, 15), (28, 13)]:
        g.set(x, z, "t")
    g.scatter("k", 8, rnd, "c", (6, 3, 37, 27))
    # kastelánka, panoš, zbrojíř, hlasatel, učenec (znaky ů ý ť ď ň)
    for (x, z, ch) in [(23, 12, "ů"), (12, 17, "ý"), (30, 11, "ť"), (20, 21, "ď"), (31, 19, "ň")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(36, 14, "$"), (7, 10, "%"), (36, 27, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(3, 5), (2, 25), (35, 24)]:
        g.set(x, z, "a")
    g.save("citadel.txt")


def boss_arena_citadel() -> None:
    """Trůnní sál Rytíře Dědičnosti (Region 7): rozložení arény Strážce, prapory místo pavučin, sloupy místo věží."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"Q": "I", "h": "s", "W": "f", "x": "t"}
    (OUT / "boss_r7.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def tower() -> None:
    """Region 8 – Věž Šablon: kamenné prostranství kolem věže, kruhy runových kamenů (šablony), krystaly, sloupy."""
    rnd = random.Random(8)
    g = Grid(40, 30, ".")
    g.scatter(",", 120, rnd, ".")
    g.scatter("Y", 18, rnd, ".,", (0, 0, 39, 29))
    g.rect(4, 3, 35, 26, "s")                   # prostranství
    g.line(0, 15, 4, 15, "c", 1)
    g.set(0, 15, "P")                           # zpět do Citadely
    g.set(2, 15, "@")
    # věž uprostřed severu, vstup na vrchol (aréna Generického Mága)
    g.building(20, 6, "K", 5)
    g.set(20, 2, "P")
    g.line(20, 3, 23, 3, "s", 1)
    g.line(20, 26, 20, 28, "c", 1)
    g.set(20, 29, "P")                          # sestup do Jádra (finále 1. dějství, po Mágovi)
    # kruhy runových kamenů – stejný tvar, jiný obsah (šablony)
    for (cx, cz) in [(10, 12), (30, 12), (10, 22), (30, 22)]:
        for (dx, dz) in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            g.set(cx + dx, cz + dz, "N")
        g.set(cx, cz, "X")
    for (x, z) in [(15, 9), (25, 9), (15, 18), (25, 18), (6, 5), (33, 5), (6, 25), (33, 25)]:
        g.set(x, z, "I")
    for (x, z) in [(17, 10), (23, 10), (5, 15), (34, 15)]:
        g.set(x, z, "t")
    g.scatter("k", 8, rnd, "s", (4, 3, 35, 26))
    # arcimág, učeň, zaklínačka, kovář golemů, věštkyně (znaky à è ì ò ù)
    for (x, z, ch) in [(22, 11, "à"), (13, 14, "è"), (27, 15, "ì"), (13, 24, "ò"), (27, 24, "ù")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(34, 4, "$"), (5, 25, "%"), (34, 25, "^")]:
        g.set(x, z, ch)
    for (x, z) in [(8, 4), (31, 8), (20, 21)]:
        g.set(x, z, "j")
    g.save("tower.txt")


def boss_arena_tower() -> None:
    """Vrchol Věže Šablon (Region 8): rozložení arény Strážce, krystaly a runové kameny."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"Q": "X", "h": "s", "W": "N", "x": "t"}
    (OUT / "boss_r8.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def core() -> None:
    """Finále 1. dějství – Jádro: prastarý podzemní chrám, síně ze zdí kobky, sarkofágy, oltáře, runy a krystaly."""
    rnd = random.Random(9)
    g = Grid(40, 30, "D")
    g.rect(16, 0, 24, 5, "s")                   # vstupní síň
    g.rect(3, 6, 36, 23, "s")                   # hlavní chrám
    g.rect(15, 24, 25, 29, "s")                 # předsíň Jádra
    g.set(20, 0, "P")                           # zpět k Věži Šablon
    g.set(20, 2, "@")
    g.set(20, 29, "P"); g.set(20, 28, "c")      # Jádro (aréna Undefined Behavior)
    g.set(37, 16, "P"); g.set(36, 16, "c")      # k Bráně Překladače (2. dějství, po Undefined Behavior)
    # vnitřní zdi dělí chrám na síně (výjimky letí ze síně do síně)
    for x in range(3, 37):
        if x not in (9, 10, 19, 20, 21, 29, 30):
            g.set(x, 14, "D")
    for z in range(6, 24):
        if z not in (10, 11, 18, 19):
            g.set(12, z, "D"); g.set(27, z, "D")
    for (x, z) in [(6, 8), (33, 8), (6, 20), (33, 20), (17, 9), (23, 9), (17, 19), (23, 19)]:
        g.set(x, z, "I")
    for (x, z) in [(5, 11), (34, 11), (5, 17), (34, 17)]:
        g.set(x, z, "Z")
    g.set(20, 11, "!")
    for (x, z) in [(14, 7), (25, 7), (14, 21), (25, 21), (18, 2), (22, 2), (17, 26), (23, 26)]:
        g.set(x, z, "t")
    g.scatter("X", 6, rnd, "s", (3, 6, 36, 23))
    g.scatter("W", 6, rnd, "s", (3, 6, 36, 23))
    g.scatter("N", 4, rnd, "s", (3, 6, 36, 23))
    # strážce Jádra, poutník, ladička, kronikář, hlídka (znaky ô â ê î û)
    for (x, z, ch) in [(22, 4, "ô"), (7, 9, "â"), (31, 10, "ê"), (8, 18, "î"), (31, 19, "û")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(4, 7, "%"), (35, 22, "^"), (24, 27, "&")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(10, 8, "e"), (29, 8, "e"), (16, 16, "j"), (24, 17, "a"), (5, 22, "e"), (34, 15, "b")]:
        g.set(x, z, ch)
    g.save("core.txt")


def boss_arena_core() -> None:
    """Jádro (aréna Undefined Behavior): rozložení arény Strážce, zdi kobky, krystaly, runy a oltáře."""
    text = (OUT / "boss_r1.txt").read_text(encoding="utf-8")
    swap = {"#": "D", "w": "D", "Q": "X", "h": "~", "W": "N", "x": "t", "c": "s", "u": "Z"}
    (OUT / "boss_r9.txt").write_text("".join(swap.get(ch, ch) for ch in text), encoding="utf-8", newline="\n")


def compiler_gate() -> None:
    """2. dějství – Brána Překladače: obří brána v hradbách, Kovárna Překladače, nádvoří s věží spojovače."""
    rnd = random.Random(10)
    g = Grid(40, 30, ".")
    g.scatter(",", 110, rnd, ".")
    g.scatter("R", 16, rnd, ".,", (0, 0, 39, 29))
    g.rect(3, 4, 36, 25, "c")                   # nádvoří
    for x in range(3, 37):
        g.set(x, 3, "#")
    g.set(19, 3, "E"); g.set(20, 3, "E"); g.set(21, 3, "E")   # Brána (dál do Města Hlaviček)
    g.set(20, 2, "c"); g.set(20, 1, "c"); g.set(20, 0, "P")   # do Města Hlaviček (po zkoušce Brány)
    for (x, z) in [(18, 3), (22, 3), (3, 3), (36, 3)]:
        g.set(x, z, "Q")
    g.line(0, 16, 3, 16, "c", 1)
    g.set(0, 16, "P")                           # zpět do Jádra
    g.set(2, 16, "@")
    g.building(9, 9, "F", 4)                    # Kovárna Překladače
    g.building(31, 9, "K")                      # věž spojovače
    g.building(9, 21, "H")                      # tlumočnice
    g.building(31, 21, "J")                     # kurýrní stanice
    g.set(20, 14, "O")                          # studna uprostřed nádvoří
    for (x, z) in [(14, 7), (26, 7), (14, 19), (26, 19), (5, 5), (34, 5)]:
        g.set(x, z, "t")
    g.scatter("k", 8, rnd, "c", (3, 4, 36, 25))
    # strážkyně brány, kovář překladače, tlumočnice, spojovač, kurýr (znaky ä ö ü ë ï)
    for (x, z, ch) in [(20, 5, "ä"), (12, 12, "ö"), (12, 18, "ü"), (28, 12, "ë"), (28, 18, "ï")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(35, 24, "$"), (4, 24, "%")]:
        g.set(x, z, ch)
    g.save("compiler_gate.txt")


def headers_city() -> None:
    """2. dějství – Město Hlaviček: čtvrti jako soubory (bloky domů), mezi nimi ulice (#include), most přes řeku."""
    rnd = random.Random(11)
    g = Grid(40, 30, ".")
    g.scatter(",", 90, rnd, ".")
    g.rect(0, 13, 39, 15, "c")                  # hlavní třída
    g.rect(18, 0, 21, 29, "c")                  # příčná ulice
    for x in range(0, 40):
        g.set(x, 21, "~")                       # řeka
    g.rect(18, 21, 21, 21, "=")                 # most
    g.set(20, 29, "P")                          # zpět k Bráně Překladače
    g.set(39, 14, "P")                          # do Skladů STL (po zkoušce města)
    g.set(20, 27, "@")
    # čtvrti (soubory): bloky domů
    for (x, z, kind) in [(5, 4, "H"), (11, 4, "H"), (28, 4, "J"), (34, 4, "H"), (5, 9, "J"), (34, 9, "H"),
                         (5, 18, "H"), (11, 18, "J"), (28, 18, "H"), (34, 18, "J"), (8, 25, "H"), (31, 25, "J")]:
        g.building(x, z, kind)
    g.building(26, 9, "K")                      # radnice
    g.set(14, 14, "O")
    for (x, z) in [(17, 12), (22, 12), (17, 16), (22, 16), (2, 12), (37, 16)]:
        g.set(x, z, "t")
    g.scatter("T", 10, rnd, ".,", (0, 22, 39, 29))
    # starostka, notářka, strážný, mostař, zeměměřička (znaky ç ñ ł ő ű)
    for (x, z, ch) in [(23, 11, "ç"), (8, 12, "ñ"), (16, 6, "ł"), (22, 19, "ő"), (32, 15, "ű")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(2, 16, "$"), (37, 12, "%")]:
        g.set(x, z, ch)
    g.save("headers_city.txt")


def warehouses() -> None:
    """2. dějství – Sklady STL: řady skladišť (kontejnery) kolem dlážděného dvora, bedny, sudy a vozíky."""
    rnd = random.Random(12)
    g = Grid(40, 30, "d")
    g.rect(0, 13, 39, 15, "c")                  # hlavní cesta od Města Hlaviček
    g.set(0, 14, "P")                           # zpět do Města Hlaviček
    g.line(20, 27, 20, 28, "c", 1)
    g.set(20, 29, "P")                          # do Kovárny Paměti (po zkoušce Skladů)
    g.set(2, 14, "@")
    for z in (3, 9, 19, 25):
        for x in (6, 13, 26, 33):
            g.building(x, z, "J" if (x + z) % 2 else "H")
    g.rect(17, 4, 22, 26, "c")                  # dvůr výdejny
    g.scatter("$", 6, rnd, "d", (2, 2, 37, 27))
    g.scatter("%", 4, rnd, "d", (2, 2, 37, 27))
    for (x, z) in [(16, 12), (23, 12), (16, 16), (23, 16), (3, 3), (36, 26)]:
        g.set(x, z, "t")
    g.set(20, 8, "O")
    # správkyně, písař, výdejčí, účetní (znaky ğ ş ţ ŕ)
    for (x, z, ch) in [(20, 11, "ğ"), (10, 16, "ş"), (21, 21, "ţ"), (30, 12, "ŕ")]:
        g.set(x, z, ch)
    g.save("warehouses.txt")


def memory_forge() -> None:
    """2. dějství – Kovárna Paměti: kamenná plošina mezi proudy lávy (voda ~ v rudém světle), výhně, kovadliny, sklady rudy."""
    rnd = random.Random(13)
    g = Grid(40, 30, "s")
    for z in range(30):
        for x in (0, 1, 38, 39):
            g.set(x, z, "~")
    for x in range(2, 38):
        if x not in (19, 20, 21):
            g.set(x, 16, "~")                   # lávový kanál, přes něj most
    g.rect(19, 16, 21, 16, "=")
    g.set(20, 0, "P")                           # zpět do Skladů STL
    g.set(20, 2, "@")
    for (x, z, kind) in [(8, 6, "F"), (31, 6, "F"), (8, 23, "J"), (31, 23, "H")]:
        g.building(x, z, kind)
    g.building(20, 24, "K", 4)                  # dílna mistra
    g.line(23, 27, 37, 27, "c", 1)
    g.set(37, 28, "c")
    g.set(37, 29, "P")                          # na Soud Výjimek (po zkoušce Kovárny)
    g.scatter("r", 14, rnd, "s", (2, 2, 37, 28))
    g.scatter("X", 6, rnd, "s", (2, 2, 37, 28))
    for (x, z) in [(14, 4), (25, 4), (14, 12), (25, 12), (14, 20), (25, 20)]:
        g.set(x, z, "t")
    # mistr kovář, tavič, klenotnice, zkoušeč (znaky ŧ ŋ đ ħ)
    for (x, z, ch) in [(20, 19, "ŧ"), (12, 9, "ŋ"), (28, 10, "đ"), (13, 21, "ħ")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(35, 3, "$"), (4, 27, "%")]:
        g.set(x, z, ch)
    for (x, z) in [(30, 13), (9, 13)]:
        g.set(x, z, "j")
    g.save("memory_forge.txt")


def court() -> None:
    """2. dějství – Soud Výjimek: soudní budova (keep) na kopci, nádvoří se sloupy, lavice pro svědky, prapory."""
    rnd = random.Random(14)
    g = Grid(40, 30, ".")
    g.scatter(",", 80, rnd, ".")
    g.rect(18, 0, 21, 22, "c")                  # cesta od Kovárny nahoru k soudu
    g.set(20, 0, "P")                           # zpět do Kovárny Paměti
    g.set(20, 2, "@")
    g.rect(30, 14, 39, 14, "c")
    g.set(39, 14, "P")                          # do Dílny Nástrojů (po zkoušce Soudu)
    g.rect(10, 12, 29, 21, "s")                 # nádvoří
    g.building(20, 24, "K", 5)                  # soudní budova
    for x in (11, 15, 24, 28):
        for z in (13, 20):
            g.set(x, z, "I")
    for (x, z) in [(13, 16), (14, 16), (25, 16), (26, 16)]:
        g.set(x, z, "n")
    for (x, z) in [(17, 12), (22, 12), (17, 21), (22, 21)]:
        g.set(x, z, "f")
    g.set(23, 10, "]")
    for (x, z, kind) in [(5, 6, "H"), (34, 6, "J"), (5, 25, "J"), (34, 25, "H")]:
        g.building(x, z, kind)
    g.scatter("T", 14, rnd, ".,", (0, 0, 39, 29))
    for (x, z) in [(17, 4), (22, 4), (17, 9), (22, 9)]:
        g.set(x, z, "l")
    # soudkyně, zapisovatel, advokát, soudní sluha (znaky ĉ ĝ ĥ ĵ)
    for (x, z, ch) in [(20, 19, "ĉ"), (13, 14, "ĝ"), (26, 14, "ĥ"), (16, 18, "ĵ")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(3, 15, "$"), (36, 15, "%")]:
        g.set(x, z, ch)
    g.save("court.txt")


def tool_workshop() -> None:
    """2. dějství – Dílna Nástrojů: dlážděný dvůr s dílnami (kovárna, stroje), vozíky, bedny a soudky, ponk s nástroji."""
    rnd = random.Random(15)
    g = Grid(40, 30, "c")
    g.scatter("s", 120, rnd, "c")
    g.set(0, 14, "P")                           # zpět k Soudu Výjimek
    g.set(2, 14, "@")
    g.rect(37, 13, 38, 15, "c")
    g.set(39, 14, "P")                          # do Akademie Moderního C++ (po zkoušce Dílny)
    for (x, z, kind) in [(7, 5, "F"), (19, 5, "F"), (31, 5, "J"), (7, 24, "H"), (31, 24, "F")]:
        g.building(x, z, kind)
    g.building(20, 23, "K", 5)                  # hlavní dílna mistryně
    for (x, z) in [(12, 10), (13, 10), (26, 18), (27, 18), (4, 18), (35, 12)]:
        g.set(x, z, "x")
    for (x, z) in [(14, 10), (25, 18), (5, 18), (36, 12), (11, 17)]:
        g.set(x, z, "u")
    for (x, z) in [(16, 14), (24, 9)]:
        g.set(x, z, "C")
    for (x, z) in [(10, 13), (29, 13), (10, 20), (29, 20)]:
        g.set(x, z, "l")
    g.set(22, 14, "O")
    g.set(18, 10, "]")
    # mistryně, mechanik, kontrolor, zkoušečka (znaky ŝ ŵ ŷ ź)
    for (x, z, ch) in [(20, 19, "ŝ"), (9, 9, "ŵ"), (30, 9, "ŷ"), (14, 20, "ź")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(37, 2, "$"), (2, 27, "%")]:
        g.set(x, z, ch)
    g.save("tool_workshop.txt")


def academy() -> None:
    """2. dějství – Akademie Moderního C++: zahrady s alejemi, hlavní budova (keep), věže kateder, knihovní pavilony."""
    rnd = random.Random(16)
    g = Grid(40, 30, ".")
    g.scatter(",", 90, rnd, ".")
    g.rect(0, 13, 39, 15, "s")                  # hlavní alej
    g.rect(18, 4, 21, 13, "s")
    g.set(0, 14, "P")                           # zpět do Dílny Nástrojů
    g.set(2, 14, "@")
    g.set(39, 14, "P")                          # do Síně Mistrů (po zkoušce Akademie)
    g.building(20, 4, "K", 5)                   # hlavní budova Akademie
    for (x, z) in [(6, 6), (33, 6), (6, 23), (33, 23)]:
        g.building(x, z, "Q", 3)                # věže kateder
    for (x, z, kind) in [(13, 22, "J"), (26, 22, "J")]:
        g.building(x, z, kind)
    for x in range(4, 37, 4):
        if x != 20:
            g.set(x, 12, "T")
        g.set(x, 16, "T")
    for (x, z) in [(17, 10), (22, 10)]:
        g.set(x, z, "f")
    g.set(20, 18, "O")
    for (x, z) in [(16, 18), (24, 18)]:
        g.set(x, z, "n")
    g.set(23, 11, "]")
    # děkanka, docent, studentka, zkoušející (znaky ǎ ǐ ǒ ǔ)
    for (x, z, ch) in [(20, 8, "ǎ"), (10, 14, "ǐ"), (15, 19, "ǒ"), (29, 14, "ǔ")]:
        g.set(x, z, ch)
    for (x, z, ch) in [(37, 2, "$"), (2, 27, "^")]:
        g.set(x, z, ch)
    g.save("academy.txt")


def council_hall() -> None:
    """2. dějství – Finále 2: Síň Mistrů. Velký sál se sloupořadím, koberec (cesta) k trůnu Rady, prapory a pochodně."""
    g = Grid(40, 30, "D")
    g.rect(2, 2, 37, 27, "s")                   # podlaha sálu
    g.rect(0, 13, 2, 15, "s")
    g.set(0, 14, "P")                           # zpět do Akademie
    g.set(3, 14, "@")
    g.rect(4, 14, 33, 14, "c")                  # koberec k Radě
    for x in range(6, 33, 4):
        g.set(x, 9, "I")
        g.set(x, 19, "I")
    for x in range(8, 33, 8):
        g.set(x, 3, "f")
        g.set(x, 26, "f")
    for (x, z) in [(3, 3), (36, 3), (3, 26), (36, 26), (30, 10), (30, 18)]:
        g.set(x, z, "t")
    g.rect(34, 11, 36, 17, "s")
    g.set(36, 14, "¶")                          # Tabule Mistrů (Režim Mistra po dohrání)
    for (x, z) in [(33, 11), (33, 17)]:
        g.set(x, z, "N")
    # velmistr Rady, mistrová Vela (znaky ȁ ȅ)
    for (x, z, ch) in [(33, 14, "ȁ"), (12, 17, "ȅ")]:
        g.set(x, z, ch)
    g.set(5, 25, "^")
    g.save("council_hall.txt")



# ---------------------------------------------------------------- velké mapy (D-121, open world)
# Ručně navržené jádro oblasti zůstane vlevo nahoře na stejných souřadnicích (portály, postavy, úkoly i testy
# platí dál) a kolem něj se vygeneruje divočina – plocha mapy je zhruba 10× větší. Do divočiny vedou cesty
# vyražené z pravého a dolního okraje jádra; v ní jsou tábory, ruiny, svatyně, jezera, bedny a nepřátelé.

SCALE = 3.2                                       # strana × 3,2 → plocha ≈ 10×
WALKABLE_GROUND = ".,*=csd_pm"
BLOCKING_CH = set("]¶#QKwDIHJVFhOM~xuCTYARoNZyzq!\ue197")

BIOMES = {
    # půda (vzory podle šumu), stromy/rostliny, kameny, voda, nepřátelé, hustota stromů
    "meadow":   {"ground": ".,.,.,", "trees": "TTkTAk", "rocks": "rrR", "water": 0.07, "foes": "SSbav", "density": 0.16, "farms": True},
    "forest":   {"ground": "dd.d,d", "trees": "YYTYkTA", "rocks": "rR", "water": 0.06, "foes": "vvgSb", "density": 0.42, "farms": False},
    "swamp":    {"ground": "mmdm.m", "trees": "AkkAT", "rocks": "rL", "water": 0.16, "foes": "SUbSU", "density": 0.22, "farms": False},
    "mountain": {"ground": ",,.,,_", "trees": "YYk", "rocks": "rRRrR", "water": 0.05, "foes": "jvgjv", "density": 0.14, "farms": False},
    "rocky":    {"ground": "__c,_.", "trees": "kY", "rocks": "rRRX", "water": 0.03, "foes": "ejjea", "density": 0.10, "farms": False},
}

REGION_BIOME = {
    "village": "meadow", "forest": "forest", "mountains": "mountain", "city": "meadow", "swamp": "swamp",
    "abyss": "rocky", "citadel": "meadow", "tower": "meadow", "compiler_gate": "meadow", "headers_city": "meadow",
    "warehouses": "forest", "memory_forge": "rocky", "court": "meadow", "tool_workshop": "rocky", "academy": "meadow",
}


def _noise(w: int, h: int, cell: int, rnd: random.Random):
    """Hladký šum 0–1 (bilineární interpolace náhodné mřížky) – lesy, louky a jezera tvoří souvislé plochy."""
    gw, gh = w // cell + 2, h // cell + 2
    grid = [[rnd.random() for _ in range(gw)] for _ in range(gh)]

    def at(x: int, z: int) -> float:
        fx, fz = x / cell, z / cell
        x0, z0 = int(fx), int(fz)
        tx, tz = fx - x0, fz - z0
        tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
        a = grid[z0][x0] * (1 - tx) + grid[z0][x0 + 1] * tx
        b = grid[z0 + 1][x0] * (1 - tx) + grid[z0 + 1][x0 + 1] * tx
        return a * (1 - tz) + b * tz
    return at


def _walkable(ch: str) -> bool:
    return ch != " " and ch not in BLOCKING_CH


## Ve Vesnici (začátek hry) jen slabí nepřátelé – slizové a brouci.
REGION_FOES = {"village": "SSbSU"}


def expand(name: str, seed: int) -> None:
    biome = dict(BIOMES[REGION_BIOME[name]])
    biome["foes"] = REGION_FOES.get(name, biome["foes"])
    rows = (OUT / name).with_suffix(".txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    cw, ch_ = max(len(r) for r in rows), len(rows)
    rnd = random.Random(seed)
    w, h = round(cw * SCALE), round(ch_ * SCALE)
    g = Grid(w, h, ".")
    terrain = _noise(w, h, 9, rnd)
    wood = _noise(w, h, 7, rnd)
    wet = _noise(w, h, 13, rnd)
    for z in range(h):
        for x in range(w):
            if x < cw and z < ch_:
                continue
            t = terrain(x, z)
            ground = biome["ground"][min(len(biome["ground"]) - 1, int(t * len(biome["ground"])))]
            c = ground
            if wet(x, z) < biome["water"]:
                c = "~"
            elif wood(x, z) > 1.0 - biome["density"] * 1.4 and rnd.random() < 0.72:
                c = rnd.choice(biome["trees"])
            elif rnd.random() < 0.025:
                c = rnd.choice(biome["rocks"])
            elif rnd.random() < 0.012 and ground in ".,":
                c = "*"
            g.set(x, z, c)
    for z, r in enumerate(rows):
        for x, c in enumerate(r):
            g.set(x, z, c)
    # okrajový val (hustý les / skály), aby divočina měla přirozený konec
    edge = biome["trees"][0] if REGION_BIOME[name] in ("forest", "meadow", "swamp") else "R"
    for x in range(w):
        for z in (h - 1, h - 2):
            if x >= cw or z >= ch_:
                g.set(x, z, edge)
    for z in range(h):
        for x in (w - 1, w - 2):
            if x >= cw or z >= ch_:
                g.set(x, z, edge)

    def carve(x: int, z: int, road: str = "=", core_ok: bool = False) -> None:
        if x < cw and z < ch_ and not core_ok:
            return                                  # ručně navržené jádro se nemění (kromě průchodu)
        c = g.get(x, z)
        if core_ok and not (c in BLOCKING_CH or c in ".,*d_m"):
            return                                  # postavy, bedny, portály a stavby v jádře nech být
        if c == "~":
            g.set(x, z, "B")
        elif c in "BP@" or c in "hHJVFK":
            return
        elif not _walkable(c) or c in ".,*d_m":
            g.set(x, z, road)

    def road(x0: int, z0: int, x1: int, z1: int) -> None:
        """Klikatá cesta: střídá kroky ve směru x a z s lehkým vychýlením."""
        x, z = x0, z0
        while (x, z) != (x1, z1):
            carve(x, z)
            if x != x1 and (z == z1 or rnd.random() < 0.55):
                x += 1 if x1 > x else -1
            else:
                z += 1 if z1 > z else -1
            if rnd.random() < 0.08:
                carve(x, z + 1)
        carve(x1, z1)

    # průchody z jádra: na pravém a dolním okraji najdi řádek / sloupec s průchozí buňkou blízko okraje
    gates = []
    for axis in ("x", "z"):
        span = ch_ if axis == "x" else cw
        for target in (span // 3, 2 * span // 3):
            done = False
            for k in sorted(range(3, span - 3), key=lambda k: abs(k - target)):
                for depth in range(1, 6):
                    cx, cz = (cw - depth, k) if axis == "x" else (k, ch_ - depth)
                    if _walkable(g.get(cx, cz)):
                        if all(abs((cz if axis == "x" else cx) - (gz if a == "x" else gx)) > 3 for gx, gz, a in gates if a == axis):
                            gates.append((cx, cz, axis))
                            done = True
                        break
                if done:
                    break
    # průchody: z buňky u okraje jádra ven, cesty pak začínají až za jádrem
    exits = []
    for (cx, cz, axis) in gates:
        if axis == "x":
            for x in range(cx, cw + 1):
                carve(x, cz, core_ok=True)
            exits.append((cw, cz))
        else:
            for z in range(cz, ch_ + 1):
                carve(cx, z, core_ok=True)
            exits.append((cx, ch_))
    # body zájmu v divočině (mimo jádro)
    pois = []
    def free_spot(margin: int):
        for _ in range(400):
            x, z = rnd.randint(4, w - 10), rnd.randint(4, h - 10)
            if x < cw + margin and z < ch_ + margin:
                continue
            if all(abs(x - px) + abs(z - pz) > 22 for px, pz, _ in pois):
                return x, z
        return None
    kinds = ["camp", "ruins", "shrine", "lake", "camp", "ruins", "grove", "farm" if biome["farms"] else "camp"]
    if name in CAMPS:
        kinds += ["war_camp", "war_camp"]
    for kind in kinds:
        spot = free_spot(6)
        if spot:
            pois.append((spot[0], spot[1], kind))
    war_camp = 0
    first_ruin = True
    for (px, pz, kind) in pois:
        for z in range(pz - 4, pz + 5):
            for x in range(px - 4, px + 5):
                if g.get(x, z) not in " " and (x >= cw or z >= ch_):
                    g.set(x, z, biome["ground"][0] if kind != "shrine" else "c")
        foe = biome["foes"]
        if kind == "war_camp":
            objective_markers = (0xE160, 0xE161) if CAMPS.index(name) % 2 == 0 else (0xE167, 0xE168)
            for dx, dz, tile in [(0, 0, "z"), (0, 1, chr(objective_markers[war_camp])), (-2, -2, "f"),
                                 (2, -2, "f"), (-3, 1, "t"), (3, 1, "t"), (1, -3, "C")]:
                g.set(px + dx, pz + dz, tile)
            start = MARKER_START + CAMPS.index(name) * len(FAMILIES) + war_camp * 4
            for index, (dx, dz) in enumerate([(-2, 0), (2, 0), (-2, 2), (2, 2)]):
                g.set(px + dx, pz + dz, chr(start + index))
            war_camp += 1
        elif kind == "camp":            # tábor lupičů / skřetů: ohniště z kamenů, vůz, bedny, sudy, stráž a bedna
            for (dx, dz, c) in [(0, 0, "z"), (-2, -2, "C"), (2, -2, "x"), (2, 2, "u"), (-2, 2, "x"), (1, 0, "$")]:
                g.set(px + dx, pz + dz, c)
            for (dx, dz) in [(-3, 0), (3, 1), (0, 3)]:
                g.set(px + dx, pz + dz, rnd.choice(biome["foes"] if name in REGION_FOES else ("ag" if REGION_BIOME[name] != "swamp" else "SU")))
        elif kind == "ruins":         # ruiny: zbytky zdí, runový kámen, kostlivci, železná bedna
            for d in range(-3, 4):
                if rnd.random() < 0.7:
                    g.set(px + d, pz - 3, "w")
                if rnd.random() < 0.7:
                    g.set(px - 3, pz + d, "w")
            g.set(px, pz, "N")
            g.set(px + 1, pz + 1, "%")
            if name in ("swamp", "abyss") and first_ruin:
                g.set(px, pz, chr(0xE162 if name == "swamp" else 0xE163))
                g.set(px + 1, pz + 1, biome["ground"][0])
                # Niky s kořistí jsou obklopené vodou. Přechod odemyká runa.
                for dx in (-1, 0, 1):
                    for dz in (-3, -2, -1):
                        g.set(px + dx, pz + dz, "~")
                g.set(px, pz - 2, "=")
                g.set(px, pz - 1, chr(0xE16A))
                if name == "swamp":       # D-153: zatopený ochoz se starým návodem, vystoupá po zamrazení přepadu
                    g.set(px + 3, pz - 2, chr(0xE178))
            first_ruin = False
            for (dx, dz) in [(2, -1), (-1, 2)]:
                g.set(px + dx, pz + dz, rnd.choice(biome["foes"]) if name in REGION_FOES else "e")
        elif kind == "shrine":        # svatyně: kruh krystalů kolem runového kamene, zlatá bedna, strážce
            for (dx, dz) in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
                g.set(px + dx, pz + dz, "X")
            g.set(px, pz, "N")
            g.set(px, pz + 1, "^")
            g.set(px + 3, pz, "j" if REGION_BIOME[name] in ("mountain", "rocky") else rnd.choice(foe))
        elif kind == "lake":          # jezero s mostkem a bednou na břehu
            for z in range(pz - 3, pz + 4):
                for x in range(px - 4, px + 5):
                    if (x - px) ** 2 / 16 + (z - pz) ** 2 / 9 <= 1:
                        g.set(x, z, "~")
            for x in range(px - 4, px + 5):
                g.set(x, pz, "B" if g.get(x, pz) == "~" else "=")
            g.set(px + 5, pz + 1, "$")
            g.set(px - 5, pz - 1, rnd.choice(foe))
        elif kind == "grove":         # mýtina se studnou a lavičkami – klidné místo
            g.set(px, pz, "O")
            for (dx, dz) in [(-2, 0), (2, 0)]:
                g.set(px + dx, pz + dz, "n")
            g.set(px, pz + 2, "l")
        elif kind == "farm":          # statek: dům, plot, kupky sena, sud
            g.building(px, pz - 1, rnd.choice("HJ"))
            for x in range(px - 4, px + 5):
                g.set(x, pz + 3, "|")
            for (dx, dz) in [(-3, 1), (3, 1), (-2, 2)]:
                g.set(px + dx, pz + dz, "y")
            g.set(px + 2, pz + 1, "u")
    if name in CAMPS and war_camp != 2:
        raise ValueError(f"{name} nemá místo na oba tábory")
    if name == "forest":
        trail = sorted([(px, pz) for px, pz, kind in pois if kind in ("war_camp", "shrine")])
        for i, (px, pz) in enumerate(trail):
            g.set(px, pz + 3, chr(0xE164 + i))
    # cesty: z průchodů jádra k bodům zájmu a mezi nimi (vše propojené)
    order = sorted(pois, key=lambda p: p[0] + p[1])
    starts = exits or [(cw, ch_ // 2)]
    for i, (px, pz, _) in enumerate(order):
        sx, sz = starts[i % len(starts)] if i < len(starts) else (order[i - 1][0], order[i - 1][1])
        road(sx, sz, px, pz + 4)
    # nepřátelé po divočině (smečky po 1–3)
    camp_centers = [(x, z) for x, z, kind in pois if kind == "war_camp"]
    packs = (w * h - cw * ch_) // 520
    for _ in range(packs):
        for _try in range(60):
            x, z = rnd.randint(3, w - 4), rnd.randint(3, h - 4)
            if (x < cw + 4 and z < ch_ + 4) or g.get(x, z) not in biome["ground"] + "*":
                continue
            if any((x - px) ** 2 + (z - pz) ** 2 < 100 for px, pz in camp_centers):
                continue
            kind = rnd.choice(biome["foes"])
            for k in range(rnd.randint(1, 3)):
                if g.get(x + k, z) in biome["ground"]:
                    g.set(x + k, z, kind)
            break
    # pár volných beden (dřevěné) a lucerny u cest
    g.scatter("$", 6, rnd, biome["ground"], (cw, 0, w - 3, h - 3))
    g.scatter("$", 4, rnd, biome["ground"], (0, ch_, cw, h - 3))
    if name == "village":
        village_walls(g, True)
        destinations = [(27, 55, "\ue180"), (74, 25, "\ue181"), (94, 79, "\ue182"), (128, 57, "\ue183")]
        for (start_x, start_z), (x, z, marker) in zip([(20, 31), (43, 16), (27, 55), (94, 79)], destinations):
            road(start_x, start_z, x, z)
            g.rect(x - 1, z - 1, x + 1, z + 1, "c")
            g.set(x, z, marker)
        g.set(30, 55, "b")
        g.set(32, 57, "b")
    if name in ("swamp", "abyss"):    # D-152: světluška – nora a hnízdo daleko od sebe, mezi nimi světelná stopa
        calm = [(px, pz) for px, pz, kind in pois if kind in ("grove", "lake", "shrine", "farm", "camp")]
        if len(calm) >= 2:
            den = calm[0]
            nest = max(calm[1:], key=lambda p: abs(p[0] - den[0]) + abs(p[1] - den[1]))
            for (px, pz), mark in ((den, 0xE176), (nest, 0xE177)):
                g.set(px + 2, pz - 2, chr(mark))
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if not _walkable(g.get(px + 2 + dx, pz - 2 + dz)):
                        g.set(px + 2 + dx, pz - 2 + dz, biome["ground"][0])
    _ensure_reachable(g, rows)
    g.save(name + ".txt")


def _ensure_reachable(g: Grid, rows) -> None:
    """Vše důležité (bedny, nepřátelé, postavy) musí jít dojít z hráčova startu – jinak k tomu prorazí cestu."""
    start = None
    for z in range(g.h):
        for x in range(g.w):
            if g.get(x, z) == "@":
                start = (x, z)
    if start is None:
        return
    seen = {start}
    stack = [start]
    while stack:
        x, z = stack.pop()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            c = g.get(*n)
            if n not in seen and _walkable(c):
                seen.add(n)
                stack.append(n)
    targets = [(x, z) for z in range(g.h) for x in range(g.w)
               if (z >= len(rows) or x >= len(rows[z]))
               and (g.get(x, z) in "$%^¤SUbvegaj\ue180\ue181\ue182\ue183"
                    or 0xE100 <= ord(g.get(x, z)) < 0xE160)]
    for t in targets:
        if t in seen:
            continue
        # nejbližší dosažitelná buňka a přímá cesta k ní (přes překážky)
        best = min(seen, key=lambda s: abs(s[0] - t[0]) + abs(s[1] - t[1]))
        x, z = t
        path = []
        while (x, z) != best:
            if x != best[0]:
                x += 1 if best[0] > x else -1
            else:
                z += 1 if best[1] > z else -1
            path.append((x, z))
        for (x, z) in path:
            c = g.get(x, z)
            if (x, z) in seen:
                break
            if z < len(rows) and x < len(rows[z]):
                continue                     # jádro se nemění
            if c == "~":
                g.set(x, z, "B")
            elif not _walkable(c):
                g.set(x, z, "=")
        # přepočti dosažitelnost od cíle
        stack = [t]
        seen.add(t)
        while stack:
            x, z = stack.pop()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, z + dz)
                if n not in seen and _walkable(g.get(*n)):
                    seen.add(n)
                    stack.append(n)


REGION_CHAIN = ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower",
                "core", "compiler_gate", "headers_city", "warehouses", "memory_forge", "court",
                "tool_workshop", "academy", "council_hall"]
TRAVEL_MARKER = 0xE190
WAYSTONE = "\ue196"


def travel_layout(name: str, compact: bool = False) -> dict:
    source = name + ("_core" if compact else "") + ".txt"
    rows = (OUT / source).read_text(encoding="utf-8").splitlines()
    g = Grid(max(map(len, rows)), len(rows), " ")
    for z, row in enumerate(rows):
        g.g[z][:len(row)] = row
    order = REGION_CHAIN.index(name)
    scene_path = OUT.parent.parent / "scenes" / "main" / (name + ".tscn")
    scene_line = next(line for line in scene_path.read_text(encoding="utf-8").splitlines() if line.startswith("portals ="))
    targets = re.findall(r'"scene": "res://scenes/main/(.+?)\.tscn"', scene_line)
    old = [(x, z) for z, row in enumerate(g.g) for x, tile in enumerate(row) if tile in "P\ue183"]
    start = next((x, z) for z, row in enumerate(g.g) for x, tile in enumerate(row) if tile == "@")
    approaches = {}
    portal_spots = []

    def nearby(anchor, used, radius=8):
        ax, az = anchor
        candidates = sorted((abs(ax - x) + abs(az - z), x, z)
                            for z in range(max(2, az - radius), min(g.h - 2, az + radius + 1))
                            for x in range(max(2, ax - radius), min(g.w - 2, ax + radius + 1))
                            if g.get(x, z) in ".,=*c_sd" and (x, z) not in used
                            and any(g.get(x + dx, z + dz) in ".,=*c_sd@" for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))))
        if not candidates:
            raise ValueError(f"{name}: no travel site near {anchor}")
        return candidates[0][1:]

    for i, (x, z) in enumerate(old):
        target = targets[i]
        in_wall = g.get(x - 1, z) == g.get(x + 1, z) == "#" or g.get(x, z - 1) == g.get(x, z + 1) == "#"
        g.set(x, z, "#" if in_wall else "=")
        if target.startswith("boss_"):
            anchor = (x, z + 4 if z <= g.h / 2 else z - 4)
            point = nearby(anchor, portal_spots)
        else:
            forward = REGION_CHAIN.index(target) > order
            point = (g.w - 5 if forward else 4, round(g.h * (0.61 if forward else 0.43)))
            px, pz = point
            junctions = [(abs(px - tx) + abs(pz - tz), tx, tz)
                         for tz in range(3, g.h - 3) for tx in range(3, g.w - 3)
                         if g.get(tx, tz) == "=" and (tx >= 45 or tz >= 33)]
            _, tx, tz = min(junctions, default=(0, x, z))
            for cx, cz in [(cx, pz) for cx in range(min(px, tx), max(px, tx) + 1)] + [(tx, cz) for cz in range(min(pz, tz), max(pz, tz) + 1)]:
                tile = g.get(cx, cz)
                if tile == "~":
                    g.set(cx, cz, "B")
                elif tile in ".,*d_mTYAkRr":
                    g.set(cx, cz, "=")
        px, pz = point
        portal_spots.append(point)
        if not target.startswith("boss_"):
            g.set(px, pz, "c")
        g.set(px, pz, chr(TRAVEL_MARKER + i + (3 if target.startswith("boss_") else 0)))
        approaches[target] = next(([px + dx, pz + dz] for dx, dz in ((0, 1), (1, 0), (-1, 0), (0, -1))
                                   if _walkable(g.get(px + dx, pz + dz))), [px, pz])
    stone = nearby((start[0] + 3, start[1] - 3), portal_spots)
    g.set(*stone, WAYSTONE)
    stone_spawn = next([stone[0] + dx, stone[1] + dz] for dx, dz in ((0, 1), (1, 0), (-1, 0), (0, -1))
                       if g.get(stone[0] + dx, stone[1] + dz) in ".,=*c_sd@")
    if not compact and name in REGION_BIOME:
        edge = "T" if name in ("village", "city", "forest", "swamp") else "R"
        for z, row in enumerate(g.g):
            for x, tile in enumerate(row):
                if x in (0, g.w - 1) or z in (0, g.h - 1):
                    if tile in "$%^&¤":
                        anchor = min(approaches.values(), key=lambda p: abs(p[0] - x) + abs(p[1] - z))
                        g.set(*nearby(anchor, portal_spots + [stone, tuple(anchor)]), tile)
                        g.set(x, z, edge)
                    elif tile in ".,=*c_sd~" or (name == "village" and tile in "kAr"):
                        g.set(x, z, edge)
    if name == "city":
        # Close the entire town enclosure. Every opening has a walk-through gate.
        for x in range(40):
            g.set(x, 29, "#")
        for x, z in ((0, 1), (39, 1), (0, 29), (39, 29)):
            g.set(x, z, "Q")
        g.set(39, 10, "#")
        for z in range(30, 34):
            if g.get(20, z) in ".,=*c_sd":
                g.set(20, z, "c")
        for x, z in ((39, 20), (20, 29)):
            g.set(x, z, "\ue16b")
    for z, row in enumerate(g.g):
        for x, tile in enumerate(row):
            if tile != "B":
                continue
            neighbors = [g.get(x + dx, z + dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            has_banks = any(_walkable(neighbors[i]) and _walkable(neighbors[i + 1]) for i in (0, 2))
            if not has_banks and ("#" in neighbors or " " in neighbors or sum(_walkable(cell) for cell in neighbors) < 2):
                # Osamělý konec u zdi nebo srázu není součástí žádného průchozího mostu.
                g.set(x, z, "~" if "~" in neighbors else ".")
    if name == "forest":
        # Lower vegetation where the camera frames the arrival, patrol and field trial.
        for cx, cz, width, depth in ((4, 42, 4, 3), (94, 59, 3, 5), (114, 63, 5, 5)):
            for z in range(cz - depth, cz + depth + 1):
                for x in range(cx - width, cx + width + 1):
                    if x > 0 and g.get(x, z) in "ATY":
                        g.set(x, z, "k" if (x + 2 * z) % 5 == 0 else ".")
        # A compact stone apron makes the wood-rune demonstration legible from either side.
        for x in range(112, 117):
            for z in range(62, 65):
                if g.get(x, z) in ".,=d":
                    g.set(x, z, "c")
    arrivals = {}
    for target, (px, pz) in zip(targets, portal_spots):
        if target.startswith("boss_"):
            continue
        inward = 1 if px < g.w / 2 else -1
        # Use the road inside the map only if the whole approach can be walked.
        for distance in (3, 4, 2):
            if g.get(px + distance * inward, pz) in "=csBp" and all(
                g.get(px + i * inward, pz) in "=csBp$%^&¤"
                for i in range(1, distance)
            ):
                arrivals[target] = [px + distance * inward, pz]
                break
    paint_settlement(g, name, start)
    if name == "forest":
        open_forest_paths(g)
    if name == "city":
        for x, z in ((14, 21), (26, 21), (14, 32), (26, 32)):
            if all(g.get(x + dx, z) in "cs" for dx in (-1, 0, 1)):
                g.set(x - 1, z, "h")
                g.set(x, z, "\ue197")
                g.set(x + 1, z, "h")
    elif name == "mountains":
        for z in range(start[1] - 4, start[1] + 4, 2):
            for x in range(start[0] - 8, start[0] + 9):
                if g.get(x, z) == "R" and g.get(x, z + 1) in "cs":
                    g.set(x, z, "w")
        paint_mountain_trail(g)
    g.save(source)
    return {"gates": approaches, "arrivals": arrivals, "stone": stone_spawn}


def open_forest_paths(g: Grid) -> None:
    """Make dirt paths continuous and leave a visible shoulder along the trees."""
    roads = {(x, z) for z in range(g.h) for x in range(g.w) if g.get(x, z) in "=B"}
    for z in range(3, g.h - 3):
        for x in range(3, g.w - 3):
            tile = g.get(x, z)
            if tile not in ".,*d_AYTk":
                continue
            if (x - 1, z) in roads or (x, z - 1) in roads:
                g.set(x, z, "=")
            elif tile in "AYTk" and any(
                (x + dx, z + dz) in roads
                for dx in (-1, 0, 1) for dz in (-1, 0, 1)
            ):
                g.set(x, z, "d")


def paint_mountain_trail(g: Grid) -> None:
    """Connect the paved approach to the ridge along broad switchbacks."""
    route = [(35, 17), (47, 19), (56, 16), (49, 12), (60, 9), (57, 6), (64, 4)]
    for (x0, z0), (x1, z1) in zip(route, route[1:]):
        length = max(abs(x1 - x0), abs(z1 - z0), 1)
        for i in range(length + 1):
            x = round(x0 + (x1 - x0) * i / length)
            z = round(z0 + (z1 - z0) * i / length)
            for dx, dz in ((0, 0), (1, 0), (0, 1), (1, 1)):
                if g.get(x + dx, z + dz) in ".,*_=rRkYTd":
                    g.set(x + dx, z + dz, "=")
    for x, z in ((46, 20), (56, 17), (60, 8), (64, 3)):
        if g.get(x, z) in ".,*_=rRkYTd":
            g.set(x, z, "l")


def paint_settlement(g, name, start):
    """Lay out distinct streets and courtyards without moving gameplay objects."""
    profiles = {
        "village": (6, 4, "c", "=", "cross"),
        "forest": (4, 7, "d", "=", "cross"),
        "mountains": (9, 6, "s", "c", "terraces"),
        "city": (10, 7, "s", "c", "court"),
        "swamp": (5, 6, "p", "=", "cross"),
        "abyss": (6, 4, "s", "c", "cross"),
        "citadel": (8, 6, "s", "c", "court"),
        "tower": (4, 7, "s", "c", "cross"),
        "core": (5, 4, "s", "c", "court"),
        "compiler_gate": (11, 6, "c", "s", "workshops"),
        "headers_city": (8, 5, "c", "s", "court"),
        "warehouses": (9, 4, "p", "c", "workshops"),
        "memory_forge": (7, 5, "s", "c", "workshops"),
        "court": (9, 7, "s", "c", "court"),
        "tool_workshop": (7, 4, "p", "s", "workshops"),
        "academy": (6, 7, "c", "s", "court"),
        "council_hall": (7, 5, "s", "c", "court"),
    }
    width, depth, base, trim, shape = profiles[name]
    cx, cz = start
    for z in range(-depth, depth + 1):
        for x in range(-width, width + 1):
            if g.get(cx + x, cz + z) not in ".,=*c_sd":
                continue
            if shape == "court":
                tile = trim if abs(x) == width or abs(z) == depth or abs(x) == width // 2 else base
            elif shape == "terraces":
                if abs(x - z // 2) > width - abs(z) // 2:
                    continue
                tile = trim if (z + depth) % 4 == 0 or abs(x - z // 2) <= 1 else base
            elif shape == "workshops":
                if abs(z) > 1 and (x + width) % 6 >= 4:
                    continue
                tile = trim if abs(z) <= 1 or abs(z) == depth else base
            elif abs(x) <= 1 or abs(z) <= 1:
                tile = base if x == 0 or z == 0 else trim
            else:
                continue
            g.set(cx + x, cz + z, tile)


def expand_all() -> None:
    for i, name in enumerate(REGION_BIOME):
        expand(name, 1000 + i)
    travel = {name: travel_layout(name) for name in REGION_CHAIN}
    travel["village_core"] = travel_layout("village", compact=True)
    (OUT / "travel.json").write_text(json.dumps(travel, indent=2) + "\n", encoding="utf-8", newline="\n")
    open_interaction_spaces()
    fortify_workshop_districts()
    shape_historic_settlements()
    build_kingdom_capitals()
    extend_overland_roads()


def build_kingdom_capitals() -> None:
    """Append three playable hill towns without shifting the original quest coordinates."""
    capitals = [
        ("city", 41, 64, 30, 98, 10),
        ("citadel", 57, 57, 25, 102, 12),
        ("headers_city", 71, 72, 32, 99, 9),
    ]
    for name, seed, center, west, east, ward_width in capitals:
        filename = name + ".txt"
        rows = (OUT / filename).read_text(encoding="utf-8").splitlines()
        start = len(rows)
        g = Grid(len(rows[0]), start + 58)
        g.g[:start] = [list(row) for row in rows]
        rng = random.Random(seed)
        g.scatter(",", 1100, rng, ".", (3, start, g.w - 4, g.h - 4))
        g.scatter("T", 140, rng, ".,", (3, start, g.w - 4, g.h - 4))
        g.scatter("r", 50, rng, ".,", (3, start, g.w - 4, g.h - 4))
        g.rect(west, start + 7, east, start + 48, ",")
        summit = start + 29
        # A bend in the main street opens out onto the market and the castle approach.
        for z in range(start - 7, start + 53):
            for x in range(center - 2, center + 3):
                if g.get(x, z) in ".,=csdkTYARr*_":
                    g.set(x, z, "c")
        g.rect(34, start + 16, 94, start + 19, "c")
        g.rect(34, start + 37, 94, start + 40, "c")
        g.rect(center - 9, start + 10, center + 9, start + 19, "s")
        for x, z in ((center - 5, start + 13), (center + 5, start + 13),
                     (center - 5, start + 17), (center + 5, start + 17)):
            g.set(x, z, "+" if name == "citadel" else "M")
        g.set(center + 3, start + 16, "O")
        for z in (start + 13, start + 23, start + 33, start + 43):
            for x in list(range(west + 4, center - ward_width - 1, 4)) + list(range(center + ward_width + 3, east - 2, 4)):
                kind = "F" if (x + z + seed) % 17 == 0 else "V" if x == west + 4 and z == start + 13 else "\ue198"
                g.building(x, z, kind)
        for x in (40, 54, 74, 90):
            for z in (start + 18, start + 39):
                g.set(x, z, "l")
        for left, top, right, bottom, openings in (
            (west, start + 7, east, start + 48, {(center, start + 7), (center, start + 48), (west, start + 18), (east, start + 18)}),
            (center - ward_width, summit - 8, center + ward_width, summit + 7, {(center, summit - 8), (center, summit + 7)}),
        ):
            for x in range(left, right + 1):
                for z in (top, bottom):
                    g.set(x, z, "Q" if x in (left, right) else "\ue16b" if (x, z) in openings else "#")
            for z in range(top + 1, bottom):
                for x in (left, right):
                    g.set(x, z, "\ue16b" if (x, z) in openings else "#")
        g.rect(center - 5, summit - 3, center + 5, summit + 3, "h")
        g.set(center, summit, "\ue19b")
        for x, z in ((center - 6, summit - 3), (center + 6, summit - 3), (center - 6, summit + 3), (center + 6, summit + 3)):
            g.set(x, z, "Q")
        for x, z in ((center - 3, summit - 5), (center + 3, summit - 5), (center - 3, summit + 5), (center + 3, summit + 5)):
            g.set(x, z, "f")
        detail_capital(g, name, center, west, east, start, summit, ward_width)
        for z in (g.h - 1, g.h - 2):
            g.rect(0, z, g.w - 1, z, "R")
        for x in (0, g.w - 1):
            g.rect(x, start, x, g.h - 1, "R")
        g.save(filename)


def detail_capital(g: Grid, name: str, center: int, west: int, east: int, start: int, summit: int, ward: int) -> None:
    """Lay out working streets and districts around the inner fortification."""
    for z in range(start + 9, start + 47):
        for x in range(west + 2, east - 1):
            if g.get(x, z) != ",":
                continue
            lane = abs(x - center) in (ward + 1, ward + 2) or z in (start + 11, start + 26, start + 35, start + 45)
            if lane:
                g.set(x, z, "c")
    # Leave space for the church door and square on the north side.
    church_x = center - ward - 6 if name != "headers_city" else center + ward + 6
    church_z = start + 28
    g.rect(church_x - 2, church_z - 3, church_x + 2, church_z + 3, "c")
    g.rect(church_x - 1, church_z - 2, church_x + 1, church_z + 2, "h")
    g.set(church_x, church_z, "\ue19c")
    for x, z in [(church_x - 2, church_z + 3), (church_x + 2, church_z + 3)]:
        g.set(x, z, "l")
    for z in (start + 20, start + 29, start + 40):
        for x in range(west + 4 + z % 3, east - 3, 4):
            plot = [(px, pz) for px in range(x - 1, x + 2) for pz in range(z - 1, z + 2)]
            if all(g.get(px, pz) in ",c" and abs(px - center) >= ward + 3 for px, pz in plot):
                if all(g.get(px, pz) == "," for px, pz in plot if pz != z - 1):
                    g.building(x, z, "\ue198")
    # Keep a clear street edge and give each capital a distinct public court.
    court = {
        "city": (east - 8, start + 35, ("M", "C", "u")),
        "citadel": (west + 8, start + 35, ("z", "C", "u")),
        "headers_city": (west + 8, start + 45, ("M", "y", "l")),
    }
    court_x, court_z, props = court[name]
    for dx, prop in zip((-2, 0, 2), props):
        x = court_x + dx
        z = court_z + 1
        if g.get(x, z) == "," and g.get(x, court_z) == "c":
            g.set(x, z, prop)
    # Buttressed corners and a walled guide from market to the keep.
    for z in (summit - 6, summit - 3, summit, summit + 3):
        for x in (center - ward - 1, center + ward + 1):
            if g.get(x, z) in ",c":
                g.set(x, z, "w")
    for x in (west + 15, east - 15):
        g.set(x, start + 7, "Q")
        g.set(x, start + 48, "Q")
    if name == "city":
        # A bend in the river with a quay, a wagon bridge, and moored boats.
        for z in range(start + 2, start + 54):
            shore = east + 6 + round(2.0 * math.sin((z - start) / 8.0))
            for x in range(shore, shore + 8):
                g.set(x, z, "~")
            for x in range(east + 1, shore):
                g.set(x, z, "p" if start + 13 <= z <= start + 23 else "c")
            if z in (start + 17, start + 18, start + 19):
                for x in range(shore, shore + 8):
                    g.set(x, z, "B")
                g.rect(shore + 8, z, shore + 14, z, "=")
            if z in (start + 13, start + 23):
                g.set(shore, z, "p")
                g.set(shore + 2, z, "\ue19d")
        for x, z, tile in [(east + 2, start + 15, "u"), (east + 3, start + 21, "C"), (east + 1, start + 22, "l")]:
            g.set(x, z, tile)


def extend_overland_roads() -> None:
    """Carry the approach road to each side of the overworld sectors."""
    for name in REGION_CHAIN:
        filename = name + ".txt"
        rows = (OUT / filename).read_text(encoding="utf-8").splitlines()
        g = Grid(len(rows[0]), len(rows))
        g.g = [list(row) for row in rows]
        for z, row in enumerate(g.g):
            for x, tile in enumerate(row):
                if tile not in "\ue190\ue191\ue192":
                    continue
                edge = 0 if x < g.w // 2 else g.w - 1
                for cx in range(min(edge, x), max(edge, x) + 1):
                    for cz in range(z - 1, z + 2):
                        ground = g.get(cx, cz)
                        if ground == "~":
                            g.set(cx, cz, "B")
                        elif ground in ".,*d_m=csTYAkRr":
                            g.set(cx, cz, "=")
        g.save(filename)


def shape_historic_settlements() -> None:
    """Distinguish a rural green and long plots from stone markets and town lots."""
    quests = json.loads((OUT.parent / "field_quests.json").read_text(encoding="utf-8"))
    for name in ("village_core", "village", "city", "headers_city"):
        filename = name + ".txt"
        rows = (OUT / filename).read_text(encoding="utf-8").splitlines()
        g = Grid(len(rows[0]), len(rows))
        g.g = [list(row) for row in rows]
        protected = {tuple(q[key]) for q in quests if q["map"] == name for key in ("contact", "site")}
        if name.startswith("village"):
            for z in range(10, 23):
                for x in range(14, 28):
                    if g.get(x, z) != "c" or (x, z) in protected:
                        continue
                    verge = x in (18, 19, 22, 23) and z not in (10, 15, 16, 17, 22)
                    g.set(x, z, "c" if (x, z) == (18, 15) else "," if verge else "=")
            plots = [(2, 3, 5, 6), (9, 3, 10, 7), (15, 24, 17, 29), (18, 25, 19, 29)]
            if name == "village":
                plots += [(36, 3, 38, 6), (40, 3, 43, 6), (4, 35, 7, 45),
                          (9, 35, 12, 45), (14, 35, 17, 45), (19, 35, 21, 44)]
            for index, (left, top, right, bottom) in enumerate(plots):
                for z in range(top, bottom + 1):
                    for x in range(left, right + 1):
                        if g.get(x, z) in ".,*dkTAYr" and (x, z) not in protected:
                            g.set(x, z, "\ue19a" if index % 3 != 1 else "\ue199")
            # Tuck garden furniture and fruit trees against the plot edges.
            # Keep the village green and its quest approaches clear.
            for left, top, right, bottom in plots:
                for x, z, model in ((left - 1, top, "n"), (right + 1, bottom, "T"),
                                    (left - 1, bottom, "u")):
                    if g.get(x, z) in ".," and (x, z) not in protected:
                        g.set(x, z, model)
            for x, z, model in [(3, 7, "y"), (17, 28, "y"), (14, 28, "z"), (26, 3, "n"), (9, 27, "u")]:
                if g.get(x, z) in ".,*" and (x, z) not in protected:
                    g.set(x, z, model)
        else:
            if name == "city":
                lots = [(12, 6), (28, 6), (9, 10), (31, 10), (5, 19), (35, 19), (4, 24), (35, 25)]
                lanes = [(11, 4, 11, 13), (28, 4, 28, 12), (4, 22, 13, 22), (26, 22, 36, 22)]
                stalls = [(17, 12), (23, 16), (15, 18), (26, 10)]
            else:
                lots = [(8, 4), (14, 4), (14, 9), (8, 9), (30, 9), (14, 18), (25, 18), (34, 24)]
                lanes = [(3, 7, 18, 7), (22, 7, 36, 7), (4, 16, 18, 16), (22, 16, 36, 16)]
                stalls = [(11, 12), (16, 11), (24, 12), (28, 16)]
            for z in range(2, 29):
                for x in range(2, 38):
                    if g.get(x, z) in "HJ":
                        g.set(x, z, "\ue198")
            for x, z in lots:
                footprint = [(cx, cz) for cx in range(x - 1, x + 2) for cz in range(z - 1, z + 2)]
                if all(g.get(cx, cz) in ".,*k" and (cx, cz) not in protected for cx, cz in footprint):
                    g.building(x, z, "\ue198")
            for x0, z0, x1, z1 in lanes:
                for z in range(z0, z1 + 1):
                    for x in range(x0, x1 + 1):
                        if g.get(x, z) in ".,*k" and (x, z) not in protected:
                            g.set(x, z, "c")
            for x, z in stalls:
                if g.get(x, z) in ".,cs" and (x, z) not in protected:
                    g.set(x, z, "M")
            if name == "city":
                extend_city_borough(g, protected)
        g.save(filename)


def extend_city_borough(g: Grid, protected: set[tuple[int, int]]) -> None:
    """Build an east-gate borough with long plots, through streets and a second market."""
    for z in range(6, 40):
        for x in range(42, 80):
            tile = g.get(x, z)
            if (x, z) not in protected and tile in ".,*dkTAYrR":
                street = z in (10, 11, 19, 20, 29, 30, 37, 38) or x in (49, 50, 62, 63, 75, 76)
                market = 62 <= x <= 73 and 16 <= z <= 22
                g.set(x, z, "s" if market else "c" if street else ",")
    for x in range(40, 77):
        for z in (19, 20, 21):
            if (x, z) not in protected and g.get(x, z) in "~=.,c":
                g.set(x, z, "B" if g.get(x, z) == "~" else "c")
    for z in (8, 14, 17, 24, 27, 33, 35):
        for x in (45, 54, 58, 67, 71, 78):
            plot = [(cx, cz) for cx in range(x - 1, x + 2) for cz in range(z - 1, z + 2)]
            if all(g.get(cx, cz) == "," and (cx, cz) not in protected for cx, cz in plot):
                g.building(x, z, "\ue198")
    for x, z, tile in [(64, 17, "M"), (70, 17, "M"), (68, 22, "O"), (47, 20, "l"),
                       (59, 20, "l"), (74, 20, "l"), (62, 29, "f"), (75, 30, "f")]:
        if (x, z) not in protected and g.get(x, z) in "cs":
            g.set(x, z, tile)


def fortify_workshop_districts() -> None:
    """Enclose the old campaign courtyards, leaving walk-through arches on existing routes."""
    layouts = {
        "compiler_gate": ((1, 3, 36, 26), [(20, 3), (36, 9), (36, 20), (13, 26), (25, 26)],
                          [(17, 7, "f"), (23, 7, "f"), (17, 13, "n"), (23, 13, "n"),
                           (9, 15, "M"), (27, 16, "M"), (12, 24, "l"), (27, 24, "l")]),
        "memory_forge": ((2, 1, 37, 29), [(37, 10), (37, 20), (13, 29), (27, 29)],
                         [(11, 6, "z"), (28, 6, "z"), (16, 11, "j"), (24, 11, "j"),
                          (10, 23, "l"), (29, 21, "f"), (15, 27, "u"), (24, 27, "l")]),
        "tool_workshop": ((1, 1, 39, 29), [(39, 10), (39, 20), (13, 29), (27, 29)],
                          [(12, 7, "M"), (26, 7, "M"), (8, 20, "n"), (10, 20, "l"),
                           (22, 16, "f"), (22, 19, "f"), (29, 22, "l"), (32, 27, "z")]),
    }
    quests = json.loads((OUT.parent / "field_quests.json").read_text(encoding="utf-8"))
    for name, ((left, top, right, bottom), gates, details) in layouts.items():
        filename = name + ".txt"
        rows = (OUT / filename).read_text(encoding="utf-8").splitlines()
        g = Grid(len(rows[0]), len(rows), " ")
        g.g = [list(row) for row in rows]
        protected = {tuple(q[key]) for q in quests if q["map"] == name for key in ("contact", "site")}
        corners = {(left, top), (right, top), (left, bottom), (right, bottom)}
        ring = {(x, z) for x in range(left, right + 1) for z in (top, bottom)}
        ring.update((x, z) for x in (left, right) for z in range(top, bottom + 1))
        for x, z in sorted(ring):
            tile = g.get(x, z)
            if (x, z) in protected or tile not in ".,cspd_=*~BrRkX#QE":
                raise ValueError(f"{name}: wall would cover {tile!r} at {(x, z)}")
            model = "Q" if (x, z) in corners or tile == "Q" else "#"
            g.set(x, z, "\ue16b" if (x, z) in gates else model)
        for x, z in gates:
            dx, dz = (1, 0) if x in (left, right) else (0, 1)
            for step in (-2, -1, 1, 2):
                px, pz = x + dx * step, z + dz * step
                tile = g.get(px, pz)
                if (px, pz) not in protected and tile in ".,cspd_=*rRkX":
                    g.set(px, pz, "c")
        for x, z, model in details:
            if (x, z) not in protected and g.get(x, z) in "csp._,":
                g.set(x, z, model)
        g.save(filename)


def open_interaction_spaces() -> None:
    """Keep tall incidental scenery away from authored quest and travel locations."""
    npc_markers = set("0123456789i(){}?<>;:-/[\\`áéíóúěščřžůýťďňàèìòùôâêîûäöüëïçñłőűğşţŕŧŋđħĉĝĥĵŝŵŷźǎǐǒǔȁȅ")
    markers = npc_markers | set("P!o]¶¤$%^&")
    markers |= {chr(code) for code in (*range(0xE160, 0xE16A), *range(0xE172, 0xE179),
                                      *range(0xE180, 0xE184), *range(0xE190, 0xE197))}
    field_quests = json.loads((OUT.parent / "field_quests.json").read_text(encoding="utf-8"))
    for name in [*REGION_CHAIN, "village_core"]:
        filename = name + ".txt"
        rows = (OUT / filename).read_text(encoding="utf-8").splitlines()
        g = Grid(max(map(len, rows)), len(rows), " ")
        for z, row in enumerate(rows):
            g.g[z][:len(row)] = row
        focus = {(x, z) for z, row in enumerate(g.g) for x, tile in enumerate(row) if tile in markers}
        for quest in field_quests:
            if quest["map"] == name:
                focus.update(tuple(quest[key]) for key in ("contact", "site"))
        ground = "d" if name in ("forest", "warehouses") else "m" if name == "swamp" else "."
        for x, z in sorted(focus):
            for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                cx, cz = x + dx, z + dz
                if 2 <= cx < g.w - 2 and 2 <= cz < g.h - 2 and g.get(cx, cz) in "TAYkr*":
                    g.set(cx, cz, ground)
        g.save(filename)

if __name__ == "__main__":
    import sys as _sys
    _sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # čeština i v konzoli Windows
    prologue()
    village()
    forest()
    boss_arena()
    boss_arena_forest()
    mountains()
    boss_arena_mountain()
    city()
    boss_arena_library()
    swamp()
    boss_arena_swamp()
    abyss()
    boss_arena_abyss()
    citadel()
    boss_arena_citadel()
    tower()
    boss_arena_tower()
    core()
    boss_arena_core()
    compiler_gate()
    headers_city()
    warehouses()
    memory_forge()
    court()
    tool_workshop()
    academy()
    council_hall()
    expand_all()
