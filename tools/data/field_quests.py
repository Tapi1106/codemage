"""Build the field quest catalog and place its objectives on reachable map cells."""
from collections import deque
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "maps"))
from build_maps import OUT, REGION_CHAIN, _walkable

# Local assignments and enemies, in campaign order.
REGIONS = [
    ("Meadow", "Luční", "slime", "sliz", "slime"),
    ("Woodland", "Lesní", "wolf", "vlk", "wolf"),
    ("Mountain", "Horská", "golem", "golem", "golem"),
    ("Guild", "Cechovní", "bandit", "lapka", "bandit"),
    ("Marsh", "Bažinná", "slime", "sliz", "slime"),
    ("Abyss", "Propastní", "skeleton", "kostlivec", "skeleton"),
    ("Citadel", "Citadelní", "golem", "golem", "golem"),
    ("Tower", "Věžní", "skeleton", "kostlivec", "skeleton"),
    ("Core", "Jádrová", "golem", "golem", "golem"),
    ("Forge", "Kovářská", "golem", "golem", "golem"),
    ("Header City", "Hlavičková", "bandit", "lapka", "bandit"),
    ("Warehouse", "Skladová", "bandit", "lapka", "bandit"),
    ("Memory Forge", "Paměťová", "golem", "golem", "golem"),
    ("Court", "Soudní", "bandit", "lapka", "bandit"),
    ("Workshop", "Nástrojová", "golem", "golem", "golem"),
    ("Academy", "Akademická", "golem", "golem", "golem"),
    ("Council", "Radní", "skeleton", "kostlivec", "skeleton"),
]

CARDINAL = ((0, 1), (0, -1), (1, 0), (-1, 0))


