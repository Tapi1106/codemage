"""Polní úkoly jazyka a příběh jeho cechu (D-269, docs/LANGUAGES.md, část Vlastní příběh).

Postavy mimo hlavní úkoly mají v každém jazyce vlastní jména, příběhy a práci. Píšou se jako řetězce kroků:

    from errands import person, task, scout, delivery, repair, cache, hunt, gather, defend, riddle

    def fill(js):
        hana = person("Hana Světlonoška", "Hana the Lamplighter", "npc_ada")
        js.chain(2, hana, ("Zatím svítím, jak se dá.", "I keep the lamps lit as best I can."), [
            gather(("Rozházené loutky", "Scattered puppets"), ("…", "…"), ("…", "…"),
                object="crate", prompt=("Sebrat loutku", "Pick up the puppet"), count=4),
            hunt(…),
        ])

Místa, odměny a id doplní sestavení. Místa jsou ta z field_quests.json, takže se k nim vždy dá dojít.
"""
import json
import random
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "game" / "data"
SPRITES = {"npc_ada", "npc_baker", "npc_elder", "npc_guard", "npc_knight", "npc_merchant", "npc_messenger", "npc_monk",
           "npc_smith", "npc_teacher", "npc_villager"}
ENEMIES = {"slime", "slime_blue", "bug", "wolf", "skeleton", "goblin", "bandit", "golem"}
# Věci, které vypadají dobře volně v krajině. První skupinu jde i sbírat.
PIECES = {"barrel", "crate", "crystal_0", "crystal_1", "crystal_2", "rock", "torch", "woodpile", "log", "crop_veg", "crop_wheat",
          "flowerbed", "bush", "chest_wood", "event_bell", "event_lantern", "event_lectern", "event_nest", "event_stump",
          "mooring_post", "banner_0", "banner_1", "banner_2",
          # drobnosti z tools/art/find_models.py
          "find_papers", "find_letter", "find_scroll", "find_book", "find_quill", "find_key", "find_coins", "find_pouch", "find_cup",
          "find_food", "find_bottle", "find_herbs", "find_mushroom", "find_feather", "find_cloth", "find_mask", "find_puppet",
          "find_tools", "find_gear", "find_rope", "find_shards", "find_blade", "find_helmet", "find_arrows"}
OBJECTS = PIECES | {"notice_board", "rune_stone_0", "rune_stone_1", "rune_stone_2", "cart", "haystack", "sarcophagus", "bench",
                    "lantern_post", "event_cargo", "event_crystal_socket", "event_forge_blocks", "mountain_cairn", "rock_big"}
OBSTACLES = {"log", "rock_big", "cart"}
WEIGHT = {"cache": 1.3, "hunt": 1.3, "defend": 1.5, "repair": 1.1, "trial": 1.4}
GOALS = {"scout": ("Místo k prohlídce", "Place to inspect"), "delivery": ("Příjemce", "Recipient"), "riddle": ("Kdo dává hádanku", "Riddle giver"),
         "gather": ("Místo hledání", "Search area"), "defend": ("Místo obrany", "Place to defend"), "hunt": ("Doupě nestvůr", "Monster lair"),
         "cache": ("Střežená bedna", "Guarded chest")}


def person(cs, en, sprite):
    """Postava. Stejná se může objevit ve víc oblastech."""
    if sprite not in SPRITES:
        raise ValueError("postava %s neexistuje (%s)" % (sprite, ", ".join(sorted(SPRITES))))
    return {"cs": cs, "en": en, "sprite": sprite}


def task(desc, entry="main", starter="", solution="", tests=()):
    """Vlastní kódová úloha kroku repair, cache nebo trial. Bez ní krok dostane úlohu z field() své oblasti."""
    return {"template": starter, "solution": solution, "entry": entry, "desc_cs": desc[0], "desc_en": desc[1], "tests": list(tests)}


def _step(action, title, story, thanks, **more):
    return {"action": action, "title": title, "story": story, "thanks": thanks, **{k: v for k, v in more.items() if v is not None}}


def scout(title, story, thanks, object, prompt, found, goal=None):
    """Dojdi a prohlédni věc. found je to, co tam hráč zjistí."""
    return _step("scout", title, story, thanks, object=object, prompt=prompt, found=found, goal_name=goal)


