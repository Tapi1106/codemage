"""Slovník událostí filmu → zvuky knihovny.

Scéna hlásí, co se stalo: `st.emit(druh, pos, síla, t=…, **údaje)`. Čas t je okamžik dopadu nebo vrcholu;
mix na něj zarovná bod synchronizace zvuku. Neznámý druh nebo neznámá hodnota údaje = chyba sestavení.

Společné údaje u všech druhů: `gain` (dB navíc), `quiet` (True = záměrně potichu, kontrola slyšitelnosti
ho přeskočí), `actor` (kdo – střídání variant zvlášť pro každou postavu). Síla události (strength) mění
hlasitost i barvu: slabší událost je i temnější a měkčí, silná jasnější. Ruchy postav (kroky, látka, hůl,
výstroj, tělo, papír) mají rozsah užší než efekty – i šoupnutí nohou na místě (síla 0,35) má být v mixu slyšet.

Slovník rozumí i tomu, co hlásí loutka, tvorové a efekty samy (film/puppet.py, creature.py, vfx.py): `body`
s údajem `part` (seat/knee/back) místo `action`, `step` se `slide` (plaz) nebo `landing` (dopad ze skoku),
`impact` tvora s `heavy` a `surface` (rána tlapou do země), `roar` velikosti „mid“, `whoosh` a `cast`
s `element` i bez něj, `spark` a `dissolve`. Prudký pohyb postavy bez hlasu (ucuknutí, leknutí) = `gasp`:
ozve se jen látka a výstroj.

Děje, které je v boji vidět, mají vlastní druhy: `snarl` (hlas tlamy v detailu, `head` = která hlava), `chain`
(řetěz: swing/hit/touch), `spell` (kouzlo bosse: flick na holi, flight, hit; `staff` = zachytila ho hůl), `thread`
(vlákno světla), `bite`, `crash` (pád těla podle materiálu), `leg` (hmyzí noha), `buzz` (křídla). Většinu si jich
podle záznamu animace zavolá sound/action.py samo; scéna je hlásí jen tam, kde to ze záznamu poznat nejde.
Leknutí víc postav naráz se slije do jednoho (merge_gasps).

Lidské postavy nemají hlas (žádný druh „voice“): repliky nesou titulky. Řev a zvuky tvorů zůstávají.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field

from . import ambience, creatures, magic, synth
from .library import GAME_ALLOWED, WHOOSH_LENGTHS

S = synth.SURFACES
E = magic.ELEMENTS
SIZES = creatures.SIZES
SIZE_ALIAS = {"mid": "big", "medium": "big", "large": "huge", "tiny": "small"}       # jak velikost říkají tvorové z film/
PART_ACTION = {"seat": "sit", "knee": "kneel", "back": "fall", "hand": "catch", "feet": "land"}   # čím postava dosedla
SURFACE_MATERIAL = {"stone": "stone", "gravel": "stone", "wood": "wood"}             # ostatní povrchy = hlína


@dataclass
class Cue:
    sound: str
    gain: float = 0.0              # dB navíc k výchozí hlasitosti zvuku
    params: dict = field(default_factory=dict)
    layer: str = "fx"              # foley | fx | loop
    important: bool = False        # ztlumí pod svým náběhem hudbu a musí být slyšet i na malých reproduktorech
    pitch: float = 0.0             # půltóny (±) – variace
    main: bool = True              # podle tohoto zvuku se měří časování a slyšitelnost události
    length: float | None = None    # jen smyčky: jak dlouho hrají
    fade: float = 0.5
    variant: int | None = None
    bright: float = 0.0            # dB šelfu nad 1,5 kHz podle síly události (slabá = temnější)


_LOOP = {"until": (float, -1.0), "length": (float, -1.0), "fade": (float, 0.5)}
#: druh → {údaj: (povolené hodnoty nebo typ, výchozí)}; None jako výchozí = povinný údaj
KINDS: dict[str, dict] = {
    # ---- postavy -------------------------------------------------------------------------------------
    "step": {"surface": (S, None), "heavy": (bool, False), "run": (bool, False), "foot": (str, ""),
             "slide": (bool, False), "landing": (bool, False),            # plazení / dopad ze skoku (hlásí tvorové)
             "paw": (bool, False), "child": (bool, False)},               # tlapa šelmy / krok dítěte (doplní action.py)
    "stomp": {"surface": (S, "stone")},                                   # dupnutí obra nebo bosse
    "cloth": {"length": (float, 0.5), "heavy": (bool, False)},
    "gear": {"item": (synth.GEAR, None)},                                 # výstroj: zbroj, kroužky, kůže, plášť, drobnosti
    "staff_tap": {"surface": (S, "stone")},
    "body": {"action": (("sit", "kneel", "catch", "fall", "land", "rise", ""), ""), "part": (str, "")},   # loutka hlásí part
    "gasp": {"heavy": (bool, False)},                                     # ucuknutí, leknutí, prudký pohyb: jen látka
    "paper": {"action": (synth.PAPER, None)},
    # ---- kouzla --------------------------------------------------------------------------------------
    "cast": {"element": (E, "arcane"), "charge": (float, 1.0)},
    "impact": {"element": (E + ("",), ""), "material": (("stone", "earth", "wood", "metal", "body", ""), ""),
               "heavy": (bool, False), "surface": (S + ("",), "")},      # rána tvora do země: heavy + surface
    "sparkle": {"element": (E, None)},
    "spark": {"element": (E + ("",), "")},                                # jiskra, prsknutí (bez živlu = ohnivá)
    "dissolve": {"length": (float, 1.8)},                                 # tvor se rozpadne v prach
    "aura": dict({"element": (E, None)}, **_LOOP),                        # trvalý zvuk živlu (aura, paprsek, štít)
    # ---- tvorové -------------------------------------------------------------------------------------
    "roar": {"size": (SIZES, "big"), "creature": (creatures.KINDS, "beast"), "profile": (str, ""), "head": (str, "")},
    "growl": {"size": (SIZES, "big"), "creature": (creatures.KINDS, "beast"), "profile": (str, ""), "head": (str, "")},
    "hiss": {"size": (SIZES, "big"), "head": (str, "")},
    "howl": {"size": (SIZES, "big")},
    "creature_move": {"move": (creatures.MOVES, None), "size": (SIZES, "big")},
    "snarl": {"mode": (creatures.SNARLS, "low"), "size": (SIZES, "big"), "creature": (creatures.KINDS, "beast"),
              "profile": (str, ""), "head": (str, "")},                   # krátký hlas tlamy v detailu; head = která hlava
    # ---- děje, které je vidět v boji (volá si je action.py samo, scéna může taky) ---------------------
    "chain": {"action": (synth.CHAIN_WORK, None)},                        # řetěz: rozvinutí, zásah, dotyk ruky
    "spell": {"part": (("flick", "flight", "hit"), None), "element": (E, "arcane"), "staff": (bool, False)},
    "thread": {},                                                         # vlákno světla se napne mezi prsty
    "bite": {"creature": (creatures.BITES, "beast")},
    "crash": {"material": (synth.CRASH, "cloth")},                        # velké tělo dopadne na zem
    "leg": {"foot": (str, "")},                                           # hmyzí noha dosedne
    "buzz": {"length": (float, 0.8), "size": (SIZES, "big")},             # třepot blanitých křídel
    # ---- věci a prostředí ----------------------------------------------------------------------------
    "whoosh": {"length": (float, 0.8), "element": (E + ("",), "")},
    "water": {"action": (("splash", "drop", "drip", "wade"), None), "size": (("small", "big"), "small")},
    "fire": {"action": (("pop", "ignite", "extinguish"), None)},
    "wood": {"action": (("creak", "knock", "break"), None)},
    "stone": {"action": (("scrape", "crack", "slide"), None)},
    "door": {"action": (("open", "close", "slam"), None), "size": (("door", "gate"), "door")},
    "mechanism": {"action": (synth.MECHANISMS, None)},
    "bell": {},
    "thunder": {"distance": (("near", "mid", "far"), "mid")},
    "dishes": {},
    "rumble": {"length": (float, 2.5)},
    "loop": dict({"sound": (ambience.LOOPS, None)}, **_LOOP),
    "sfx": {"file": (str, None)},
}
FOLEY_KINDS = ("step", "leg", "cloth", "gear", "staff_tap", "body", "gasp", "paper", "dishes")
COMMON = {"gain": (float, 0.0), "quiet": (bool, False), "actor": (str, "")}


GASP_WINDOW = 0.25             # s: leknutí víc postav v tomhle okně je jeden zvuk


class EventError(ValueError):
    pass


def with_gestures(events: list, trace: dict | None) -> list:
    """Zachytí první snímek leknutí. Hábit se napne při trhnutí ramen (film.motion.gasp).

    Přednost má vlastní událost scény nebo šustnutí téhož herce hlášené loutkou.
    """
    result = list(events)
    active = set()
    for frame in (trace or {}).get("frames", []):
        actors = frame.get("actors", {})
        now = {tag for tag, a in actors.items() if a.get("action") == "gasp" and a.get("visible", True)}
        for tag in sorted(now - active):
            t = round(float(frame["t"]) + 0.1, 4)
            if any(e["kind"] in ("cloth", "gasp") and e.get("actor", tag) == tag
                   and abs(e["t"] - t) <= 0.24 for e in result):
                continue
            actor = actors[tag]
            pos = actor.get("joints", {}).get("chest", actor.get("pos"))
            result.append({"t": t, "actor": tag, "kind": "gasp", "pos": pos, "strength": 1.0})
        active = now
    return merge_gasps(result)


def merge_gasps(events: list) -> list:
    """Když se několik postav lekne naráz, slyší divák jedno trhnutí látky, ne tři přes sebe: v okně GASP_WINDOW
    zůstane jen nejsilnější leknutí (o něco hlasitější) a látka hlášená pár snímků vedle ustoupí."""
    kept, out = [], []
    for e in sorted((e for e in events if e["kind"] == "gasp"), key=lambda e: -float(e.get("strength", 1.0))):
        near = next((k for k in kept if abs(k["t"] - e["t"]) <= GASP_WINDOW), None)
        if near is None:
            kept.append(dict(e))
        else:
            near["gain"] = min(1.5, near.get("gain", 0.0) + 1.0)
    for e in events:
        if e["kind"] == "gasp":
            continue
        if e["kind"] == "cloth" and "quiet" not in e and any(abs(k["t"] - e["t"]) <= 0.12 for k in kept):
            e = dict(e, gain=e.get("gain", 0.0) - 5.0, quiet=True)
        out.append(e)
    return out + kept


def validate(ev: dict, warnings: list | None = None) -> dict:
    """Doplní výchozí hodnoty a zkontroluje údaje; vrátí údaje události. Neznámé údaje jen hlásí do warnings."""
    kind = ev.get("kind")
    if kind not in KINDS:
        hint = " Lidské postavy ve filmech hlas nemají – repliku nese titulek." if kind in ("voice", "speech", "talk") else ""
        raise EventError(f"Neznámý druh události '{kind}' v čase {ev.get('t')} s (známé: {', '.join(sorted(KINDS))}).{hint}")
    spec = dict(COMMON, **KINDS[kind])
    info = {}
    for name, (allowed, default) in spec.items():
        value = ev.get(name, default)
        if name == "size" and allowed == SIZES:
            value = SIZE_ALIAS.get(value, value)
        if value is None:
            raise EventError(f"Událost '{kind}' v {ev.get('t')} s potřebuje údaj '{name}'.")
        if isinstance(allowed, tuple):
            if value not in allowed:
                raise EventError(f"Událost '{kind}' v {ev.get('t')} s: {name}='{value}' není mezi {allowed}.")
        elif allowed is float:
            value = float(value)
        elif allowed is bool:
            value = bool(value)
        info[name] = value
    extra = set(ev) - set(spec) - {"t", "kind", "strength", "pos"}
    if extra and warnings is not None:
        warnings.append(f"Událost '{kind}' v {ev.get('t')} s má údaje, které zvuk nepoužije: {sorted(extra)}.")
    if kind == "impact":
        if info["element"] and info["material"]:
            raise EventError(f"Událost 'impact' v {ev.get('t')} s: zadej buď element, nebo material, ne obojí.")
        if not info["element"] and not info["material"] and not info["surface"]:
            info["material"] = "stone"
    if kind == "body" and not info["action"]:
        info["action"] = PART_ACTION.get(info["part"], "sit")
    if kind == "sfx" and info["file"].rsplit(".", 1)[0] not in GAME_ALLOWED:
        raise EventError(f"Událost 'sfx' v {ev.get('t')} s: herní zvuk '{info['file']}' do filmu nepatří "
                         f"(povolené: {', '.join(sorted(GAME_ALLOWED))}).")
    return info


def _hash(*parts) -> float:
    h = hashlib.sha1("|".join(str(p) for p in parts).encode()).digest()
    return int.from_bytes(h[:8], "little") / 2 ** 64


def resolve(ev: dict, warnings: list | None = None) -> list[Cue]:
    """Událost → zvuky (bez polohy a variant; ty dodá mix)."""
    info = validate(ev, warnings)
    kind = ev["kind"]
    strength = max(0.05, min(2.0, float(ev.get("strength", 1.0))))
    # ruchy postavy mají užší rozsah než efekty: i šoupnutí nohou na místě (síla 0,35) má být v mixu slyšet
    g = (8 if kind in FOLEY_KINDS else 20) * math.log10(strength) + info["gain"]
    bright = max(-8.0, min(4.0, (2.5 if kind in FOLEY_KINDS else 5.0) * math.log2(strength)))

    def cue(sound, gain=g, **kw) -> Cue:
        return Cue(sound, gain, bright=bright, **kw)
    if kind == "step":
        name = f"step_{info['surface']}" + ("_heavy" if info["heavy"] else "")
        if info["slide"]:        # plaz: tělo se sune po zemi – šupiny a tichý došlap
            return [cue("move_scales", g - 2.0, layer="fx", pitch=0.7), cue(name, g - 6.0, layer="foley", pitch=0.5, main=False)]
        if info["landing"]:      # dopad ze skoku: rána celou vahou
            return [cue(f"stomp_{info['surface']}", g - 3.0, layer="fx", important=True, pitch=0.6)]
        if info["paw"]:          # šelma: polštářky, stlačený povrch a drápy, ne podrážka
            return [cue(f"paw_{info['surface']}", g + (2.0 if info["run"] else 0.0), layer="foley", pitch=0.6)]
        if info["child"]:        # dítě: lehčí a vyšší krok, nohy se v síle střídají
            return [cue(name, g - 4.5 + (1.0 if info["foot"] == "l" else -1.0), params={"child": True}, layer="foley", pitch=0.7)]
        return [cue(name, g + (2.0 if info["run"] else 0.0), params={"run": True} if info["run"] else {}, layer="foley", pitch=0.5)]
    if kind == "stomp":
        return [cue(f"stomp_{info['surface']}", layer="fx", important=True, pitch=0.6)]
    if kind == "cloth":
        length = round(min(1.5, max(0.25, info["length"])), 1)
        return [cue("cloth_heavy" if info["heavy"] else "cloth", params={"length": length}, layer="foley", pitch=1.0)]
    if kind == "gear":
        return [cue(f"gear_{info['item']}", layer="foley", pitch=0.7)]
    if kind == "staff_tap":
        return [cue(f"staff_tap_{info['surface']}", layer="foley", pitch=0.5)]
    if kind == "body":
        return [cue(f"body_{info['action']}", layer="foley", pitch=0.7)]
    if kind == "gasp":           # postava ucukne: prudké šustnutí látky a drobné cinknutí výstroje, žádný hlas
        return [cue("startle", params={"heavy": True} if info["heavy"] else {}, layer="foley", pitch=0.5),
                cue("gear_leather", g + 1.0, layer="foley", pitch=0.7, main=False)]
    if kind == "paper":
        return [cue(f"paper_{info['action']}", layer="foley", pitch=0.7)]
    if kind == "whoosh":
        near = min(WHOOSH_LENGTHS, key=lambda w: abs(w - info["length"]))
        cues = [cue(f"whoosh_{near}", layer="fx", pitch=0.8)]
        if info["element"]:      # švih kouzla: k průletu vzduchu i barva živlu
            cues.append(cue(f"sparkle_{info['element']}", g - 5.0, layer="fx", pitch=0.5, main=False))
        return cues
    if kind == "cast":
        el = info["element"]
        cues = [cue(f"release_{el}", layer="fx", important=True, pitch=0.5)]
        if info["charge"] > 0.05:
            cues.append(cue(f"charge_{el}", params={"length": round(min(4.0, max(0.3, info["charge"])), 1)}, layer="fx",
                            main=False, pitch=0.3))
        return cues
    if kind == "impact":
        if info["element"]:
            return [cue(f"impact_{info['element']}", layer="fx", important=True, pitch=0.6)]
        if info["material"]:
            return [cue(f"hit_{info['material']}", layer="fx", important=True, pitch=0.8)]
        if info["heavy"]:        # těžký tvor udeří do země: dupnutí na daném povrchu
            return [cue(f"stomp_{info['surface']}", layer="fx", important=True, pitch=0.6)]
        return [cue(f"hit_{SURFACE_MATERIAL.get(info['surface'], 'earth')}", layer="fx", important=True, pitch=0.8)]
    if kind == "sparkle":
        return [cue(f"sparkle_{info['element']}", layer="fx", pitch=0.5)]
    if kind == "spark":
        if info["element"]:
            return [cue(f"sparkle_{info['element']}", g + 3.0, layer="fx", important=True, pitch=0.5)]
        return [cue("fire_pop", layer="fx", important=True, pitch=1.0), cue("sparkle_fire", g - 4.0, layer="fx", main=False, pitch=0.5)]
    if kind == "dissolve":
        return [cue("dissolve", params={"length": round(min(4.0, max(0.8, info["length"])), 1)}, layer="fx", important=True, pitch=0.5)]
    if kind == "roar":
        creature = {"hydra": "reptile", "type_guardian": "stone", "avalanche_golem": "stone",
                    "memory_guardian": "stone"}.get(info["actor"], "beast")
        voice = ev.get("creature", creature)                      # hmyz nemá plný hlas: řve o něco tišeji, aby nohy po něm vynikly
        return [cue(f"roar_{info['size']}_{voice}", g - (2.0 if voice == "insect" else 0.0), params={"profile": info["profile"]} if info["profile"] else {},
                    layer="fx", important=True, pitch=0.5)]
    if kind == "growl":
        return [cue(f"growl_{info['size']}_{info['creature']}", params={"profile": info["profile"]} if info["profile"] else {},
                    layer="fx", important=True, pitch=0.5)]
    if kind in ("hiss", "howl"):
        return [cue(f"{kind}_{info['size']}", layer="fx", important=True, pitch=0.5)]
    if kind == "snarl":
        params = {k: info[k] for k, usual in (("size", "big"), ("profile", "")) if info[k] != usual}
        return [cue(f"snarl_{info['mode']}_{info['creature']}", params=params, layer="fx", important=True, pitch=0.6)]
    if kind == "chain":
        return [cue(f"chain_{info['action']}", layer="fx", important=info["action"] == "hit", pitch=0.7)]
    if kind == "spell":
        if info["part"] != "hit":
            return [cue(f"{info['part']}_{info['element']}", layer="fx", important=info["part"] == "flick", pitch=0.5)]
        if info["staff"]:        # hůl kouzlo zachytí: hlavní je suchý kontakt o dřevo, živel jen dozní
            return [cue("parry", g + 0.3, layer="fx", important=True, pitch=0.6),
                    cue(f"impact_{info['element']}", g - 9.0, layer="fx", main=False, pitch=0.5)]
        return [cue(f"impact_{info['element']}", g - 1.0, layer="fx", important=True, pitch=0.5)]
    if kind == "thread":
        return [cue("thread", layer="fx", pitch=0.6)]
    if kind == "bite":
        return [cue(f"bite_{info['creature']}", layer="fx", important=True, pitch=0.6)]
    if kind == "crash":
        return [cue(f"crash_{info['material']}", g - (5.0 if info["material"] == "chitin" else 2.0), layer="fx", important=True, pitch=0.6)]
    if kind == "leg":
        return [cue("leg", layer="fx", pitch=1.2)]          # noha bosse je děj, ne drobný ruch postavy
    if kind == "buzz":
        params = {"length": round(min(2.0, max(0.3, info["length"])), 1)}
        return [cue("buzz", params=dict(params, size=info["size"]) if info["size"] != "big" else params, layer="fx", pitch=0.6)]
    if kind == "creature_move":
        return [cue(f"move_{info['move']}", params={"size": info["size"]} if info["size"] != "big" else {}, layer="fx", pitch=0.7)]
    if kind == "water":
        name = f"water_{info['action']}" + (f"_{info['size']}" if info["action"] == "splash" else "")
        return [cue(name, layer="fx", important=info["action"] == "splash", pitch=1.0)]
    if kind == "fire":
        return [cue(f"fire_{info['action']}", layer="fx", pitch=1.0)]
    if kind in ("wood", "stone"):
        return [cue(f"{kind}_{info['action']}", layer="fx", important=info["action"] in ("break", "crack", "slide"), pitch=0.7)]
    if kind == "door":
        prefix = "gate" if info["size"] == "gate" else "door"
        return [cue(f"{prefix}_{info['action']}", layer="fx", important=info["action"] != "open", pitch=0.5)]
    if kind == "mechanism":
        return [cue(f"mech_{info['action']}", layer="fx", important=info["action"] in ("portcullis", "crystal_break"), pitch=0.5)]
    if kind == "bell":
        return [cue("bell", layer="fx", important=True, pitch=0.0)]
    if kind == "thunder":
        return [cue(f"thunder_{info['distance']}", layer="fx", important=info["distance"] == "near", pitch=0.5)]
    if kind == "dishes":
        return [cue("dishes", layer="foley", pitch=0.5)]
    if kind == "rumble":
        return [cue("rumble", params={"length": round(min(6.0, max(0.8, info["length"])), 1)}, layer="fx", important=True)]
    if kind in ("loop", "aura"):
        name = f"loop_{info['sound']}" if kind == "loop" else f"loop_aura_{info['element']}"
        return [cue(name, layer="loop", length=info["length"] if info["length"] > 0 else None, fade=info["fade"],
                    params={"until": info["until"]})]
    if kind == "sfx":
        return [cue("game:" + info["file"], layer="fx", important=True)]
    raise EventError(kind)


def variant_for(cue: Cue, ev: dict, variants: int, memory: dict, seed: str = "") -> int:
    """Deterministická varianta, která se u téže postavy a zvuku hned neopakuje. seed = id filmu: dva filmy se
    stejnou kostrou časů nedostanou stejné varianty."""
    if variants <= 1:
        return 0
    slot = (cue.sound, ev.get("actor", ""))
    v = int(_hash(seed, cue.sound, ev.get("actor", ""), round(float(ev["t"]), 3), ev.get("foot", "")) * variants)
    if memory.get(slot) == v:
        v = (v + 1 + int(_hash(seed, "again", ev["t"]) * (variants - 1))) % variants
    memory[slot] = v
    return v


def jitter(cue: Cue, ev: dict, seed: str = "") -> tuple[float, float]:
    """Malá odchylka výšky (půltóny) a hlasitosti (dB), aby opakované zvuky nezněly jako kulomet."""
    a, b = _hash(seed, "pitch", cue.sound, ev["t"]), _hash(seed, "gain", cue.sound, ev["t"])
    return (a * 2 - 1) * cue.pitch, (b * 2 - 1) * (1.2 if cue.layer == "foley" else 0.6)
