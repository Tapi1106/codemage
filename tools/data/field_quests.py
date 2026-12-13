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


from field_bank import BANK
import re

_GRID = (Path(__file__).resolve().parents[2] / "game/scripts/world/grid_world.gd").read_text(encoding="utf-8")
_NPC_BLOCK = _GRID[_GRID.index("const NPCS := {"):_GRID.index("}\n", _GRID.index("const NPCS := {"))]
MAP_NPCS = {k.encode().decode("unicode_escape") if k.startswith("\\u") else k
            for k in re.findall(r'"((?:\\u[0-9A-Fa-f]{4})|[^"\\])"\s*:\s*"npc_', _NPC_BLOCK)}

TIERS = ["common", "uncommon", "rare", "epic", "legendary", "mythic"]
ITEM_SLOTS = ["ring", "armor", "helmet", "gloves", "boots", "amulet", "wand", "ring"]

# Zadavatelé: (jméno cs, jméno en, postava, řetězec kroků). Prvních 5 je z D-172 (ID zůstávají kvůli uloženým hrám).
CONTACTS = [
    ("Správce cest", "Road warden", "npc_guard", ("scout", "repair")),
    ("Zásobovačka hlídky", "Patrol quartermaster", "npc_merchant", ("delivery", "cache")),
    ("Polní kouzelnice", "Field mage", "npc_ada", ("repair", "cache")),
    ("Lovkyně", "Huntress", "npc_knight", ("hunt", "hunt", "cache")),
    ("Kurýr cechu", "Guild courier", "npc_villager", ("delivery", "scout", "delivery")),
    ("Bylinkářka", "Herbalist", "npc_monk", ("scout", "hunt", "delivery")),
    ("Kameník", "Stonemason", "npc_smith", ("repair", "repair")),
    ("Badatel", "Explorer", "npc_teacher", ("scout", "cache", "repair")),
]