def delivery(title, story, to, prompt, found, goal=None):
    """Dones něco postavě. Odměnu dá příjemce hned, found je jeho odpověď."""
    return _step("delivery", title, story, None, person=to, prompt=prompt, found=found, goal_name=goal)


def repair(title, story, by, obstacle, prompt=None, own=None, goal=None):
    """Oprav kouzlo postavě u překážky na cestě (log, rock_big, cart). Kouzlo pak překážku odvalí."""
    return _step("repair", title, story, None, person=by, obstacle=obstacle, prompt=prompt, own=own, goal_name=goal or (by["cs"], by["en"]))


def cache(title, story, thanks, enemy, guards, found=None, prompt=None, own=None, goal=None):
    """Poraz stráže u bedny a prolom její zámek kódem."""
    return _step("cache", title, story, thanks, enemy=enemy, guards=guards, found=found, prompt=prompt, own=own, goal_name=goal)


def hunt(title, story, thanks, enemy, count, champion=None, strength=2.0, object="banner_1", goal=None):
    """Poraz nestvůry. champion=(cs, en) pojmenuje posledního z nich, strength je kolikrát má víc života (1.5 až 4)."""
    crowned = {"cs": champion[0], "en": champion[1], "strength": strength} if champion else None
    return _step("hunt", title, story, thanks, enemy=enemy, guards=count, champion=crowned, object=object, goal_name=goal)


def gather(title, story, thanks, object, prompt, count=None, notes=None, found=None, goal=None):
    """Najdi věci rozházené kolem místa. notes=[(cs, en), …] je zpráva u každé z nich (stopy, svědectví), jinak stačí count."""
    return _step("gather", title, story, thanks, object=object, prompt=prompt, count=len(notes) if notes else count,
                 notes=notes, found=found, goal_name=goal)


def defend(title, story, thanks, object, prompt, waves, found=None, goal=None):
    """Ubraň místo. waves=[("bandit", 2), ("wolf", 3)] jsou vlny za sebou, první spustí hráč."""
    return _step("defend", title, story, thanks, object=object, prompt=prompt, waves=[{"enemy": e, "count": n} for e, n in waves],
                 found=found, goal_name=goal)


def riddle(title, story, by, question, code, answers, hint, why, thanks, tables=None):
    """Hádanka: postava ukáže program a ptá se, co vypíše. První z answers je správná a musí to být přesný výpis.

    hint uslyší hráč po chybě (kam se dívat, bez odpovědi), why po správné odpovědi. V SQL tables jako u predict.
    """
    return _step("riddle", title, story, thanks, person=by, goal_name=(by["cs"], by["en"]),
                 riddle={"question": question, "code": code, "answers": answers, "hint": hint, "why": why, **({"tables": tables} if tables else {})})


def trial(title, story, prompt, own):
    """Runa na stezce. Jen oblast 2 (stráž proti vlkovi) a 3 (tři runy, každá o pulz víc), obrazový efekt je daný."""
    return _step("trial", title, story, None, prompt=prompt, own=own)


def _places():
    """Oblast → místa z field_quests.json podle toho, co na nich smí být."""
    out = {}
    wild = set(json.loads((DATA / "maps" / "world_field_sites.json").read_text(encoding="utf-8")))
    for q in json.loads((DATA / "field_quests.json").read_text(encoding="utf-8")):
        region = out.setdefault(q["region"], {"map": q["map"], "contacts": [], "repair": [], "trial": [], "free": [], "quests": {}, "wild": wild})
        region["quests"][q["id"]] = q
        if not q.get("shared_contact") and q["contact"] not in region["contacts"]:
            region["contacts"].append(q["contact"])
        region[q["action"] if q["action"] in ("repair", "trial") else "free"].append(q["id"])
    return out


PLACES = _places()


def _pair(text, where, errors, least=2):
    if not text or len(text) != 2 or min(len(t.strip()) for t in text) < least:
        errors.append("%s: chybí nebo je moc krátký text %r" % (where, text))
        return {"cs": "", "en": ""}
    return {"cs": text[0].strip(), "en": text[1].strip()}