def get_sites(name):
    rows = (OUT / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    start = next((x, z) for z, row in enumerate(rows) for x, ch in enumerate(row) if ch == "@")

    def moves(p):
        for dx, dz in CARDINAL:
            x, z = p[0] + dx, p[1] + dz
            if 0 <= z < len(rows) and 0 <= x < len(rows[z]) and _walkable(rows[z][x]):
                yield x, z

    reachable = {start}
    queue = deque([start])
    while queue:
        for p in moves(queue.popleft()):
            if p not in reachable:
                reachable.add(p)
                queue.append(p)

    candidates = [p for p in sorted(reachable) if rows[p[1]][p[0]] in ".,=c_sdm"
                  and len(list(moves(p))) == 4 and 3 <= p[1] < len(rows) - 3 and 3 <= p[0] < len(rows[p[1]]) - 3]

    def distance(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    width, height = len(rows[0]), len(rows)
    separation = max(3, min(width, height) // 12)
    threats = {(x, z) for z, row in enumerate(rows) for x, tile in enumerate(row)
               if tile in "SbUvegaj+¤$%^&" or 0xE160 <= ord(tile) <= 0xE168}

    def danger(p):
        return sum((p[0] + dx, p[1] + dz) in threats for dx in range(-4, 5) for dz in range(-4, 5))

    sites = [min(candidates, key=lambda p: abs(distance(start, p) - 7) + danger(p) * 5)]
    anchors = [(0.64, 0.31), (0.32, 0.67), (0.26, 0.38), (0.47, 0.75),
               (0.74, 0.65), (0.83, 0.44), (0.57, 0.56), (0.39, 0.21)]
    for i, (x, z) in enumerate(anchors):
        options = [p for p in candidates if all(distance(p, s) >= separation for s in sites)]
        road = i in (0, 1, 2, 3, 6)
        anchor = (round(width * x), round(height * z))
        sites.append(min(options, key=lambda p: distance(p, anchor) + danger(p) * 7
                         + (separation if road and rows[p[1]][p[0]] not in "=c" else 0)))
    return sites


def lesson(kind, region, second):
    if kind == "repair":
        exercises = [
            ("int posun(int sila, int odpor)", "return odpor - sila;", "return sila - odpor;",
             [(8, 3, 5), (4, 4, 0), (12, 4, 8)],
             "Vrať sílu po odečtení odporu.", "Return the force left after subtracting resistance."),
            ("int posun(int sila, int odpor)", "return sila + odpor;", "if (sila <= odpor) return 0; return sila - odpor;",
             [(9, 2, 7), (4, 9, 0), (6, 6, 0)],
             "Při nedostatečné síle vrať 0, jinak vrať rozdíl síly a odporu.", "Return 0 if the force cannot beat resistance. Otherwise return the difference."),
            ("int posun(int sila, int odpor)", "return sila / odpor;", "if (odpor <= 0) return 0; return (sila + odpor - 1) / odpor;",
             [(11, 4, 3), (10, 5, 2), (7, 0, 0)],
             "Vrať počet pulzů zaokrouhlený nahoru. Je-li odpor 0 nebo menší, vrať 0.", "Return the number of pulses rounded up. Return 0 when resistance is zero or lower."),
        ]
    else:
        exercises = [
            ("int soucet(int prvni, int druha)", "return prvni - druha;", "return prvni + druha;",
             [(4, 7, 11), (0, 5, 5), (9, 13, 22)],
             "Zámek čeká součet čísel vyrytých na obou destičkách. Jejich hodnoty dostaneš jako dva vstupy.", "The lock expects the sum of the numbers on the two plates. Both values are passed as inputs."),
            ("int soucet(int prvni, int druha)", "return (prvni + druha) / 2;", "if (prvni > druha) return prvni; return druha;",
             [(3, 7, 7), (8, 1, 8), (6, 6, 6)],
             "Zámek čeká vyšší hodnotu z obou destiček.", "The lock expects the larger of the two values."),
            ("int soucet(int prvni, int druha)", "return prvni * druha;", "if (druha <= 0) return 0; return prvni % druha;",
             [(12, 5, 2), (15, 3, 0), (7, 0, 0)],
             "Vrať zbytek po dělení prvního čísla druhým. Pro nulu nebo záporného dělitele vrať 0.", "Return the remainder when dividing the first number by the second. Return 0 for zero or negative divisors."),
        ]
    if region >= 6:
        if kind == "repair":
            exercises.append(("int posun(int sila, int pulzy)", "return sila * pulzy;",
                "int lacny = 0; for (int i = 0; i < pulzy; i++) { lacny += sila + i; } return lacny;",
                [(2, 4, 14), (3, 0, 0), (5, 3, 18)],
                "Každý pulz je o 1 silnější než předchozí. Vrať celkovou sílu všech pulzů.",
                "Each pulse is one point stronger than the last. Return the total force of all pulses."))
        else:
            exercises.append(("int soucet(int limit, int krok)", "return limit / krok;",
                "int body = 0; for (int i = krok; i <= limit; i += krok) { body += i; } return body;",
                [(12, 4, 24), (3, 5, 0), (11, 3, 18)],
                "Sečti kladné násobky kroku až po limit včetně něj. Krok je vždy kladný.",
                "Sum the positive multiples of the step up to and including the limit. The step is always positive."))
    tier = 0 if region <= 2 else (region + int(second)) % len(exercises)
    signature, bug, solution, tests, cs, en = exercises[tier]
    return {"entry": signature.split("(")[0].split()[1], "phase": [1, 2, 2, 3][tier],
            "template": f"{signature} {{\n    {bug}\n}}",
            "solution": f"{signature} {{\n    {solution}\n}}",
            "desc_cs": cs, "desc_en": en,
            "tests": [{"args": [a, b], "expect": result, "visible": i < 2}
                      for i, (a, b, result) in enumerate(tests)]}


def make_quests():
    catalog = []
    for region, (name, theme) in enumerate(zip(REGION_CHAIN, REGIONS, strict=True), 1):
        en, cs, enemy, enemy_cs, enemy_en = theme
        positions = get_sites(name)
        contacts = [
            ("Správce cest", "Road warden", "npc_guard", ("scout", "repair")),
            ("Zásobovačka hlídky", "Patrol quartermaster", "npc_merchant", ("delivery", "cache")),
            ("Polní kouzelnice", "Field mage", "npc_ada", ("repair", "cache")),
        ]
        for i, (giver_cs, giver_en, sprite, chain) in enumerate(contacts):
            for j, kind in enumerate(chain):
                qid = f"field_{region:02d}_{i + 1}_{j + 1}"
                q = {"id": qid, "type": "field", "action": kind, "region": region,
                     "map": name, "giver": f"field_{region:02d}_{i + 1}",
                     "giver_cs": giver_cs, "giver_en": giver_en, "sprite": sprite,
                     "contact": positions[i], "site": positions[3 + i * 2 + j],
                     "prerequisites": [f"field_{region:02d}_{i + 1}_1"] if j else (["r1_boss"] if region == 1 else []),
                     "rewards": {"xp": 24 + region * 9 + j * 12, "gold": 8 + region * 3 + j * 5}}
                if kind == "scout":
                    title = (f"{cs} hlídka", f"{en} reconnaissance")
                    story = ("Dojdi k označené stezce a prohlédni si poškozený rozcestník. Až budeš vědět, co se stalo, vrať se s hlášením.",
                             "Find the marked trail and inspect the damaged signpost. Return with your report once you know what happened.")
                elif kind == "delivery":
                    title = (f"{cs} zásilka", f"{en} delivery")
                    story = ("Dones brašnu s obvazy čekající hlídce na druhé straně oblasti. Odměnu dostaneš při předání.",
                             "Deliver the satchel of bandages to the waiting patrol across the area. Collect your reward on delivery.")
                elif kind == "repair":
                    title = (("Sesunutá kláda" if i == 0 else "Zablokovaná stezka") + f" · {cs}", f"{en} " + ("fallen log" if i == 0 else "blocked trail"))
                    story = ("Najdi čarodějku u překážky a oprav její kouzlo. Pak se podívej, jak kládu odvalí z cesty.",
                             "Find the mage by the obstruction and fix her spell. The road is clear once the log has rolled away.")
                else:
                    title = (("Ztracené zásoby" if i == 1 else "Uzamčený svitek") + f" · {cs}", f"{en} " + ("lost supplies" if i == 1 else "sealed scroll"))
                    story = (f"Dojdi k označené skrýši. Strážce je {enemy_cs}. Poraž stráže, prolom kódem zámek bedny a vyzvedni obsah.",
                             f"Find the marked cache. Its guard is a {enemy_en}. Defeat the guards, solve the chest lock in code, and recover the contents.")
                    q.update(enemy=enemy, guards=1 if i == 1 else 2)
                    q["rewards"]["items"] = [{"slot": "ring" if i == 2 else "armor", "tier": "uncommon"}]
                if kind in {"repair", "cache"}:
                    q["lesson"] = lesson(kind, region, i == 2)
                    q["concepts"] = ["expressions", "return"] + {1: [], 2: ["conditions"], 3: ["loops"]}[q["lesson"]["phase"]]
                if kind == "repair":
                    q["obstacle"] = "rock_big" if i == 2 and region % 2 == 0 else "log"
                    if q["obstacle"] == "rock_big":
                        title = (f"Zával u cesty · {cs}", f"{en} rockfall")
                        story = ("Najdi čarodějku u závalu. Oprav kouzlo, kterým chce odvalit balvan z průchodu.",
                                 "Find the mage by the rockfall. Fix the spell she needs to roll the boulder out of the trail.")
                q["title_cs"], q["title_en"] = title
                q["story_cs"], q["story_en"] = story
                catalog.append(q)
    return catalog


if __name__ == "__main__":
    path = OUT.parent / "field_quests.json"
    path.write_text(json.dumps(make_quests(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