STORIES = {
    "scout": [
        ("{kraj} hlídka", "{en} reconnaissance",
         "Dojdi k označené stezce a prohlédni si poškozený rozcestník. Až budeš vědět, co se stalo, vrať se s hlášením.",
         "Find the marked trail and inspect the damaged signpost. Return with your report once you know what happened."),
        ("Stopy u cesty · {kraj}", "Tracks by the road · {en}",
         "U cesty se objevily čerstvé stopy. Dojdi tam, prohlédni je a pověz mi, kdo tudy šel.",
         "Fresh tracks appeared by the road. Go and look, then tell me who passed by."),
        ("Ztracená značka · {kraj}", "Lost waymark · {en}",
         "Někdo strhl ukazatel na rozcestí. Zjisti, kam vedl, a vrať se s nákresem.",
         "Someone tore down the waymark at the crossroads. Find out where it pointed and bring back a sketch."),
        ("Hlídka u brodu · {kraj}", "Ford patrol · {en}",
         "Hlídka u brodu se neozvala. Podívej se tam a vrať se s tím, co najdeš.",
         "The ford patrol has gone quiet. Check on it and report back."),
    ],
    "delivery": [
        ("{kraj} zásilka", "{en} delivery",
         "Dones brašnu s obvazy čekající hlídce na druhé straně oblasti. Odměnu dostaneš při předání.",
         "Deliver the satchel of bandages to the waiting patrol across the area. Collect your reward on delivery."),
        ("Dopis pro hlídku · {kraj}", "Letter for the patrol · {en}",
         "Mám zapečetěný dopis pro hlídku na vzdáleném stanovišti. Doruč ho osobně.",
         "I have a sealed letter for the patrol at the far post. Deliver it in person."),
        ("Lahvičky many · {kraj}", "Mana vials · {en}",
         "Hlídce došly lahvičky many. Dones jim moji zásobu, než přijde další útok.",
         "The patrol ran out of mana vials. Bring them my stock before the next attack."),
        ("Mapa pro průzkumníky · {kraj}", "Map for the scouts · {en}",
         "Překreslil jsem mapu okolí. Dones ji průzkumníkům, ať nebloudí.",
         "I redrew the local map. Take it to the scouts so they do not get lost."),
    ],
    "repair": [
        ("Sesunutá kláda · {kraj}", "{en} fallen log",
         "Najdi čarodějku u překážky a oprav její kouzlo. Pak se podívej, jak kládu odvalí z cesty.",
         "Find the mage by the obstruction and fix her spell. The road is clear once the log has rolled away."),
        ("Zablokovaná stezka · {kraj}", "{en} blocked trail",
         "Stezku zatarasila padlá kláda. Čarodějka u ní má kouzlo, které nefunguje. Najdi chybu a pomoz jí kládu odvalit.",
         "A fallen log blocks the trail. The mage there has a spell that does not work. Find the bug and help her roll it away."),
    ],
    "rock_big": [
        ("Zával u cesty · {kraj}", "{en} rockfall",
         "Najdi čarodějku u závalu. Oprav kouzlo, kterým chce odvalit balvan z průchodu.",
         "Find the mage by the rockfall. Fix the spell she needs to roll the boulder out of the trail."),
    ],
    "cart": [
        ("Převrácený vůz · {kraj}", "Overturned cart · {en}",
         "Na cestě leží převrácený vůz. Čarodějka ho chce kouzlem odsunout, ale kouzlo počítá špatně. Oprav ho.",
         "An overturned cart blocks the road. The mage wants to push it aside with a spell, but it miscalculates. Fix it."),
    ],
    "cache": [
        ("Ztracené zásoby · {kraj}", "{en} lost supplies",
         "Dojdi k označené skrýši. Strážce je {enemy}. Poraž stráže, prolom kódem zámek bedny a vyzvedni obsah.",
         "Find the marked cache. Its guard is a {enemy_en}. Defeat the guards, solve the chest lock in code, and recover the contents."),
        ("Uzamčený svitek · {kraj}", "{en} sealed scroll",
         "Ve skrýši je bedna se svitkem a hlídá ji {enemy}. Poraž stráže, oprav kód zámku a svitek mi přines.",
         "A chest with a scroll waits in the cache, guarded by a {enemy_en}. Defeat the guards, fix the lock code and bring me the scroll."),
        ("Bedna pašeráků · {kraj}", "Smugglers' chest · {en}",
         "Pašeráci schovali bednu a nechali u ní stráž ({enemy}). Poraž ji, prolom zámek a vrať se s kořistí.",
         "Smugglers hid a chest with a guard ({enemy_en}). Defeat it, crack the lock and return with the loot."),
    ],
    "hunt": [
        ("Smečka u stezky · {kraj}", "Pack by the trail · {en}",
         "U stezky řádí {enemy}. Dojdi tam a poraz je všechny, pak se vrať.",
         "A {enemy_en} pack roams by the trail. Go and defeat them all, then come back."),
        ("Doupě · {kraj}", "The lair · {en}",
         "Našla jsem doupě, odkud chodí {enemy}. Vyčisti ho a dej mi vědět.",
         "I found the lair the {enemy_en} come from. Clear it and let me know."),
        ("Noční návštěvníci · {kraj}", "Night visitors · {en}",
         "Každou noc nám někdo ničí zásoby. Stopy vedou k místu, kde se schovává {enemy}. Poraz je.",
         "Something ruins our supplies every night. The tracks lead to where the {enemy_en} hide. Defeat them."),
    ],
}


def _lesson(region, contact, step, used):
    """Vybere cvičení z banky podle toho, co hráč v regionu už umí, a bez opakování v regionu."""
    top = 2 if region <= 2 else (3 if region == 3 else 4)
    pool = [b for b in BANK if b[0] <= top and b[1] not in used]
    newest = [b for b in pool if b[0] == top]
    key = region * 31 + contact * 7 + step * 3
    choice = (newest if newest and key % 3 != 0 else pool)[key % len(newest if newest and key % 3 != 0 else pool)]
    used.add(choice[1])
    tier, signature, solution, bugs, ref, args, cs, en = choice
    bug = bugs[key % len(bugs)]
    phase = {1: 1, 2: 2, 3: 3, 4: 3}[tier]
    tests = [{"args": list(a), "expect": ref(*a), "visible": i < 2} for i, a in enumerate(args)]
    return {"entry": signature.split("(")[0].split()[1], "phase": phase,
            "template": f"{signature} {{\n    {bug}\n}}",
            "solution": f"{signature} {{\n    {solution}\n}}",
            "desc_cs": cs, "desc_en": en, "tests": tests}