def _rewards(region, quests):
    """Oblast dá dohromady stejně zkušeností, zlata a předmětů jako v C++."""
    original = [q["rewards"] for q in PLACES[region]["quests"].values()]
    weights = [WEIGHT.get(q["action"], 1.0) for q in quests]
    for key in ("xp", "gold"):
        total = sum(r[key] for r in original)
        for q, weight in zip(quests, weights):
            q["rewards"][key] = max(1, round(total * weight / sum(weights)))
    items = [item for r in original for item in r.get("items", [])]
    giving = [q for q in quests if q["last"]] + [q for q in quests if not q["last"] and q["action"] in ("cache", "hunt", "defend")] + quests
    for i, item in enumerate(items):
        giving[i % len(giving)]["rewards"].setdefault("items", []).append(item)


def build(language_id, chains, guild, pools, errors):
    """(úkoly, úlohy podle oblastí) pro field_quests.json jazyka."""
    tasks = {str(r): list(pools.get(r, [])) for r in range(1, 18)}
    quests, guild_ends = [], []
    for region in sorted(PLACES):
        spots, local = PLACES[region], []
        rng = random.Random("%s %d" % (language_id, region))
        contacts, repairs, free, trials = (rng.sample(spots[k], len(spots[k])) for k in ("contacts", "repair", "free", "trial"))
        repairs.sort(key=lambda i: "patrol_crossing" not in spots["quests"][i])   # po první opravě začne cestou chodit hlídka
        used = 0
        for number, chain in enumerate([c for c in chains if c["region"] == region], 1):
            giver = "%s_%02d_%d" % (language_id, region, number)
            if not contacts:
                errors.append("oblast %d: je v ní víc než %d zadavatelů" % (region, len(spots["contacts"])))
                break
            contact, previous = contacts.pop(), None
            early = chain["guild"] and region == 1   # příběh cechu začíná hned ve vesnici, ostatní až po Strážci Typů
            for at, step in enumerate(chain["steps"], 1):
                action = step["action"]
                pool = {"repair": repairs, "trial": trials}.get(action, free)
                if early:
                    pool.sort(key=lambda i: i not in spots["wild"])
                quest_id = "%s_%d" % (giver, at)
                if not pool:
                    errors.append("%s: v oblasti %d už není místo pro %s" % (quest_id, region, action))
                    continue
                place = spots["quests"][pool.pop()]
                q = {"id": quest_id, "type": "field", "action": action, "region": region, "map": spots["map"], "place": place["id"],
                     "giver": giver, "giver_cs": chain["who"]["cs"], "giver_en": chain["who"]["en"], "sprite": chain["who"]["sprite"],
                     "contact": contact, "site": place["site"], "rewards": {}, "last": at == len(chain["steps"])}
                q["prerequisites"] = [previous] if previous else (["r1_q02" if early else "r1_boss"] if region == 1 else [])
                for lang, text in _pair(step["title"], quest_id + " název", errors, 4).items():
                    q["title_" + lang] = text
                for lang, text in _pair(step["story"], quest_id + " příběh", errors, 60).items():
                    q["story_" + lang] = text
                for key in ("thanks", "prompt", "found", "goal_name"):
                    if step.get(key):
                        q[key] = _pair(step[key], quest_id + " " + key, errors)
                if "goal_name" not in q and action in GOALS:
                    q["goal_name"] = dict(zip(("cs", "en"), GOALS[action]))
                _details(q, step, place, errors)
                if action in ("repair", "cache", "trial"):
                    if step.get("own"):
                        tasks[str(region)].append(step["own"])
                        q["task"] = len(tasks[str(region)]) - 1
                    elif pools.get(region):
                        q["task"] = used % len(pools[region])
                        used += 1
                previous = quest_id
                local.append(q)
            if chain["guild"] and previous:
                guild_ends.append(previous)
        if local:
            _rewards(region, local)
        quests += local
    if guild and len(guild_ends) == len(PLACES):
        final = next(q for q in quests if q["id"] == guild_ends[-1])
        final["rewards"]["relic"] = guild["relic"]
        first = next(q for q in quests if q["giver"] == final["giver"])
        first["prerequisites"] = first["prerequisites"] + guild_ends[:-1]   # závěr příběhu chce všechny předchozí kapitoly
    for q in quests:
        del q["last"]
    return quests, tasks


