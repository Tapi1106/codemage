"""Co je ve filmu vidět → co má být slyšet.

Loutky a tvorové hlásí obecné události (`impact`, `step`, `whoosh`), ale film jich ukazuje víc a přesněji: ze záznamu
animace (trace.json) je poznat, která tlama se v detailu otevřela, čím boss udeřil, která noha dosedla a co mu máchá.
Tenhle modul to přečte a dělá tři věci:

  find()         seznam viditelných dějů (Act) – tlama v detailu, úder a čím, došlapy nohou, pád, křídla, řetěz v ruce
  choreograph()  přepíše události tak, aby každý děj zavolal vlastní zvuk: řetěz není rána do kamene, kouzlo na holi
                 není dupnutí, hmyz nemá podrážky ani hrdlo šelmy, dvě hlavy mají dva hlasy. A drobnosti mimo obraz ustoupí.
  coverage()     přejímka: ve výsledném mixu hledá k ději jeho zvuk; co chybí nebo nese cizí materiál, je vada

Scéna může zvuk říct sama – co přijde se stejným časem a druhem, to se nepřidává. Vypnout jde celé
(META["sound"]["choreography"] = False). Živel kouzla bosse, který rig nehlásí, říká
META["sound"]["elements"] = {"tag tvora": "light"}. Vlákna a záře z vfx v záznamu nejsou – ty musí ohlásit scéna.
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass, field

import numpy as np

CLOSE_WIDTH = 8.5          # m: záběr užší než tohle (v místě tlamy) je detail – hlava je velká a otevřená tlama musí znít
HAND_WIDTH = 6.0           # m: totéž pro řetěz v ruce
JAW_OPEN = 0.22            # od jakého otevření je tlama vidět jako otevřená
JAW_SNAP = 0.35            # o tolik se musí otevřít během SNAP_TIME, aby to bylo trhnutí
SNAP_TIME = 0.2
SECOND_HEAD = 0.11         # s: druhá hlava se ozve o chvilku později než první
WING_SPEED = 5.0           # m/s špičky křídla vůči tělu
CHAIN_SPEED = 0.8          # m/s článku řetězu
SPELL_BIRTH = 1 / 6        # s před zásahem se kouzlo na holi rozsvítí (film/creature.py)
VOICES = ("roar", "growl", "hiss", "howl", "snarl")
SOFT_STAFF = 0.45          # slabší ťuknutí hole mimo obraz se nehraje vůbec


@dataclass
class Act:
    kind: str                                  # mouth | snap | strike | leg | landing | fall | wings | chain | paw
    t: float
    actor: str
    pos: list
    info: dict = field(default_factory=dict)

    def label(self) -> str:
        names = {"mouth": "otevřená tlama v detailu", "snap": "tlama vyjede do útoku", "strike": "úder", "leg": "došlap nohou hmyzu",
                 "landing": "přistání na nohy", "fall": "pád těla", "wings": "třepot křídel", "chain": "řetěz v ruce", "paw": "došlap tlapy"}
        more = {"strike": self.info.get("tool"), "mouth": f"hlava {self.info.get('head')}"}.get(self.kind)
        return names[self.kind] + (f" ({more})" if more else "")


def _roll(*parts) -> float:
    """Losování 0..1 stálé pro tentýž děj (rozestupy nohou, síla), ať je mix pokaždé stejný."""
    return int.from_bytes(hashlib.sha1("|".join(map(str, parts)).encode()).digest()[:8], "little") / 2 ** 64


# =================================================================================================
# Z čeho tvor je a čím bije
# =================================================================================================
def body_of(joints) -> str:
    """Materiál těla podle jmen kloubů rigu: chitin | fur | armor | cloth | stone."""
    names = list(joints)
    if any(n.startswith("mand_") for n in names):
        return "chitin"
    if any(n.endswith("_paw") for n in names):
        return "fur"
    if any(n in ("sword", "visor", "shield") for n in names):
        return "armor"
    if any(n.startswith(("ch_", "robe_", "cloak_")) for n in names):
        return "cloth"
    return "stone"


def _tool(creature: dict, still: bool) -> str:
    """Čím úder zasáhl: kloub nejblíž místu, kterým rig míří. still = místo stálo celou dobu na cíli (střela kouzla)."""
    joints, body = creature["joints"], body_of(creature["joints"])
    if still:
        return "spell"
    at = creature["effector"]
    near = sorted((math.dist(p, at), n) for n, p in joints.items())
    names = [n for d, n in near if d <= near[0][0] + 0.3]
    if any(n.startswith(("ch_", "end_")) for n in names):
        return "chain"
    if any(n in ("sword", "shield") for n in names):
        return "blade"
    if body == "chitin":
        return "mandibles"
    if body == "fur":
        return "jaws" if any(n.startswith(("maw", "jaw", "head")) for n in names) else "claws"
    return "fist" if body == "stone" else "hand"


def _creature(frame: dict, tag: str) -> dict | None:
    c = (frame.get("creatures") or {}).get(tag)
    return c if c and c.get("visible", True) else None


def _spans(frames: list, tag: str, wanted) -> list:
    """Souvislé úseky snímků [(první, poslední)], ve kterých platí wanted(tvor)."""
    out, begin = [], None
    for i, frame in enumerate(frames):
        c = _creature(frame, tag)
        ok = bool(c and wanted(c))
        if ok and begin is None:
            begin = i
        elif not ok and begin is not None:
            out.append((begin, i - 1))
            begin = None
    if begin is not None:
        out.append((begin, len(frames) - 1))
    return out


# =================================================================================================
# Hledání dějů
# =================================================================================================
def find(events: list, trace: dict | None, cam) -> list[Act]:
    """Viditelné děje ze záznamu animace. Událostmi se jen zpřesní okamžik zásahu (rig ho hlásí jako `impact`)."""
    frames = (trace or {}).get("frames") or []
    if not frames or not cam.ok:
        return []
    acts = []
    for tag in sorted({tag for f in frames for tag in (f.get("creatures") or {})}):
        sample = next((c for c in (_creature(f, tag) for f in frames) if c), None)
        if sample is None:
            continue
        joints = sample["joints"]
        mine = [e for e in events if e.get("actor") == tag]
        acts += _mouths(frames, tag, joints, cam, events)
        acts += _strikes(frames, tag, mine, cam)
        acts += _falls(frames, tag, mine)
        if len(sample.get("feet") or {}) > 4:
            acts += _legs(frames, tag)
        if any(n.startswith("wtip") for n in joints):
            acts += _wings(frames, tag, joints, cam)
        if any(re.match(r"ch_[lr]_", n) for n in joints):
            acts += _chains(frames, tag, joints, cam)
        if body_of(joints) == "fur":
            acts += [Act("paw", e["t"], tag, e.get("pos")) for e in mine if e["kind"] == "step" and not e.get("quiet")]
    return sorted(acts, key=lambda a: a.t)


def _width(frame: dict, pos) -> float:
    """Jak široký výřez světa kamera v místě pos ukazuje (m)."""
    return 2 * math.dist(pos, frame["cam"]) * math.tan(math.radians(frame.get("fov", 40.0)) / 2)


def _visible(cam, pos, i: int, slack: float = 0.5) -> bool:
    return float(cam.outside(pos, np.array([i]))[0]) <= slack


def _mouths(frames, tag, joints, cam, events) -> list[Act]:
    """Otevřená tlama v detailu a prudké otevření do útoku. Dvouhlavý tvor má v detailu dvě tlamy a potřebuje dva
    hlasy. Řev (akce roar), úder a pád mají vlastní zvuk, tam se nic nehledá."""
    heads = sorted(n for n in joints if re.fullmatch(r"maw_[a-c]", n)) or sorted(n for n in joints if re.fullmatch(r"jaw_[a-c]", n))
    spoken = [e["t"] for e in events if e["kind"] in VOICES and e.get("actor", "") in (tag, "")]
    busy = ("roar", "attack", "hit", "fall")
    out = []
    for a, b in _spans(frames, tag, lambda c: c.get("jaw", 0) >= JAW_OPEN and c.get("action") not in busy):
        cuts = [i for i in range(a + 1, b + 1) if frames[i].get("cut")]
        for lo, hi in zip([a] + cuts, [i - 1 for i in cuts] + [b]):
            first = next((i for i in range(lo, hi + 1) if _visible(cam, frames[i]["creatures"][tag]["mouth"], i)
                          and _width(frames[i], frames[i]["creatures"][tag]["mouth"]) <= CLOSE_WIDTH), None)
            if first is None or hi - first < 4:
                continue
            t0, t1 = frames[first]["t"], frames[hi]["t"]
            c = frames[first]["creatures"][tag]
            seen = [h for h in heads if _visible(cam, c["joints"][h], first)]
            seen.sort(key=lambda h: math.dist(c["joints"][h], frames[first]["cam"]))
            own = sum(t0 - 0.6 <= s <= t1 + 0.2 for s in spoken)                   # hlasy, které dala scéna
            for k, head in enumerate(seen or [""]):
                out.append(Act("mouth", round(t0 + 0.08 + k * SECOND_HEAD, 4), tag, c["joints"][head] if head else c["mouth"],
                               {"head": (head or "mouth")[-1], "mode": "low" if k == 0 else "high", "end": t1, "own": own > k}))
    # trhnutí: tlama se během pětiny sekundy rozevře
    k, last = max(1, int(round(SNAP_TIME * cam.fps))), -9.0
    for i in range(k, len(frames)):
        now, was = _creature(frames[i], tag), _creature(frames[i - k], tag)
        if not now or not was or now.get("action") in busy or any(frames[j].get("cut") for j in range(i - k + 1, i + 1)):
            continue
        if now["jaw"] - was["jaw"] >= JAW_SNAP and now["jaw"] >= 0.6 and frames[i]["t"] - last > 0.8 \
                and _visible(cam, now["mouth"], i) and _width(frames[i], now["mouth"]) <= CLOSE_WIDTH:
            last = frames[i]["t"]
            head = min(heads, key=lambda h: math.dist(now["joints"][h], frames[i]["cam"])) if heads else ""
            t = round(last - SNAP_TIME / 2, 4)
            out.append(Act("snap", t, tag, now["joints"][head] if head else now["mouth"],
                           {"head": (head or "mouth")[-1], "own": any(abs(s - t) < 0.3 for s in spoken)}))
    return out


def _strikes(frames, tag, mine, cam) -> list[Act]:
    out = []
    for a, b in _spans(frames, tag, lambda c: c.get("action") == "attack" and c.get("effector") and c.get("strike")):
        cs = [frames[i]["creatures"][tag] for i in range(a, b + 1)]
        gap = [math.dist(c["effector"], c["strike"]) for c in cs]
        still = max(gap) < 0.05
        times = [e["t"] for e in mine if e["kind"] in ("impact", "stomp", "chain", "bite", "spell") and e.get("action") != "swing"
                 and e.get("part", "hit") == "hit" and frames[a]["t"] - 0.02 <= e["t"] <= frames[b]["t"] + 0.1]
        if not times and not still:
            times = [frames[a + int(np.argmin(gap))]["t"]]
        for t in times[:1]:
            i = min(b, max(a, int(round(t * cam.fps))))
            c = frames[i]["creatures"][tag]
            out.append(Act("strike", t, tag, c["strike"], {"tool": _tool(c, still), "from": _launch(c), "staff": _staff_near(frames[i], c["strike"]),
                                                           "body": body_of(c["joints"])}))
    return out


def _launch(c: dict) -> list:
    """Odkud kouzlo vyletí: krystal nebo hůl tvora, jinak jeho ruka nebo tlama."""
    for name in ("crystal", "staff", "fing_r", "claw_r"):
        if name in c["joints"]:
            return c["joints"][name]
    return c.get("mouth") or c["pos"]


def _staff_near(frame: dict, at) -> bool:
    """Drží u zasaženého místa někdo hůl? (zásah pak zazní o dřevo)"""
    return any("staff_top" in a.get("joints", {}) and math.dist(a["joints"].get("chest", a["pos"]), at) < 1.8
               for a in (frame.get("actors") or {}).values() if a.get("visible", True))


def _falls(frames, tag, mine) -> list[Act]:
    out = []
    for a, b in _spans(frames, tag, lambda c: c.get("action") == "fall"):
        body = body_of(frames[a]["creatures"][tag]["joints"])
        out += [Act("fall", e["t"], tag, e.get("pos"), {"body": body, "strength": float(e.get("strength", 1.0))}) for e in mine
                if e["kind"] in ("impact", "stomp", "crash") and frames[a]["t"] <= e["t"] <= frames[b]["t"] + 0.1]
    return out


def _legs(frames, tag) -> list[Act]:
    """Došlapy tvora s více než čtyřma nohama: náběžné hrany `planted`. Nohy, které dosednou do 3 snímků po sobě,
    jsou jeden došlap trojnožky; když po letu dosednou skoro všechny naráz, je to přistání."""
    edges, was, air, age = [], None, 0, 0                         # air = kolik snímků v kuse žádná noha nestojí, age = jak dlouho je tvor vidět
    for i, frame in enumerate(frames):
        c = _creature(frame, tag)
        now = dict((c or {}).get("planted") or {})
        if was is not None and age >= 3 and not frame.get("cut"):      # tvor, který se právě objevil, nedošlápl
            edges += [(i, foot, air >= 3) for foot, down in sorted(now.items()) if down and not was.get(foot)]
        age = age + 1 if c else 0
        air = air + 1 if c and not any(now.values()) else 0
        was = now if c else None
    out, k = [], 0
    while k < len(edges):
        group = [e for e in edges[k:] if e[0] - edges[k][0] <= 2]
        k += len(group)
        i = group[0][0]
        feet = frames[i]["creatures"][tag].get("feet") or {}
        spots = [feet[f] for _, f, _ in group if f in feet]
        if spots:
            out.append(Act("landing" if group[0][2] and len(group) >= 4 else "leg", frames[i]["t"], tag, spots[0], {"spots": spots}))
    return out


def _wings(frames, tag, joints, cam) -> list[Act]:
    """Úseky, kdy špička křídla vůči tělu kmitá rychleji než WING_SPEED (průměr pěti snímků)."""
    tips = [n for n in joints if n.startswith("wtip")]
    body = "torso" if "torso" in joints else next(iter(joints))
    speed = np.zeros(len(frames) + 1)
    for i in range(1, len(frames)):
        a, b = _creature(frames[i - 1], tag), _creature(frames[i], tag)
        if not a or not b or frames[i].get("cut") or b.get("action") == "roar" or not any(_visible(cam, b["joints"][n], i, 6.0) for n in tips):
            continue
        rel = [[np.subtract(c["joints"][n], c["joints"][body]) for n in tips] for c in (a, b)]
        speed[i] = max(float(np.linalg.norm(q - p)) for p, q in zip(*rel)) * cam.fps
    level = np.convolve(speed, np.ones(5) / 5, mode="same")
    level[-1] = 0.0
    out, begin = [], None
    for i, v in enumerate(level):
        if v >= WING_SPEED and begin is None:
            begin = i
        elif v < WING_SPEED * 0.6 and begin is not None:
            if (i - begin) / cam.fps >= 0.25:
                c = next(c for c in (_creature(f, tag) for f in frames[begin:]) if c)
                out.append(Act("wings", frames[begin]["t"], tag, c["joints"][body], {"length": round((i - begin) / cam.fps, 2)}))
            begin = None
    return out


def _chains(frames, tag, joints, cam) -> list[Act]:
    """Ruka v detailu pohne řetězem: článek přejde přes CHAIN_SPEED. Švih do úderu se počítá jako úder, ne tady."""
    links = [n for n in joints if re.match(r"ch_[lr]_", n)]
    out, last = [], -9.0
    for i in range(1, len(frames)):
        a, b = _creature(frames[i - 1], tag), _creature(frames[i], tag)
        if not a or not b or frames[i].get("cut") or b.get("action") != "idle":
            continue
        moving = [(math.dist(a["joints"][n], b["joints"][n]) * cam.fps, n) for n in links
                  if _width(frames[i], b["joints"][n]) <= HAND_WIDTH and _visible(cam, b["joints"][n], i)]
        if moving and max(moving)[0] >= CHAIN_SPEED:
            if frames[i]["t"] - last > 0.35:                      # nový pohyb, ne pokračování předchozího
                out.append(Act("chain", frames[i]["t"], tag, b["joints"][max(moving)[1]]))
            last = frames[i]["t"]
    return out


# =================================================================================================
# Přepis událostí
# =================================================================================================
def choreograph(events: list, trace: dict | None, cam, cfg: dict | None = None) -> list:
    """Události filmu doplněné o zvuky, které si říká obraz. Vstupní seznam se nemění."""
    cfg = cfg or {}
    out = [dict(e) for e in events]
    if cfg.get("choreography") is False:
        return out
    acts = find(out, trace, cam)
    bodies = _bodies(trace)
    scales = {tag: a.get("scale", 1.0) for f in ((trace or {}).get("frames") or [])[:1] for tag, a in (f.get("actors") or {}).items()}
    for e in out:                                                 # tvor zní podle toho, z čeho je
        who = e.get("actor", "")
        if e["kind"] == "step" and bodies.get(who) == "fur" and not e.get("landing"):
            e["paw"] = True
        if e["kind"] == "step" and scales.get(who, 1.0) < 0.8:
            e["child"] = True
        if e["kind"] in ("roar", "growl") and bodies.get(who) == "chitin":
            e["creature"] = "insect"
    makers = {"mouth": _say_mouth, "snap": _say_mouth, "strike": _say_strike, "fall": _say_fall, "leg": _say_legs, "landing": _say_legs,
              "wings": _say_wings, "chain": _say_chain}
    replaced: set = set()                                         # id() obecných událostí, které nahradil vlastní zvuk děje
    add = [new for act in acts if act.kind in makers for new in makers[act.kind](act, out, replaced, bodies, cfg.get("elements") or {})]
    out = [e for e in out if id(e) not in replaced] + add
    loud = VOICES + ("chain", "buzz", "spell")
    for e in out:                                                 # vedle vlastního hlasu nebo zbraně svist jen podkresluje
        if e["kind"] == "whoosh" and any(o["kind"] in loud and o.get("actor") == e.get("actor") and -0.25 <= o["t"] - e["t"] <= 0.35 for o in out):
            e.update(gain=e.get("gain", 0.0) - 4.0, quiet=True)
        if e["kind"] in ("leg", "buzz") and any(o["kind"] in ("bite", "chain", "spell") and o.get("actor") == e.get("actor")
                                                and -0.35 <= o["t"] - e["t"] <= (0.35 if e["kind"] == "buzz" else 0.05) for o in out):
            e.update(gain=e.get("gain", 0.0) - 4.0, quiet=True)   # vlastní zásah tvora je víc než jeho nohy a křídla
        if e["kind"] == "step" and any(
                (o["kind"] == "leg" and o.get("actor") != e.get("actor") and abs(o["t"] - e["t"]) <= 0.06)
                or (o["kind"] in ("stomp", "impact") and -0.2 <= o["t"] - e["t"] <= 0.06)
                or (o["kind"] == "roar" and o.get("actor") == e.get("actor") and abs(o["t"] - e["t"]) <= 0.1) for o in out):
            e.update(gain=e.get("gain", 0.0) - 3.0, quiet=True)   # krok pod ranou, řevem nebo došlapem obra: jeden dopad, ne dva
    return _recede(sorted(out, key=lambda e: e["t"]), cam)


def _bodies(trace) -> dict:
    out: dict = {}
    for frame in (trace or {}).get("frames") or []:
        for tag, c in (frame.get("creatures") or {}).items():
            if tag not in out:
                out[tag] = body_of(c["joints"])
    return out


def _own(out: list, act: Act, kinds, reach: float) -> list:
    """Události téhož tvora daných druhů do `reach` sekund od děje."""
    return [e for e in out if e["kind"] in kinds and e.get("actor") == act.actor and abs(e["t"] - act.t) <= reach]


def _say_mouth(act, out, replaced, bodies, elements) -> list:
    if act.info["own"]:
        return []
    voice = {"chitin": "insect", "stone": "stone", "cloth": "reptile"}.get(bodies[act.actor], "beast")
    mode = act.info.get("mode", "snap")                           # hrozba v detailu je tišší než trhnutí do skoku po ní
    return [{"t": act.t, "kind": "snarl", "actor": act.actor, "pos": act.pos, "strength": {"low": 0.7, "high": 0.9, "snap": 1.0}[mode], "mode": mode,
             "creature": voice, "head": act.info["head"]}]


def _say_strike(act, out, replaced, bodies, elements) -> list:
    tool, t = act.info["tool"], act.t
    if _own(out, act, ("chain", "spell", "bite"), 0.06):          # scéna už zásah řekla sama
        return []
    old = _own(out, act, ("impact", "stomp"), 0.06)
    base = {"actor": act.actor, "pos": act.pos, "strength": max([0.75] + [float(e.get("strength", 1.0)) for e in old])}
    if tool == "chain":
        new = [dict(base, t=t - 0.075, kind="chain", action="swing"), dict(base, t=t, kind="chain", action="hit")]
    elif tool == "spell":
        el = elements.get(act.actor, "arcane")
        half = [(a + b) / 2 for a, b in zip(act.info["from"], act.pos)]
        new = [dict(base, t=t - SPELL_BIRTH, kind="spell", part="flick", element=el, pos=act.info["from"]),
               dict(base, t=t - SPELL_BIRTH * 0.42, kind="spell", part="flight", element=el, pos=half),
               dict(base, t=t, kind="spell", part="hit", element=el, staff=act.info["staff"])]
    elif tool in ("mandibles", "jaws"):
        new = [dict(base, t=t, kind="bite", creature="insect" if tool == "mandibles" else "beast")]
    elif tool == "blade":
        new = [dict(base, t=t, kind="impact", material="metal")]
    else:                                                         # kamenná pěst: rána, kterou hlásí rig, sedí
        return []
    replaced.update(id(e) for e in old)
    return new


def _say_fall(act, out, replaced, bodies, elements) -> list:
    old = [e for e in _own(out, act, ("impact", "stomp"), 0.01)]
    if act.info["body"] == "stone" or not old:
        return []
    replaced.update(id(e) for e in old)
    return [{"t": act.t, "kind": "crash", "actor": act.actor, "pos": act.pos, "strength": min(1.2, act.info["strength"] + 0.2),
             "material": act.info["body"]}]


def _say_legs(act, out, replaced, bodies, elements) -> list:
    """Trojnožka dosedne po 15–45 ms, první dotyk nejsilnější; při přistání ještě celé tělo klesne do kloubů."""
    if _own(out, act, ("leg",), 0.1):
        return []
    replaced.update(id(e) for e in _own(out, act, ("step",), 0.13))
    landing = act.kind == "landing"
    new, t = [], act.t
    for k, spot in enumerate(act.info["spots"][:3]):
        power = (1.0 if landing else 0.74) * (1.0 if k == 0 else 0.6 + 0.25 * _roll(act.actor, act.t, k))
        new.append({"t": round(t, 4), "kind": "leg", "actor": act.actor, "pos": spot, "strength": round(power, 3), "foot": str(k)})
        t += 0.017 + 0.026 * _roll(act.t, act.actor, "gap", k)
    if landing:
        new.append({"t": round(act.t + 0.1, 4), "kind": "crash", "actor": act.actor, "pos": act.pos, "strength": 0.55, "material": bodies[act.actor]})
    return new


def _say_wings(act, out, replaced, bodies, elements) -> list:
    if _own(out, act, ("buzz",), 0.3):
        return []
    new, t, left = [], act.t, act.info["length"]
    while left > 0.2:                                             # dlouhý let: několik třepotů, ne jedna deka
        length = min(left, 0.7 + 0.5 * _roll(act.actor, round(t, 2)))
        new.append({"t": round(t + 0.05, 4), "kind": "buzz", "actor": act.actor, "pos": act.pos, "strength": 0.8, "length": round(length, 1)})
        t, left = t + length + 0.12, left - length - 0.12
    return new


def _say_chain(act, out, replaced, bodies, elements) -> list:
    if _own(out, act, ("chain",), 0.3):
        return []
    return [{"t": act.t, "kind": "chain", "actor": act.actor, "pos": act.pos, "strength": 0.9, "action": "touch"}]


def _recede(out: list, cam) -> list:
    """Hierarchie kolem děje: slabé ťuknutí hole mimo obraz nezazní a krok, hůl nebo leknutí mimo obraz ustoupí, když ve stejné
    chvíli zní něco, co je vidět. Drobnosti pod okrajem záběru nesmějí přeřvat detail, na který se divák dívá."""
    if not cam.ok:
        return out
    seen = []
    for e in out:
        k = min(len(cam.times) - 1, max(0, int(round(e["t"] * cam.fps))))
        seen.append(e.get("pos") is None or _visible(cam, e["pos"], k, 1.0))
    kept = []
    spells = [o["t"] for o in out if o["kind"] in ("cast", "spell") or (o["kind"] == "impact" and o.get("element"))]
    bodies = [o["t"] for o in out if o["kind"] == "body" and float(o.get("strength", 1.0)) >= SOFT_STAFF]
    for e, here in zip(out, seen):
        if e["kind"] == "staff_tap" and float(e.get("strength", 1.0)) < SOFT_STAFF and not e.get("quiet") \
                and (any(-0.1 <= t - e["t"] <= 0.35 for t in spells) or any(abs(t - e["t"]) <= 0.12 for t in bodies)):
            e = dict(e, gain=e.get("gain", 0.0) - 6.0, quiet=True)    # přešlápnutí s holí těsně před výbojem nebo u padajícího těla
        if e["kind"] in ("staff_tap", "step", "gear", "gasp") and not here and not e.get("landing") and not e.get("quiet"):
            if e["kind"] == "staff_tap" and float(e.get("strength", 1.0)) < SOFT_STAFF:
                continue
            if any(there and o.get("actor") != e.get("actor") and o["kind"] not in ("loop", "aura", "cloth") and not o.get("quiet")
                   and abs(o["t"] - e["t"]) <= 0.2 for o, there in zip(out, seen)):
                e = dict(e, gain=e.get("gain", 0.0) - 5.0, quiet=True)
        kept.append(e)
    return kept


# =================================================================================================
# Přejímka: má každý viditelný děj svůj zvuk?
# =================================================================================================
def coverage(events: list, trace: dict | None, cam, instances: list) -> tuple[list, list]:
    """Projde viditelné děje a v hotovém mixu k nim hledá zvuk správného druhu. Vrací (řádky, vady).

    Neptá se, jestli se choreografie spustila, ale co opravdu zní: `instances` jsou vyrobené zvuky mixu."""
    rows, problems, used = [], [], set()
    bodies = _bodies(trace)

    def near(act, names, before, after, anyone=False):
        return [i for i in instances if i.sound.startswith(names) and -before <= i.t - act.t <= after
                and (i.actor == act.actor or (anyone and not i.actor))]
    for act in find(events, trace, cam):
        fault = ""
        if act.kind in ("mouth", "snap"):
            before, after = (0.7, act.info["end"] - act.t + 0.25) if act.kind == "mouth" else (0.25, 0.25)
            found = [i for i in near(act, tuple(v + "_" for v in VOICES), before, after, True) if id(i) not in used]
            if found:                                             # jeden hlas patří jedné hlavě
                used.add(id(min(found, key=lambda i: abs(i.t - act.t))))
            else:
                fault = "nemá vlastní hlas"
        elif act.kind == "strike":
            tool = act.info["tool"]
            need = {"chain": ("chain_hit",), "spell": ("impact_", "parry"), "mandibles": ("bite_insect",), "jaws": ("bite_beast",),
                    "blade": ("hit_metal",)}.get(tool, ("stomp_", "hit_"))
            wrong = near(act, ("stomp_", "hit_stone", "hit_earth"), 0.08, 0.08) if tool not in ("fist", "hand", "claws") else []
            if wrong:
                fault = f"zní jako {wrong[0].sound} (cizí materiál)"
            elif not near(act, need, 0.06, 0.06):
                fault = f"nemá zvuk {'/'.join(need)}"
            elif tool == "chain" and not near(act, ("chain_swing",), 0.25, 0.0):
                fault = "řetěz se rozvine beze zvuku"
            elif tool == "spell" and not near(act, ("flick_", "release_", "charge_"), 0.4, -0.05):
                fault = "kouzlo se na holi rozsvítí beze zvuku"
        elif act.kind in ("leg", "landing"):
            shoes = near(act, ("step_", "stomp_"), 0.1, 0.1)
            if shoes:
                fault = f"zní jako {shoes[0].sound} (podrážka nebo dupnutí místo krunýře)"
            elif len(near(act, ("leg",), 0.03, 0.15)) < min(2, len(act.info["spots"])):
                fault = "nohy nemají vlastní dotyky"
        elif act.kind == "fall":
            need = ("stomp_", "hit_") if act.info["body"] == "stone" else (f"crash_{act.info['body']}",)
            if not near(act, need, 0.06, 0.06):
                fault = f"tělo ({act.info['body']}) nezní svým materiálem"
        elif act.kind == "wings" and not near(act, ("buzz",), 0.3, 0.4):
            fault = "křídla kmitají beze zvuku"
        elif act.kind == "chain" and not near(act, ("chain_",), 0.3, 0.3):
            fault = "řetěz se hýbe beze zvuku"
        elif act.kind == "paw" and near(act, ("step_",), 0.05, 0.05):
            fault = "tlapa zní jako bota"
        rows.append({"t": round(act.t, 3), "kind": act.kind, "actor": act.actor, "what": act.label(), "ok": not fault, "fault": fault})
        if fault:
            problems.append(f"{act.label()} v {act.t:.2f} s ({act.actor}): {fault}")
    for i in instances:                                           # hmyz s hrdlem šelmy
        if i.kind in VOICES and bodies.get(i.actor) == "chitin" and not i.sound.endswith("_insect"):
            problems.append(f"hlas v {i.t:.2f} s ({i.actor}): hmyz zní jako {i.sound}")
    return rows, _merge(problems)


def _merge(problems: list) -> list:
    """Stejná vada u dlouhé řady došlapů je jedna vada, ne třicet řádků."""
    groups: dict = {}
    for p in problems:
        groups.setdefault(re.sub(r" v \d+\.\d+ s", "", p), []).append(p)
    return [ps[0] + (f" – a dalších {len(ps) - 1}×" if len(ps) > 1 else "") for ps in groups.values()]