def _all_sites(name, need):
    """Prvních 9 míst je z D-172. Další se rozmístí co nejdál od ostatních, mimo nebezpečí."""
    sites = get_sites(name)
    rows = (OUT / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    start = next((x, z) for z, row in enumerate(rows) for x, ch in enumerate(row) if ch == "@")

    def walk(x, z):
        return 0 <= z < len(rows) and 0 <= x < len(rows[z]) and _walkable(rows[z][x])

    reachable = {start}
    queue = deque([start])
    while queue:
        p = queue.popleft()
        for dx, dz in CARDINAL:
            q = (p[0] + dx, p[1] + dz)
            if q not in reachable and walk(*q):
                reachable.add(q)
                queue.append(q)
    candidates = [p for p in sorted(reachable) if rows[p[1]][p[0]] in ".,=c_sdm"
                  and all(walk(p[0] + dx, p[1] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1))
                  and 3 <= p[1] < len(rows) - 3 and 3 <= p[0] < len(rows[p[1]]) - 3]
    threats = {(x, z) for z, row in enumerate(rows) for x, tile in enumerate(row)
               if tile in "SbUvegaj+¤$%^&" or 0xE160 <= ord(tile) <= 0xE168}

    def danger(p):
        return sum((p[0] + dx, p[1] + dz) in threats for dx in range(-3, 4) for dz in range(-3, 4))

    # postavy a herní objekty z mapy (NPC, tábory, pečeti, porouchané věci) nechávají kolem sebe volno
    busy = {(x, z) for z, row in enumerate(rows) for x, tile in enumerate(row) if tile in MAP_NPCS or ord(tile) >= 0xE000}
    candidates = [p for p in candidates
                  if not any((p[0] + dx, p[1] + dz) in busy for dx in range(-4, 5) for dz in range(-4, 5))]

    while len(sites) < need:
        best = max(candidates, key=lambda p: min(abs(p[0] - s[0]) + abs(p[1] - s[1]) for s in sites) - danger(p) * 3)
        sites.append(best)
    return sites, rows, start, walk


def _repairs_keep_map_open(rows, start, walk, blocked, needed):
    seen = {start}
    queue = deque([start])
    while queue:
        p = queue.popleft()
        for dx, dz in CARDINAL:
            q = (p[0] + dx, p[1] + dz)
            if q not in seen and q not in blocked and walk(*q):
                seen.add(q)
                queue.append(q)
    return all(n in seen for n in needed)


def make_quests():
    catalog = []
    steps_total = sum(len(c[3]) for c in CONTACTS)
    for region, (name, theme) in enumerate(zip(REGION_CHAIN, REGIONS, strict=True), 1):
        en, cs, enemy, enemy_cs, enemy_en = theme
        sites, rows, start, walk = _all_sites(name, len(CONTACTS) + steps_total)
        # rozdělení míst: 0-2 zadavatelé D-172, 3-8 jejich cíle, pak zadavatelé 4-8 a jejich cíle
        contact_pos = sites[:3] + sites[9:9 + len(CONTACTS) - 3]
        objective_pos = sites[3:9] + sites[9 + len(CONTACTS) - 3:]
        used = set()
        objective = 0
        blocked = set()
        planned = []
        for i, (giver_cs, giver_en, sprite, chain) in enumerate(CONTACTS):
            for j, kind in enumerate(chain):
                planned.append((i, j, kind, objective_pos[objective]))
                objective += 1
        # opravy nesmí uzavřít cestu k žádnému zadavateli ani cíli
        needed = set(contact_pos) | {p for (_, _, k, p) in planned if k != "repair"} | {(p[0] + 1, p[1]) for (_, _, k, p) in planned if k == "repair"}
        for n, (i, j, kind, pos) in enumerate(planned):
            if kind == "repair":
                if not _repairs_keep_map_open(rows, start, walk, blocked | {pos}, needed - {pos}):
                    planned[n] = (i, j, "scout", pos)
                    needed.add(pos)
                else:
                    blocked.add(pos)
        rank = 0 if region <= 2 else (1 if region <= 5 else (2 if region <= 9 else (3 if region <= 13 else 4)))
        for (i, j, kind, pos) in planned:
            giver_cs, giver_en, sprite, chain = CONTACTS[i]
            last = j == len(chain) - 1
            qid = f"field_{region:02d}_{i + 1}_{j + 1}"
            q = {"id": qid, "type": "field", "action": kind, "region": region,
                 "map": name, "giver": f"field_{region:02d}_{i + 1}",
                 "giver_cs": giver_cs, "giver_en": giver_en, "sprite": sprite,
                 "contact": list(contact_pos[i]), "site": list(pos),
                 "prerequisites": [f"field_{region:02d}_{i + 1}_{j}"] if j else (["r1_boss"] if region == 1 else []),
                 "rewards": {"xp": 24 + region * 9 + j * 12 + (10 if kind in ("hunt", "cache") else 0),
                             "gold": 8 + region * 3 + j * 5 + (6 if kind == "cache" else 0)}}
            variant = kind
            if kind == "repair":
                variant = "rock_big" if (i == 2 and region % 2 == 0) or (i == 6 and j == 0) else ("cart" if i == 6 or (i == 7 and region % 2) else "log")
                q["obstacle"] = variant if variant != "log" else "log"
            pool = STORIES["repair" if variant == "log" else variant]
            title_cs, title_en, story_cs, story_en = pool[(region + i + j) % len(pool)]
            fill = {"kraj": cs, "en": en, "enemy": enemy_cs, "enemy_en": enemy_en}
            q["title_cs"], q["title_en"] = title_cs.format(**fill), title_en.format(**fill)
            q["story_cs"], q["story_en"] = story_cs.format(**fill), story_en.format(**fill)
            if kind == "cache":
                q.update(enemy=enemy, guards=1 + (region + i) % 2 + (1 if region >= 10 else 0))
            if kind == "hunt":
                q.update(enemy=enemy, guards=2 + j + (1 if region >= 6 else 0))
            if kind in ("repair", "cache"):
                q["lesson"] = _lesson(region, i, j, used)
                q["concepts"] = ["expressions", "return"] + {1: [], 2: ["conditions"], 3: ["conditions", "loops"]}[q["lesson"]["phase"]]
            items = []
            if kind == "cache":
                items.append({"slot": "ring" if i == 2 else "armor", "tier": TIERS[min(rank + 1, 5)]})
            if last and kind != "cache":
                items.append({"slot": ITEM_SLOTS[i], "tier": TIERS[min(rank + 1, 5)]})
            if items:
                q["rewards"]["items"] = items
            catalog.append(q)
    # Keep authored forest objectives stable when the trail and clearings are repainted.
    forest_sites = {
        "field_02_2_1": [94, 59], "field_02_4_2": [119, 66], "field_02_4_3": [71, 92],
        "field_02_7_2": [87, 75], "field_02_8_1": [67, 22], "field_02_8_2": [84, 47],
    }
    for q in catalog:
        if q["id"] in forest_sites:
            q["site"] = forest_sites[q["id"]]
    # The patrol gives the follow-up in the field. The cache pays out on the spot.
    dispatch = next(q for q in catalog if q["id"] == "field_02_2_1")
    followup = next(q for q in catalog if q["id"] == "field_02_2_2")
    dispatch["story_cs"] = "Dones mapu lesní hlídce. Až ji převezme, řekne ti o nedaleké skrýši."
    dispatch["story_en"] = "Deliver the map to the woodland patrol. They'll tell you about a nearby cache."
    dispatch["handoff_giver"] = "field_02_patrol"
    followup.update(giver=dispatch["handoff_giver"], giver_cs="Lesní hlídka", giver_en="Woodland patrol",
                    contact=dispatch["site"], sprite="npc_guard", shared_contact=True, reward_at_site=True, chain_giver=dispatch["giver"])
    followup["story_cs"] = "Od hlídky pokračuj ke skrýši. Poraž stráže, oprav kód zámku a vyzvedni si odměnu přímo z bedny."
    followup["story_en"] = "Head to the cache from the patrol. Defeat its guards, fix the lock code and collect the reward from the chest."
    catalog.append(field_trial(followup, "field_02_trial", [114, 63], "watch",
        ("Lesní zkouška: koho zastavit?", "Woodland trial: whom to stop?"),
        ("U runy na stezce nastav hlídací kouzlo. Má zablokovat vlka, ale pustit pocestného.",
         "At the trail rune, configure the ward to stop a wolf but let a traveler through."),
        "int straz(int druh)", "return 1;", "if (druh == 1) return 1; return 0;",
        [(1, 1), (2, 0), (0, 0)], 2, ["conditions"],
        ("Druh 1 je vlk a druh 2 pocestný. Vrať 1 jen pro vlka. Pro ostatní vrať 0.",
         "Type 1 is a wolf; type 2 is a traveler. Return 1 only for the wolf and 0 for everyone else.")))
    mountain = next(q for q in catalog if q["id"] == "field_03_1_2")
    catalog.append(field_trial(mountain, "field_03_trial", [58, 69], "beacons",
        ("Horská zkouška: tři runy", "Mountain trial: three runes"),
        ("Seřiď tři horské runy. Každá potřebuje postupně o jeden pulz víc.",
         "Tune the three mountain runes. Each needs one more pulse than the last."),
        "int pulzy(int pocet)", "return pocet;", "int soucet = 0; for (int i = 1; i <= pocet; i++) soucet += i; return soucet;",
        [(1, 1), (3, 6), (0, 0), (5, 15)], 3, ["loops"],
        ("Sečti čísla od 1 do počtu run včetně. Pro 0 run vrať 0.",
         "Sum the numbers from 1 through the number of runes. Return 0 for zero runes.")))
    for name in REGION_CHAIN:
        local = [q for q in catalog if q["map"] == name]
        rows = (OUT / f"{name}.txt").read_text(encoding="utf-8").splitlines()
        blocked = {tuple(q["site"]) for q in local if q["action"] in ("repair", "trial")}

        def safe(x, z):
            return 0 <= z < len(rows) and 0 <= x < len(rows[z]) and _walkable(rows[z][x]) and (x, z) not in blocked

        crossings = []
        for q in local:
            if q["action"] != "repair":
                continue
            x, z = q["site"]
            for dx, dz in ((1, 0), (0, 1)):
                if safe(x - dx, z - dz) and safe(x + dx, z + dz):
                    crossings.append((rows[z][x] not in "=dm", q["id"], (dx, dz), q))
        if not crossings:
            raise ValueError(f"No patrol crossing in {name}")
        _, _, axis, repair = min(crossings)
        repair["patrol_crossing"] = list(axis)
        repair["story_cs"] += " Po opravě začne místní hlídka znovu používat tento průchod."
        repair["story_en"] += " Once repaired, the crossing will be used by the local patrol again."
    return catalog




def field_trial(previous, qid, site, trial, title, story, signature, starter, solution, cases, phase, concepts, description):
    quest = {key: previous[key] for key in ("region", "map", "giver", "giver_cs", "giver_en", "sprite", "contact")}
    for key in ("shared_contact", "chain_giver"):
        if key in previous:
            quest[key] = previous[key]
    quest.update(id=qid, type="field", action="trial", trial=trial, site=site, prerequisites=[previous["id"]],
                 title_cs=title[0], title_en=title[1], story_cs=story[0], story_en=story[1], concepts=concepts,
                 rewards={"xp": 80, "gold": 28, "items": [{"slot": "ring", "tier": "uncommon"}]},
                 lesson={"entry": signature.split("(")[0].split()[1], "phase": phase,
                         "template": f"{signature} {{\n    {starter}\n}}",
                         "solution": f"{signature} {{\n    {solution}\n}}",
                         "tests": [{"args": [value], "expect": output, "visible": i < 2}
                                   for i, (value, output) in enumerate(cases)],
                         "desc_cs": description[0], "desc_en": description[1]})
    return quest


if __name__ == "__main__":
    path = OUT.parent / "field_quests.json"
    path.write_text(json.dumps(make_quests(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
