"""Rozmístí ve městech obyvatele, obchodníky a městské úkoly (D-273).

Čte hotové mapy (ty se nemění) a obsah z town_content.py, píše game/data/towns.json a game/data/town_quests.json.
Všechno stojí na dlažbě nebo cestě, kam se dá dojít od začátku mapy, a stranou od postav a úkolů, které tam už jsou.
Spuštění: py -3.12 tools/data/town_life.py
"""
from collections import deque
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "maps"))
from build_maps import OUT, REGION_CHAIN, _walkable
from town_content import FOLK, PLACES, QUESTS, TALK, VENDORS

SIDES = ((0, 1), (0, -1), (1, 0), (-1, 0))
PAVED = "=cs"
HOUSES = "HJVFhOM"
QUIET = ".,=*c_sdmTYAkRrLhHJVFOM#QDnluxCyzwfBt~|" \
        ""     # tyhle znaky nejsou postava, bedna, průchod ani monstrum
REWARDS = {"city": (45, 30), "citadel": (65, 50), "headers_city": (85, 75)}    # XP a zlato prvního úkolu zadavatele
PRIZES = {"city": "rare", "citadel": "epic", "headers_city": "legendary"}


class Town:
    def __init__(self, name):
        self.name = name
        self.rows = (OUT / f"{name}.txt").read_text(encoding="utf-8").splitlines()
        start = next((x, z) for z, row in enumerate(self.rows) for x, ch in enumerate(row) if ch == "@")
        self.start = start
        self.reached = {start}
        queue = deque([start])
        while queue:
            x, z = queue.popleft()
            for dx, dz in SIDES:
                cell = (x + dx, z + dz)
                if cell not in self.reached and _walkable(self.at(*cell)):
                    self.reached.add(cell)
                    queue.append(cell)
        self.houses = [(x, z) for z, row in enumerate(self.rows) for x, ch in enumerate(row) if ch in HOUSES]
        near_house = set()
        for x, z in self.houses:
            near_house.update((x + dx, z + dz) for dx in range(-8, 9) for dz in range(-8, 9))
        self.streets = sorted(cell for cell in self.reached if self.at(*cell) in PAVED and cell in near_house
                              and all(_walkable(self.at(cell[0] + dx, cell[1] + dz)) for dx, dz in SIDES))
        self.ground = sorted(cell for cell in self.reached if self.at(*cell) in PAVED + ".,d_m"
                             and all(_walkable(self.at(cell[0] + dx, cell[1] + dz)) for dx, dz in SIDES))
        self.taken = [(x, z) for z, row in enumerate(self.rows) for x, ch in enumerate(row) if ch not in QUIET and ch != " "]

    def at(self, x, z):
        return self.rows[z][x] if 0 <= z < len(self.rows) and 0 <= x < len(self.rows[z]) else " "

    def free(self, cell, apart):
        return all(max(abs(cell[0] - x), abs(cell[1] - z)) >= apart for x, z in self.taken)

    def take(self, anchor, apart=4, at_least=2.0, spots=None):
        """Nejbližší volné místo na ulici u orientačního bodu; mimo město třeba i v trávě."""
        def far(cell):
            # dům těsně na jih stojí mezi kamerou a postavou, takové místo je až poslední volba
            hidden = any(self.at(cell[0] + dx, cell[1] + dz) in HOUSES for dx in range(-1, 2) for dz in range(1, 6))
            return ((cell[0] - anchor[0]) ** 2 + (cell[1] - anchor[1]) ** 2) ** 0.5 + 9.0 * hidden
        for places, reach in ((spots or self.streets, 26), (self.ground, 40)):
            cell = min((c for c in places if far(c) >= at_least and self.free(c, apart)), key=lambda c: (far(c), c), default=None)
            if cell and far(cell) < reach:
                break
        else:
            raise ValueError(f"{self.name}: u {anchor} není volné místo")
        self.taken.append(cell)
        return cell

    def wild(self, anchor):
        """Místo za hradbami: od domů dál než 24 polí, aby tam monstra směla být (GridWorld.is_settled)."""
        ground = [c for c in self.reached if self.at(*c) in ".," and 8 < c[0] < len(self.rows[0]) - 8 and 8 < c[1] < len(self.rows) - 8
                  and all(max(abs(c[0] - x), abs(c[1] - z)) > 24 for x, z in self.houses)
                  and all(_walkable(self.at(c[0] + dx, c[1] + dz)) for dx in range(-2, 3) for dz in range(-2, 3))]
        cell = min((c for c in ground if self.free(c, 6)), key=lambda c: (abs(c[0] - anchor[0]) + abs(c[1] - anchor[1]), c))
        self.taken.append(cell)
        return cell