def _details(q, step, place, errors):
    """Údaje podle druhu akce a jejich kontrola."""
    action, where = q["action"], q["id"]
    for key in ("person", "object", "obstacle", "enemy", "guards", "champion", "count", "waves"):
        if key in step:
            q[key] = step[key]
    if action == "repair" and "patrol_crossing" in place:
        q["patrol_crossing"] = place["patrol_crossing"]
    if action == "trial":
        q["trial"] = place["trial"]
    if "notes" in step:
        q["notes"] = [_pair(n, where + " stopa", errors, 10) for n in step["notes"]]
    allowed = PIECES if action == "gather" else OBJECTS
    if "object" in q and q["object"] not in allowed:
        errors.append("%s: věc %s sem nejde dát (%s)" % (where, q["object"], ", ".join(sorted(allowed))))
    if action == "repair" and q["obstacle"] not in OBSTACLES:
        errors.append("%s: překážka je jen %s" % (where, ", ".join(sorted(OBSTACLES))))
    for enemy in [q["enemy"]] if "enemy" in q else [w["enemy"] for w in q.get("waves", [])]:
        if enemy not in ENEMIES:
            errors.append("%s: nestvůra %s neexistuje (%s)" % (where, enemy, ", ".join(sorted(ENEMIES))))
    limits = {"cache": ("guards", 1, 4), "hunt": ("guards", 1, 6), "gather": ("count", 3, 6)}
    if action in limits:
        key, low, high = limits[action]
        if not low <= (q.get(key) or 0) <= high:
            errors.append("%s: %s má být %d až %d" % (where, key, low, high))
    if action == "defend" and not (2 <= len(q["waves"]) <= 4 and all(1 <= w["count"] <= 5 for w in q["waves"])):
        errors.append("%s: obrana má 2 až 4 vlny po 1 až 5 nestvůrách" % where)
    if "champion" in q and not 1.2 <= q["champion"]["strength"] <= 4:
        errors.append("%s: strength má být 1.2 až 4" % where)
    if action == "riddle":
        _riddle(q, step["riddle"], errors)


def _riddle(q, riddle, errors):
    answers = [str(a) for a in riddle["answers"]]
    if not 3 <= len(answers) <= 4 or len(set(answers)) != len(answers):
        errors.append("%s: hádanka má 3 nebo 4 různé odpovědi" % q["id"])
    if len(riddle["code"].strip().split("\n")) > 9 or max(len(line) for line in riddle["code"].split("\n")) > 64:
        errors.append("%s: kód hádanky má nejvýš 9 řádků po 64 znacích" % q["id"])
    order = random.Random(q["id"]).sample(answers, len(answers))
    q["riddle"] = {"code": riddle["code"].strip("\n") + "\n", "answers": order, "correct": order.index(answers[0]),
                   **{key: _pair(riddle[key], "%s %s" % (q["id"], key), errors, 8) for key in ("question", "hint", "why")},
                   **({"tables": riddle["tables"]} if "tables" in riddle else {})}


def check(quests, chains):
    """Rozmanitost a úplnost celého příběhu."""
    errors, titles, stories = [], {}, {}
    for region in range(1, 18):
        local = [q for q in quests if q["region"] == region]
        actions = [q["action"] for q in local]
        here = [c for c in chains if c["region"] == region]
        if not 12 <= len(local) <= 16:
            errors.append("oblast %d má %d polních úkolů, má jich být 12 až 16" % (region, len(local)))
        if not 5 <= len(here) <= 7 or sum(c["guild"] for c in here) != 1:
            errors.append("oblast %d má %d zadavatelů a %d kapitol cechu, má jich být 5 až 7 a právě jedna" % (region, len(here), sum(c["guild"] for c in here)))
        if len(set(actions)) < 6:
            errors.append("oblast %d má jen %d druhů úkolů, má jich být aspoň 6" % (region, len(set(actions))))
        if "riddle" not in actions or actions.count("repair") + actions.count("cache") < 4 or "repair" not in actions:
            errors.append("oblast %d chce aspoň jednu hádanku, jednu opravu a dohromady aspoň 4 opravy a bedny" % region)
        if region in (2, 3) and "trial" not in actions:
            errors.append("oblast %d nemá zkušební runu (trial)" % region)
    for q in quests:
        for seen, key in ((titles, "title_cs"), (stories, "story_cs")):
            if q[key] in seen:
                errors.append("%s má stejný text jako %s" % (q["id"], seen[q[key]]))
            seen[q[key]] = q["id"]
    return errors