def job_at(town, cell, rnd):
    """Povolání podle toho, co stojí poblízku."""
    around = "".join(town.at(cell[0] + dx, cell[1] + dz) for dx in range(-7, 8) for dz in range(-7, 8))
    if "" in around or "E" in around:
        return "guard"
    if "M" in around and rnd.random() < 0.55:
        return "seller"
    wide = "".join(town.at(cell[0] + dx, cell[1] + dz) for dx in range(-14, 15) for dz in range(-14, 15))
    if ("" in wide or "" in wide) and rnd.random() < 0.4:
        return "monk"
    if "" in wide or "" in wide:
        return rnd.choice(["guard", "noble", "noble"])
    if any(ch in wide for ch in "") and rnd.random() < 0.6:
        return "farmer"
    return rnd.choice(["folk"] * 9 + ["noble"])


def make_town(name):
    town = Town(name)
    rnd = random.Random(f"obyvatelé {name}")
    for q in json.loads((OUT.parent / "field_quests.json").read_text(encoding="utf-8")):
        if q["map"] == name:
            town.taken += [tuple(q["contact"]), tuple(q["site"])]
    places = PLACES.get(name, {})
    quests = make_quests(town, places)
    vendors = [{"kind": kind, "cell": town.take(places[place])} for kind, place in VENDORS.get(name, [])]
    if name not in VENDORS and name not in ("village", "swamp"):     # ty dva mají svého obchodníka z příběhu
        vendors.append({"kind": "pedlar", "cell": town.take(town.start, 3, 3.0, town.ground)})
    folk = []
    spots = [c for c in town.streets]
    rnd.shuffle(spots)
    for apart in (9, 7, 5, 4, 3):
        for cell in spots:
            if len(folk) >= FOLK.get(name, 0):
                break
            if town.free(cell, 3) and all(max(abs(cell[0] - f["cell"][0]), abs(cell[1] - f["cell"][1])) >= apart for f in folk):
                folk.append({"cell": cell, "job": job_at(town, cell, rnd)})
    folk.sort(key=lambda f: (f["cell"][1], f["cell"][0]))
    return {"vendors": vendors, "folk": folk}, quests


def make_quests(town, places):
    region = REGION_CHAIN.index(town.name) + 1
    out = []
    for number, giver in enumerate(QUESTS.get(town.name, []), 1):
        contact = town.take(places[giver["place"]])
        before = None
        for step, q in enumerate(giver["quests"], 1):
            xp, gold = REWARDS[town.name]
            hunt = q["action"] == "hunt"
            if hunt:
                side = places["gate_n" if q["site"].endswith("_n") else "gate_s" if "gate_s" in places else "south"]
                site = town.wild(side)
            else:
                site = town.take(places[q["site"]], 4, 5.0)
            qid = f"town_{region:02d}_{number}_{step}"
            rewards = {"xp": round(xp * (1.5 if hunt else 1.2 if step > 1 else 1)), "gold": round(gold * (2 if hunt else 1.4 if step > 1 else 1))}
            if hunt:
                rewards["items"] = [{"slot": "helmet", "tier": PRIZES[town.name]}]
            entry = {"id": qid, "type": "field", "town": True, "action": q["action"], "region": region, "map": town.name,
                     "giver": f"town_{region:02d}_{number}", "giver_cs": giver["cs"], "giver_en": giver["en"], "sprite": giver["sprite"],
                     "contact": contact, "site": site, "prerequisites": [before] if before else [], "rewards": rewards}
            for key in ("title", "story"):
                entry[key + "_cs"], entry[key + "_en"] = q[key]
            for key in ("thanks", "prompt", "goal_name", "found"):
                if q.get(key):
                    entry[key] = {"cs": q[key][0], "en": q[key][1]}
            for key in ("object", "count", "enemy", "guards"):
                if key in q:
                    entry[key] = q[key]
            if "person" in q:
                entry["person"] = dict(zip(("cs", "en", "sprite"), q["person"]))
            if "champion" in q:
                entry["champion"] = dict(zip(("cs", "en", "strength"), q["champion"]))
            out.append(entry)
            before = qid
    return out


def main():
    towns, quests = {}, []
    for name in REGION_CHAIN:
        towns[name], own = make_town(name)
        quests += own
    data = {"talk": {who: [{"cs": cs, "en": en} for cs, en in lines] for who, lines in TALK.items()}, "maps": towns}
    text = json.dumps(data, ensure_ascii=False, indent=1)
    (OUT.parent / "towns.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    (OUT.parent / "town_quests.json").write_text(json.dumps(quests, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, town in towns.items():
        jobs = [f["job"] for f in town["folk"]]
        print(f"{name:14} obchodníků {len(town['vendors']):2}  obyvatel {len(jobs):3}  úkolů {sum(q['map'] == name for q in quests):2}  "
              + ", ".join(f"{j} {jobs.count(j)}" for j in sorted(set(jobs))))


if __name__ == "__main__":
    main()
