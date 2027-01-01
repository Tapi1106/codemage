"""Pohyb loutky: pružiny, které drží paměť pózy, a knihovna gest. Bez Blenderu, dá se zkoušet samostatně.

Gesto je funkce (g) → kus pózy pro čas g.t od svého začátku. Číselné kanály jsou přírůstky k póze (lean, nod,
shrug…), paže a zápěstí jsou cílová póza s vahou ("arm_b": (póza, váha)), texty (eyes, mouth, hand_*) pózu
přepíšou. Každé gesto začíná i končí nulou a jeho křivky nemají lom rychlosti, takže se gesta dají vrstvit
a navazovat bez skoku. Rytmus a rozkmit se liší podle g.r (náhoda ze seedu postavy), aby dvě postavy nehrály stejně.
"""
from __future__ import annotations

import math

from .timeline import clamp, lerp, noise, rand, spline


def wrap(angle: float) -> float:
    """Úhel do rozsahu -180..180."""
    return (angle + 180.0) % 360.0 - 180.0


def smoothstep(a: float, b: float, x: float) -> float:
    if a == b:
        return float(x >= b)
    x = clamp((x - a) / (b - a))
    return x * x * (3 - 2 * x)


def smoother(x: float) -> float:
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)


def smooth_damp(x: float, v: float, target: float, smooth: float, dt: float, max_speed: float | None = None):
    """Kriticky tlumená pružina (bez překmitu): vrací novou hodnotu a rychlost. smooth = doba dojezdu."""
    omega = 2.0 / max(1e-4, smooth)
    k = omega * dt
    decay = 1.0 / (1.0 + k + 0.48 * k * k + 0.235 * k * k * k)
    change = x - target
    if max_speed is not None:
        limit = max_speed * smooth
        change = clamp(change, -limit, limit)
    goal = x - change
    temp = (v + omega * change) * dt
    v = (v - omega * temp) * decay
    return goal + (change + temp) * decay, v


def follow_angle(error: float, velocity: float, dt: float, omega: float = 15.0):
    """Pružina pohledu ve světě. Měkké omezení síly ponechá zvonovitý průběh rychlosti i pro velký skok cíle."""
    steps = max(1, math.ceil(dt * 120))
    h, delta = dt / steps, 0.0
    for _ in range(steps):
        # S rostoucím úhlem se prodlouží doba dojezdu. Žádné plato rychlosti.
        rate = omega / math.sqrt(1 + abs(error - delta) * 0.046)
        torque = rate ** 2 * (error - delta) - 1.68 * rate * velocity
        acc = 2450 * math.tanh(torque / 2450)
        delta += (velocity + acc * h / 2) * h
        velocity += acc * h
    return delta, velocity


def wobble(x: float, v: float, target: float, omega: float, zeta: float, dt: float):
    """Málo tlumená pružina: dojede s překmitem (špička klobouku, lem, paže, hůl)."""
    steps = max(1, int(dt * omega / 0.4) + 1)
    h = dt / steps
    for _ in range(steps):
        v += (omega * omega * (target - x) - 2 * zeta * omega * v) * h
        x += v * h
    return x, v


class Springs:
    """Paměť pózy: každý kanál jde ke svému cíli pružinou, takže žádná hodnota mezi snímky neskočí."""

    def __init__(self) -> None:
        self.x: dict[str, list] = {}
        self.v: dict[str, list] = {}

    def step(self, name: str, target, smooth: float, dt: float, snap: bool = False):
        many = isinstance(target, (tuple, list))
        goal = [float(c) for c in target] if many else [float(target)]
        x = self.x.get(name)
        if x is None or snap or smooth <= 0 or len(x) != len(goal):
            x = self.x[name] = goal
            self.v[name] = [0.0] * len(goal)
        else:
            v = self.v[name]
            for i, g in enumerate(goal):
                x[i], v[i] = smooth_damp(x[i], v[i], g, smooth, dt)
        return tuple(x) if many else x[0]

    def get(self, name: str, default=0.0):
        x = self.x.get(name)
        return default if x is None else (x[0] if len(x) == 1 else tuple(x))


def pad(pose, size: int = 4) -> tuple:
    pose = tuple(pose)
    return pose + (0.0,) * (size - len(pose))


# ---- gesta --------------------------------------------------------------------------------------

class Gesture:
    """Jedno spuštěné gesto: čas od začátku, délka, síla, náhoda a paměť pro předpočítaný rytmus."""

    def __init__(self, name: str, length: float, strength: float, seed: int, actor, kw: dict) -> None:
        self.name, self.length, self.s, self.seed, self.actor, self.kw = name, length, strength, seed, actor, kw
        self.t = 0.0
        self.cache: dict = {}

    def r(self, i: int) -> float:
        """Stálé náhodné číslo 0..1 pro toto gesto této postavy."""
        return rand(i, self.seed)

    def rr(self, i: int, low: float, high: float) -> float:
        return low + (high - low) * rand(i, self.seed)

    def hand(self) -> tuple:
        """Ruka, kterou gesto hraje (ta bez hole a bez předmětu, nebo údaj hand), druhá ruka a znaménko strany."""
        if "_hand" not in self.cache:            # ruka se vybere jednou: během gesta se nemění, ani když něco uchopí
            self.cache["_hand"] = self.kw.get("hand") or self.actor.free_hand()
        hand = self.cache["_hand"]
        return (hand, "b", 1.0) if hand == "a" else (hand, "a", -1.0)

    def variant(self, count: int, salt: int = 11) -> int:
        """Která podoba gesta se hraje: údaj variant, jinak podle seedu postavy (každá postava jinak)."""
        if "variant" in self.kw:
            return int(self.kw["variant"]) % count
        return int(rand(self.actor.seed * 3 + salt, 41) * count) % count

    @property
    def energy(self) -> float:
        return getattr(self.actor, "energy", 1.0)

    @property
    def both(self) -> bool:
        """Má postava pro gesto obě ruce volné (nedrží hůl ani předmět)? Zjistí se na začátku gesta."""
        if "_both" not in self.cache:
            self.cache["_both"] = bool(getattr(self.actor, "hands_free", True))
        return self.cache["_both"]


def env(t: float, length: float, attack: float = 0.25, release: float = 0.35) -> float:
    """Obálka 0 → 1 → 0 s plynulým náběhem a doběhem (v sekundách)."""
    if t <= 0 or t >= length:
        return 0.0
    attack, release = min(attack, length * 0.5), min(release, length * 0.5)
    return smoothstep(0, attack, t) * smoothstep(0, release, length - t)


def _pulse(x: float, attack: float = 0.3) -> float:
    """Jeden ráz 0 → 1 → 0 pro x v 0..1: rychlý náběh, pomalejší doznění, bez lomu rychlosti."""
    if x <= 0 or x >= 1:
        return 0.0
    return smoothstep(0, attack, x) * smoothstep(0, 1 - attack, 1 - x)


def _syllables(g: Gesture) -> tuple:
    """Rytmus řeči: slabiky (čas, délka, síla) a fráze (začátek, konec, druh gesta ruky). Gesto ruky se po každé
    frázi mění a dvakrát po sobě se neopakuje."""
    if "syl" not in g.cache:
        syl, phrases, t, i = [], [], 0.12, 0
        choices = getattr(g.actor, "persona", {}).get("talk", range(len(TALK_HANDS)))
        first, step = int(g.r(90) * len(choices)), (1 if g.r(91) > 0.5 else -1)
        while t < g.length - 0.3:
            start, count = t, 3 + int(g.r(i) * 4)
            for k in range(count):
                dur = g.rr(i * 17 + k, 0.14, 0.21)
                if t + dur > g.length - 0.25:
                    break
                stress = k == 0 or g.r(i * 31 + k + 5) > 0.72
                syl.append((t, dur, 1.0 if stress else g.rr(i * 13 + k, 0.4, 0.72)))
                t += dur * g.rr(i * 7 + k + 3, 0.92, 1.18)
            phrases.append((start, t, choices[(first + i * step) % len(choices)]))
            t += g.rr(i + 50, 0.2, 0.42)
            i += 1
        g.cache["syl"] = (syl, phrases)
    return g.cache["syl"]


TALK_HANDS = (                                    # (paže, zápěstí, tvar ruky)
    ((46.0, 80.0, 10.0, 12.0), (-12.0, 45.0), "open"),      # otevřená dlaň před tělem
    ((38.0, 86.0, 24.0, -6.0), (-16.0, 58.0), "open"),      # pozvání otevřenou dlaní
    ((40.0, 58.0, 30.0, -6.0), (-8.0, 20.0), "open"),       # rozmach do strany
    ((26.0, 104.0, -2.0, 40.0), (6.0, 0.0), "open"),        # ruka k hrudi
    ((30.0, 66.0, 16.0, 0.0), (-22.0, 80.0), "open"),       # dlaň vzhůru u pasu (nabízí, vysvětluje)
    ((38.0, 82.0, 12.0, 4.0), (0.0, -10.0), "fist"),         # sevřená ruka odsekává slova
)


def _talk_wide(g: Gesture, t: float, out: dict, hand: str, sgn: float, s: float) -> None:
    """Jedno rozhodné gesto za celou větu: ruka se sebere u pasu, otevře se obloukem do strany a chvíli tam zůstane."""
    at, k = g.kw.get("at", 0.3) * g.length, 1.0
    u = t - at
    arm = spline(u, [(-0.5, (10, 24, 8, 0)), (-0.12, (34, 104, -4, 38)), (0.0, (38, 106, -4, 38)), (0.34, (66, 26, 58, 0)), (0.46, (64, 20, 64, 0)),
                     (0.7, (60, 26, 60, 0)), (1.3, (56, 30, 58, 0)), (2.0, (14, 26, 12, 0))])
    w = smoothstep(-0.5, -0.15, u) * (1 - smoothstep(1.45, 2.0, u)) * k
    sweep = smoothstep(0.02, 0.42, u) * (1 - smoothstep(1.3, 2.0, u))
    load = _pulse((u + 0.4) / 0.6, 0.65)
    out[f"arm_{hand}"] = (arm, w)
    out[f"wrist_{hand}"] = ((-10.0 * sweep, -80.0 * sweep), w)
    if w > 0.3:
        out[f"hand_{hand}"] = "open"
    out["twist"] += sgn * (-9.0 * load + 13.0 * sweep) * s
    out["lean"] += (4.0 * load - 3.5 * sweep) * s
    out["shove"] = (out["shove"][0] + sgn * (-2.0 * load + 4.5 * sweep) * s, 0.0)
    out["nod"] += 0.22 * sweep
    out["turn"] += sgn * 0.12 * sweep
    out["brows"] = (out["brows"][0] + 1.4 * sweep, 0.0)


def _talk_unsure(g: Gesture, t: float, out: dict, hand: str, sgn: float, s: float) -> None:
    """Zaváhání: ruka se začne zvedat, v půlce si to rozmyslí, chytí se hole a prsty po ní přejedou; oči uhnou k zemi."""
    u = t - g.kw.get("at", 0.25) * g.length
    rise = _pulse((u + 0.3) / 0.95, 0.5)
    down = smoothstep(0.0, 0.5, u) * (1 - smoothstep(1.3, 1.75, u))
    out[f"arm_{hand}"] = ((34.0, 82.0, 10.0, 8.0), smoothstep(-0.3, 0.1, u) * (1 - smoothstep(0.35, 0.8, u)))
    world = g.actor._world
    if world.get("staff_top") is not None and world.get("staff_tip") is not None and g.actor.staff_hand:
        slide = 0.045 * math.sin(clamp((u - 0.8) / 1.3) * math.pi)
        point = world["staff_tip"].lerp(world["staff_top"], 0.62 + slide)
        hold = smoother(clamp((u - 0.25) / 0.5)) * (1 - smoothstep(g.length - 0.75, g.length - 0.1, t))
        out[f"reach_{hand}"] = (point, hold)
        out["twist"] += -sgn * 27.0 * hold                      # natočí se k holi, jinak by na ni přes tělo nedosáhl
        out["turn"] += sgn * 0.36 * hold
        out["shove"] = (out["shove"][0] - sgn * 5.0 * hold, 0.0)
        out["tilt"] += -sgn * 3.0 * hold
        out[f"hand_{hand}"] = "open" if u < 0.68 else "fist"
    out["nod"] += -0.34 * down
    out["gaze"] = (-sgn * 0.3 * down, -0.55 * down)
    out["lean"] += -3.5 * rise + 2.0 * down
    out["shrug"] = 0.45 * rise
    out["shove"] = (out["shove"][0] - sgn * 2.5 * down, 1.5 * rise)
    out["brows"] = (out["brows"][0] + 0.8 * down, -2.2 * down)


def talk(g: Gesture) -> dict:
    """Mluví: ústa jdou po slabikách, na přízvuk kývne hlavou i trupem a volná ruka po frázích střídá gesta.

    manner="wide" místo drobných gest jedno rozhodné otevření paže (čas at 0..1), manner="unsure" jedno zaváhání, po kterém
    se ruka chytí hole; manner="still" ruce nehrají vůbec.
    """
    t, s = g.t, g.s
    hand_name, other, sgn = g.hand()
    syl, phrases = _syllables(g)
    e = env(t, g.length, 0.25, 0.4)
    jaw = stress = 0.0
    for start, dur, amp in syl:
        if start <= t <= start + dur:
            x = _pulse((t - start) / dur, 0.4) * amp
            jaw = max(jaw, x)
            if amp >= 1.0:
                stress = max(stress, x)
    beat = 0.0                                    # dozvuk přízvuku: kývnutí a švih ruky trvají déle než slabika
    for start, dur, amp in syl:
        if amp >= 1.0 and start <= t <= start + 0.42:
            beat = max(beat, _pulse((t - start) / 0.42, 0.25))
    arm, wrist, shape = TALK_HANDS[phrases[0][2]] if phrases else TALK_HANDS[0]
    arm, hand, turn = list(arm), 0.0, 0.0
    for index, (start, end, kind) in enumerate(phrases):      # póza ruky se mezi frázemi prolne, mezi nimi ruka klesne
        w = smoothstep(start - 0.15, start + 0.2, t)
        if w <= 0:
            break
        pose, wr, shape_k = TALK_HANDS[kind]
        arm = [lerp(x, y, w) for x, y in zip(arm, pose)]
        wrist = lerp(wrist, wr, smoother((t - start + 0.06) / 0.37))
        if w > 0.5:
            shape = shape_k
        up = smoothstep(start - 0.1, start + 0.3, t) * (1 - 0.55 * smoothstep(end, end + 0.3, t))
        hand = max(hand * (1 - 0.4 * smoothstep(start - 0.2, start, t)), up)
        turn = lerp(turn, (0.07 if index % 2 else -0.05) * sgn, w)
    hand *= e * min(1.0, 0.55 + 0.45 * s)
    drift = noise(t * 0.7, g.seed + 1)
    arm = (arm[0] + 11 * beat * s + 4 * drift, arm[1] - 15 * beat * s, arm[2] + 6 * noise(t * 0.9, g.seed + 2), arm[3])
    out = {"jaw": jaw * e, "nod": (-0.31 * beat * s + 0.11 * drift) * e, "head": 3.0 * noise(t * 0.45, g.seed + 3) * e,
           "turn": (0.06 * noise(t * 0.38, g.seed + 4) + turn) * e, "lean": (2.5 + 2.6 * beat * s) * e,
           "twist": (2.0 * drift - 5.0 * sgn * hand) * e, "tilt": 2.2 * noise(t * 0.5, g.seed + 6) * e,
           "shove": (1.2 * noise(t * 0.36, g.seed + 8) * e, 0.0), "brows": (1.3 * stress * e, 0.0),
           f"arm_{hand_name}": (arm, hand), f"wrist_{hand_name}": ((wrist[0] - 14 * beat, wrist[1]), hand)}
    manner = g.kw.get("manner")
    if manner:
        del out[f"arm_{hand_name}"], out[f"wrist_{hand_name}"]
        if manner != "still":
            {"wide": _talk_wide, "unsure": _talk_unsure}[manner](g, t, out, hand_name, sgn, s)
        return out
    if hand > 0.3:
        out[f"hand_{hand_name}"] = shape
    if g.both and g.r(7) > 0.35:                  # kdo má obě ruce volné, přidává druhou – níž a o chvilku později
        late = [TALK_HANDS[phrases[0][2]][0]] if phrases else [TALK_HANDS[0][0]]
        side = 0.0
        for start, end, kind in phrases:
            w = smoothstep(start - 0.05, start + 0.3, t)
            if w <= 0:
                break
            late = [lerp(late[0], TALK_HANDS[kind][0], w)]
            side = max(side * 0.6, smoothstep(start, start + 0.4, t) * (1 - 0.6 * smoothstep(end, end + 0.3, t)))
        pose = late[0]
        out[f"arm_{other}"] = ((pose[0] * 0.8, pose[1] * 0.9, pose[2] + 4.0, pose[3]), side * e * 0.65)
    return out


def _laugh_beats(g: Gesture) -> list:
    if "beats" not in g.cache:
        beats, bursts, t, i = [], [], 0.14, 0
        while t < g.length - 0.45:
            period = g.rr(i * 5, 0.17, 0.215) / (0.9 + 0.1 * g.energy)
            first = t
            for k in range(4 + int(g.r(i * 5 + 1) * 4)):
                if t > g.length - 0.4:
                    break
                beats.append((t, period, (1.0 - 0.11 * k) * g.rr(i * 9 + k, 0.8, 1.0)))
                t += period
            bursts.append((first, t))
            t += g.rr(i * 5 + 2, 0.28, 0.46)      # nádech mezi salvami
            i += 1
        g.cache["beats"], g.cache["bursts"] = beats, bursts
    return g.cache["beats"]


def laugh(g: Gesture) -> dict:
    """Směje se: nepravidelné salvy výdechů třesou rameny a trupem, mezi nimi nádech. Tři podoby (variant):
    0 záklon a pak zlomení v pase, ruka se dotkne hrudi, 1 nejdřív se zlomí, ruka zavlaje dozadu, 2 hlava dozadu
    a lokty od těla (dítě při tom poskakuje)."""
    t, s, x = g.t, g.s, g.t / g.length
    hand, other, sgn = g.hand()
    kind = g.kw.get("variant", getattr(g.actor, "persona", {}).get("laugh", g.variant(3))) % 3
    live = 0.75 + 0.25 * g.energy
    e = env(t, g.length, 0.16, 0.5)
    shake = 0.0
    for start, period, amp in _laugh_beats(g):
        if start <= t <= start + period:
            shake = max(shake, _pulse((t - start) / period, 0.3) * amp)
    fold = 9.0 if s > 0.6 else 2.5
    arc = {0: [(0, 0), (0.08, 2.0), (0.3, -9.0), (0.62, fold), (0.86, 2.0), (1, 0)],
           1: [(0, 0), (0.1, -2.0), (0.34, fold + 4.0), (0.6, -5.0), (0.84, 2.0), (1, 0)],
           2: [(0, 0), (0.12, -7.0), (0.45, -11.0), (0.7, 3.0), (1, 0)]}[kind]
    head = {0: [(0, 0), (0.25, 0.32), (0.6, -0.18), (1, 0)], 1: [(0, 0), (0.3, -0.3), (0.62, 0.26), (1, 0)],
            2: [(0, 0), (0.2, 0.42), (0.55, 0.34), (0.8, -0.1), (1, 0)]}[kind]
    lean_side = (1.0 if g.r(21) > 0.5 else -1.0) * (4.0 + 3.0 * g.r(22))
    out = {"shrug": (0.35 + 0.9 * shake) * e * s, "bob": -2.0 * shake * e * s * live,
           "lean": spline(x, arc) * s + 4.2 * shake * e * s, "nod": spline(x, head) * s + 0.09 * shake * e,
           "head": (5.0 * noise(t * 1.1, g.seed + 5) + lean_side) * e, "tilt": (2.5 * noise(t * 0.8, g.seed + 6) + 0.4 * lean_side) * e * s,
           "twist": 3.0 * noise(t * 0.6, g.seed + 7) * e, "jaw": (0.45 + 0.55 * shake) * e,
           "brows": (1.5 * e, -0.6 * e), "blink": False}
    if e > 0.25:
        out["eyes"], out["mouth"] = "happy", "grin"
    if g.energy > 1.15:                           # dítě se směje celým tělem
        out["crouch"] = 0.1 * shake * e
        out["shove"] = (1.5 * math.sin(t * 9.0) * e, 0.0)
    # Každá salva trup jinak zkrátí (střídavě do stran), v nádechu mezi nimi se narovná a ramena povolí – každý v jinou chvíli.
    delay = 0.05 + 0.16 * g.r(24)
    for i, (start, end) in enumerate(g.cache["bursts"]):
        fold_i = _pulse((t - start) / (end - start + 0.12), 0.45) * (1.0 if i % 2 == 0 else 0.55)
        side_i = 1.0 if (i + int(g.r(23) * 2)) % 2 else -1.0
        out["lean"] += 5.0 * fold_i * s
        out["tilt"] += 4.5 * side_i * fold_i * s
        out["twist"] += 6.0 * side_i * fold_i * s
        out["shrug"] -= 0.55 * _pulse((t - end - delay) / 0.5, 0.35) * e * s
    if s > 0.6:
        # Ruka se jen dotkne hrudi (břicha) a zase povolí; zbytek smíchu hraje trup a ramena.
        at, much, pose, rest = {0: (0.14, 0.40, (30.0, 104.0, -2.0, 34.0), (22.0, 44.0, 16.0, 0.0)),
                                1: (0.36, 0.34, (-16.0, 34.0, 26.0, 0.0), (24.0, 60.0, 6.0, 20.0)),
                                2: (0.10, 0.36, (20.0, 84.0, 14.0, 34.0), (-22.0, 58.0, 30.0, 0.0))}[kind]
        hold = env(t - at * g.length, much * g.length, 0.3, 0.35)
        ease = env(t - (at + 0.7 * much) * g.length, 0.42 * g.length, 0.35, 0.45)
        total = max(hold, ease)
        mix = ease / max(hold + ease, 1e-4)
        arm = tuple(lerp(a, b, mix) for a, b in zip(pose, rest))
        out[f"arm_{hand}"] = ((arm[0] + 5 * shake, *arm[1:]), total)
        if g.both:
            late = env(t - (at + 0.08) * g.length, (much + 0.12) * g.length, 0.35, 0.4)
            out[f"arm_{other}"] = ((rest[0] + 6 * shake, rest[1], rest[2], rest[3]), late)
    return out


def nod(g: Gesture) -> dict:
    """Přikývne (count krát): malý nádech nahoru, kývnutí, vrácení s přetažením. Klidná postava kývne pomalu a hlouběji
    a přivře oči, živá rychle a drobně; trup jde lehce s hlavou."""
    count, s = int(g.kw.get("count", 1)), g.s
    slow = clamp((1.05 - g.energy) / 0.3)         # 1 = rozvážné kývnutí
    pace = lerp(1.0, 1.35, slow)
    keys, t0 = [(0.0, 0.0)], 0.0
    for i in range(count):
        a = s * (1.0 if i == 0 else 0.6) * lerp(0.85, 1.15, slow)
        keys += [(t0 + 0.09 * pace, 0.13 * a), (t0 + 0.24 * pace, -0.78 * a), (t0 + 0.4 * pace, 0.07 * a)]
        t0 += 0.36 * pace
    keys.append((max(g.length, t0 + 0.2), 0.0))
    value = spline(g.t, keys, free=True)
    side = (1.0 if g.r(3) > 0.5 else -1.0) * (1.5 + 2.5 * g.r(4))
    down = max(0.0, -value)
    out = {"nod": value, "lean": 4.2 * down, "head": side * down, "brows": (0.6 * env(g.t, g.length, 0.1, 0.2), 0.0),
           "bob": -0.6 * down}
    if slow > 0.5 and down > 0.45 * s:
        out["eyes"] = "closed"
    return out


def shake(g: Gesture) -> dict:
    """Zavrtí hlavou: doznívající kyv ze strany na stranu, trup jde lehce proti."""
    s, x = g.s, g.t / g.length
    side = 1.0 if g.r(1) > 0.5 else -1.0
    turn = side * s * spline(x, [(0, 0), (0.07, 0.1), (0.24, -0.55), (0.46, 0.5), (0.66, -0.3), (0.83, 0.13), (1, 0)],
                             free=True)
    e = env(g.t, g.length, 0.15, 0.3)
    return {"turn": turn, "twist": -4.0 * turn, "head": 2.0 * turn, "brows": (0.0, 2.0 * e * (g.kw.get("frown", 1.0)))}


def wave(g: Gesture) -> dict:
    """Zamává volnou rukou. Živá postava (dítě) mává celou paží vysoko nad hlavou a zhoupne se na špičky; klidná
    upaží, předloktí drží svisle vedle hlavy a mává jen z lokte a zápěstím (loket stojí, paže se nevrtí kolem osy)."""
    t, s = g.t, g.s
    hand, other, sgn = g.hand()
    big = clamp((g.energy - 0.95) / 0.3)          # 1 = mává celou paží
    up = spline(t, [(0, 0), (0.12, -0.05), (0.6, 1.05), (0.74, 1.0), (g.length - 0.6, 1.0), (g.length, 0.0)], free=True)
    w = clamp(up)
    lead = math.sin(math.pi * w) * (1 - smoothstep(g.length - 0.6, g.length, t))   # cestou nahoru vede loket
    over = (up - w) * 20.0                                      # přetažení nahoře: paže vyletí kousek výš a vrátí se
    rate = g.rr(1, 2.1, 2.5) + 0.5 * big
    live = smoothstep(0.55, 0.85, t) * smoothstep(0, 0.4, g.length - 0.55 - t)
    swing = math.sin((t - 0.55) * math.tau * rate) * live
    lag = math.sin((t - 0.55) * math.tau * rate - 1.3) * live
    drop = math.sin(math.pi * smoothstep(g.length - 0.6, g.length, t))      # při spouštění vede loket
    high = (138.0 + 6 * over, 30.0 + 12 * swing + 46 * lead + 34 * drop, 46.0 + 19 * swing * s, 0.0)
    low = (16.0 + 14 * lead + 12 * drop, 96.0 + 17 * swing * s + 12 * lead + 14 * drop, 80.0 + 3 * over + 1.5 * swing, -88.0)
    arm = lerp(low, high, big)
    e = env(t, g.length, 0.35, 0.45)
    out = {f"arm_{hand}": (arm, w), f"wrist_{hand}": ((9.0 * lag * (1 - big), lerp(90.0, 45.0 * lag, big)), w), f"hand_{hand}": "open",
           "tilt": sgn * (2.0 + 2.5 * big) * e + sgn * 1.5 * swing * big, "head": sgn * 4.0 * e, "shrug": 0.3 * e,
           "brows": (1.2 * e, 0.0), "mouth": "smile", "bob": 0.8 * over + 1.6 * big * e + 0.7 * big * abs(swing),
           "twist": sgn * (8.0 * e + 3.0 * swing), "lean": 4.0 * e - big * 3 * swing,
           "shove": (sgn * (2.5 * e + swing), 0.0)}
    if g.both:
        out[f"arm_{other}"] = ((-10 - 8 * swing, 28 + 9 * lag, 23 + 5 * swing, 0), e)
    return out


def gasp(g: Gesture) -> dict:
    """Lekne se celým tělem: po krátké prodlevě sebou trhne dozadu, usadí se s přetažením, zrychleně dýchá a povolí.

    Čtyři podoby (variant): 0 ruce před sebe dlaněmi ven (každá jinak vysoko), 1 ruka na hruď a záklon, 2 přikrčení
    s rukama u pusy, 3 ucuknutí s hlavou stranou a paží před obličejem. Prodleva i rozmach se řídí povahou postavy
    (dítě reaguje hned a nejvíc); údaj delay prodlevu přepíše."""
    hand, other, sgn = g.hand()
    kind = g.variant(4, 5)
    delay = g.kw.get("delay", lerp(0.2, 0.04, clamp((g.energy - 0.75) / 0.55)) + 0.05 * g.r(2))
    t, length = g.t - delay, g.length - delay
    if t <= 0:
        return {}
    if length < 1.2:                              # krátké leknutí proběhne celé rychleji, jinak by ruce na konci spadly naráz
        t, length = t * 1.2 / length, 1.2
    s = g.s * (0.8 + 0.2 * g.energy)
    hit = spline(t, [(0, 0), (0.06, 0.04), (0.26, 1.0), (0.42, 0.72), (0.6, 0.78), (max(0.75, length - 0.55), 0.5),
                     (length, 0.0)])
    jump = spline(t, [(0, 0), (0.18, 1.0), (0.38, -0.45), (0.58, 0.1), (0.76, 0.0)], free=True)
    hold = smoothstep(0.4, 0.7, t) * smoothstep(0, 0.4, length - t)      # výdrž není strnulá: dech, třes, těkání očí
    pant = math.sin(t * math.tau * 2.6) * hold
    back = {0: 1.0, 1: 1.25, 2: 0.45, 3: 0.8}[kind]
    out = {"lean": (-13.0 * back * hit + 1.5 * pant) * s, "shove": (sgn * 2.0 * hit * (kind == 3), 4.5 * s * hit * back),
           "bob": 2.2 * s * jump + 0.5 * pant, "shrug": hit + 0.12 * pant, "nod": 0.2 * hit * s * back,
           "crouch": 0.07 * max(0.0, -jump) + (0.2 * hit if kind == 2 else 0.12 * hit if kind == 3 else 0.0),
           "brows": (3.5 * hit, -1.5 * hit), "jaw": 0.55 * hit, "blink": False, "staff_rot": -8.0 * hit * s,
           "gaze": (0.35 * noise(t * 2.4, g.seed + 3) * hold, 0.0), "turn": 0.07 * noise(t * 1.3, g.seed + 4) * hold,
           "head": sgn * 3.0 * hit}
    if kind == 3:
        out["turn"] += -sgn * 0.45 * hit
        out["twist"] = -sgn * 9.0 * hit
    if t < 0.12 and kind == 3:
        out["eyes"] = "closed"
    elif hit > 0.2 and t < length - 0.35:
        out["eyes"] = "wide"
    if hit > 0.2:
        out["mouth"] = "o" if t < 0.75 or kind in (0, 2) else "open"
    first = spline(t, [(0, 0), (0.03, 0.0), (0.3, 1.0), (0.46, 0.82), (max(0.75, length - 0.5), 0.6), (length, 0.0)])
    late = spline(t - 0.06, [(0, 0), (0.03, 0.0), (0.32, 1.0), (0.48, 0.82), (max(0.75, length - 0.6), 0.55), (length, 0.0)])
    poses = {0: ((44.0, 98.0, 30.0, -8.0), (30.0, 92.0, 22.0, -4.0)), 1: ((34.0, 116.0, -5.0, 44.0), (-6.0, 30.0, 26.0, 0.0)),
             2: ((44.0, 103.0, 34.0, 3.0), (40.0, 98.0, 28.0, 5.0)), 3: ((64.0, 85.0, 46.0, -18.0), (6.0, 40.0, 30.0, 0.0))}[kind]
    out[f"arm_{hand}"] = (poses[0], first)
    out[f"hand_{hand}"] = "open"
    if g.both:
        out[f"arm_{other}"] = (poses[1], late)
        out[f"hand_{other}"] = "open"
    else:                                         # druhá ruka svírá hůl (nebo předmět) a přitáhne ji k tělu
        out[f"arm_{other}"] = ((24.0, 98.0, 18.0, 0.0), 0.75 * hit)
    return out


def think(g: Gesture) -> dict:
    """Přemýšlí: nejdřív uhnou oči, pak hlava, pak jde ruka k bradě; uprostřed drobné pokývání."""
    t, length = g.t, g.length
    hand, other, sgn = g.hand()
    side = 1.0 if g.r(1) > 0.5 else -1.0
    eyes, body = env(t, length, 0.2, 0.3), env(t - 0.12, length - 0.12, 0.45, 0.45)
    hm = _pulse((t - length * 0.55) / 0.5, 0.4)
    out = {"gaze": (0.7 * side * eyes, 0.6 * eyes), "head": 6.0 * side * body, "turn": 0.12 * side * body,
           "nod": 0.1 * body - 0.12 * hm, "brows": (1.5 * body, -1.0 * body), "tilt": 2.0 * side * body,
           "twist": 3.0 * side * body, f"arm_{hand}": ((54.0, 128.0, -6.0, 38.0), body), f"hand_{hand}": "fist"}
    if g.both:
        out[f"arm_{other}"] = ((20.0, 96.0, -10.0, 60.0), body)
    return out


def bow(g: Gesture) -> dict:
    """Ukloní se: nádech, boky jdou dozadu, páteř se ohne, výdrž a návrat s lehkým přetažením."""
    x, s = g.t / g.length, g.s
    hand, other, sgn = g.hand()
    p = spline(x, [(0, 0), (0.1, -0.06), (0.42, 1.0), (0.62, 1.0), (0.9, -0.04), (1, 0)], free=True)
    w = clamp(p * 1.3)
    out = {"lean": 40.0 * s * p, "shove": (0.0, 3.5 * p), "nod": -0.45 * p, "crouch": 0.06 * max(0.0, p),
           f"arm_{hand}": ((28.0, 100.0, -8.0, 55.0), w)}
    if p > 0.55:
        out["eyes"] = "closed"
    return out


def cheer(g: Gesture) -> dict:
    """Jásá. Tři podoby (variant): 0 podřep a výskok s rukama do V (každá paže jinak vysoko a o chvilku jindy),
    1 dvakrát vyrazí pěstí vzhůru a zhoupne se na špičky (kdo drží hůl, zvedne ji), 2 dvakrát poskočí a zatleská.
    Výchozí podobu určí povaha: dítě skáče, postava s holí zvedá pěst."""
    k = g.length / 1.6
    t, s = g.t / k, g.s
    hand, other, sgn = g.hand()
    kind = g.kw.get("variant")
    if kind is None:
        kind = 0 if g.energy > 1.15 else (1 if not g.both else 2 if g.r(12) > 0.5 else 1)
    e = env(t, 1.6, 0.2, 0.4)
    out = {"brows": (2.0 * e, 0.0), "blink": False}
    if e > 0.3:
        out["eyes"], out["mouth"] = "happy", "grin"
    if kind == 0:
        crouch = spline(t, [(0, 0), (0.2, 0.3), (0.3, 0.0), (0.62, 0.0), (0.72, 0.26), (0.98, 0.03), (1.25, 0.0)])
        air = clamp((t - 0.25) / 0.38)
        hop = 4 * air * (1 - air) if 0 < air < 1 else 0.0
        keys = [(0, 0), (0.1, -0.08), (0.67, 1.03), (0.8, 1.0), (0.9, 0.97), (1.2, 0.6), (1.6, 0.0)]
        w = smoothstep(0, 0.12, t) * smoothstep(0, 0.35, 1.6 - t)
        for which, shift, top, spread in ((hand, 0.0, 149.0, 50.0), (other, 0.06, 140.0 + 8.0 * g.r(31), 44.0 + 8.0 * g.r(32))):
            arms = spline(t - shift, keys, free=True)
            lead = math.sin(math.pi * clamp(arms)) * (1 - smoothstep(0.6, 0.9, t))  # cestou nahoru vede loket
            pose = (top * arms, 14.0 + 240 * max(0.0, -arms) + 55.0 * lead, spread, 0.0)
            if which == hand or g.both:
                out[f"arm_{which}"] = (pose, w)
                out[f"hand_{which}"] = "open"
        out.update({"crouch": crouch * s, "hop": 0.17 * hop * s * g.actor.size, "jaw": 0.8 * hop,
                    "lean": spline(t, [(0, 0), (0.2, 7), (0.42, -6), (0.7, 9), (1.1, 0)]) * s,
                    "nod": 0.3 * clamp(spline(t, keys, free=True)), "tilt": sgn * 3.0 * e})
    elif kind == 1:
        pump = max(_pulse((t - 0.2) / 0.62, 0.34), 0.85 * _pulse((t - 0.78) / 0.62, 0.34))
        w = smoothstep(0, 0.32, t) * smoothstep(0, 0.4, 1.6 - t)
        out.update({f"arm_{hand}": ((58.0 + 78.0 * pump, 88.0 - 69.0 * pump, 54.0, -17.0), w), f"hand_{hand}": "fist",
                    "bob": 2.6 * pump * s, "crouch": 0.1 * (1 - pump) * e * s, "lean": -5.0 * pump * s, "nod": 0.25 * pump,
                    "tilt": -sgn * 4.0 * pump, "twist": sgn * 7.0 * pump, "jaw": 0.6 * pump})
        if not g.both:                            # druhá ruka zvedne hůl
            lift = env(t - 0.05, 1.45, 0.3, 0.45)
            out[f"arm_{other}"] = ((42.0 + 18.0 * pump, 54.0, 35.0, 0.0), lift)
    else:
        hop = max(_pulse((t - 0.2) / 0.36, 0.5), 0.8 * _pulse((t - 0.66) / 0.36, 0.5))
        clap = math.sin(t * math.tau * 3.1) * e
        w = smoothstep(0, 0.3, t) * smoothstep(0, 0.4, 1.6 - t)
        for which, shift in ((hand, 0.0), (other, 3.0)):
            if which == hand or g.both:
                out[f"arm_{which}"] = ((66.0 + shift, 96.0, 8.0 - 9.0 * clap, 26.0 + 14.0 * clap), w)
                out[f"hand_{which}"] = "open"
        out.update({"hop": 0.07 * hop * s * g.actor.size, "crouch": 0.12 * (1 - hop) * e * s, "bob": 1.0 * hop,
                    "lean": 3.0 * e, "nod": 0.2 * e, "head": sgn * 5.0 * e, "jaw": 0.5 * e})
    return out


def point(g: Gesture) -> dict:
    """Ukáže rukou na cíl: krátké přitažení, vystřelení paže s přetažením, výdrž, návrat. Hlava cíl sleduje."""
    t, length, hand = g.t, g.length, g.hand()[0]
    w = spline(t, [(0, 0), (0.1, 0.0), (0.42, 1.0), (length - 0.45, 1.0), (length, 0.0)])
    pull = _pulse(t / 0.3, 0.5)
    target = g.actor.aim(g.kw["target"], hand, 0.94)
    side = g.actor.side_of(g.kw["target"])
    out = {f"reach_{hand}": (target, w), f"hand_{hand}": "open", f"wrist_{hand}": ((-12, 38), w), f"arm_{hand}": ((12.0, 75.0, 2.0, 10.0), pull * (1 - w)),
           "lean": 4.0 * w - 2.0 * pull, "twist": 9.0 * side * w, "brows": (1.0 * w, 0.0)}
    if g.kw.get("look", True):
        out["watch"] = (g.kw["target"], env(t, length * 0.75, 0.2, 0.4))
    return out


def offer_hand(g: Gesture) -> dict:
    """Podá ruku k bodu (nebo k ruce partnera): předkloní se, natáhne paži dlaní vzhůru a drží."""
    t, length, hand = g.t, g.length, g.hand()[0]
    w = spline(t, [(0, 0), (0.1, 0.0), (0.55, 1.0), (length - 0.5, 1.0), (length, 0.0)])
    target = g.actor.aim(g.kw["target"], hand, 0.97, exact=True)
    low = g.actor.lowness(g.kw["target"])
    return {f"reach_{hand}": (target, w), f"hand_{hand}": "open", f"wrist_{hand}": ((-10.0, 75.0), w),
            "lean": (9.0 + 22.0 * low) * w, "crouch": 0.35 * low * w, "shove": (0.0, -2.0 * w),
            "watch": (g.kw["target"], w)}


def pull_up(g: Gesture) -> dict:
    """Vytáhne partnera na nohy: chytí, na okamžik ucítí jeho váhu, zapře zadní nohu, zakloní se jako protiváha
    a ruku přitáhne k tělu; nakonec se s přetažením srovná."""
    if "pair" in g.kw:
        role, pair, hand = g.kw["role"], g.kw["pair"], g.hand()[0]
        x = g.t / g.length
        offer = env(x, 1, .32 if role else .22, .14)
        load = smoothstep(.405, .675, x) * (1 - smoothstep(.76, 1, x))
        grip = .34 <= x < .845
        target = g.actor._clasp(pair, role, g.t, load)
        g.actor._contact = [pair["actors"][1 - role].tag, hand, pair["hands"][1 - role], grip]
        out = {f"reach_{hand}": (target, offer), f"hand_{hand}": "fist" if grip else "open",
               f"wrist_{hand}": ((0, -42 if role else 64), offer), "brows": (-.7 * load, 3 * load),
               "jaw": .32 * load, "mouth": "frown" if load > .6 else "neutral"}
        if role:
            out.update(lean=13 * offer - 26 * load, nod=-.34 * load, shrug=.6 * load)      # visí za ruku, tvář drží vzhůru
        else:
            dig = offer * (1 - smoothstep(.43, .64, x))
            out.update(lean=27 * dig - 36 * load, shove=(0, -4 * dig + 7 * load),
                       crouch=.35 * dig + .12 * load, stride=18 * offer, shrug=.45 * load,
                       twist=9 * load, nod=-.4 * load)
        return out
    t, length, hand = g.t, g.length, g.hand()[0]
    x = t / length
    p = spline(x, [(0, 0), (0.2, -0.1), (0.3, -0.14), (0.7, 1.0), (0.82, 1.05), (1, 1.0)], free=True)
    bell = math.sin(math.pi * clamp((x - 0.2) / 0.8)) ** 1.2      # záklon až s tahem, jinak by ruce rozpojil
    if "from" not in g.cache:
        g.cache["from"] = g.actor.hand_world(hand)
    end = g.actor.front_point(0.3, 0.74)
    target = tuple(lerp(a, b, clamp(p)) for a, b in zip(g.cache["from"], end))
    w = 1.0 - smoothstep(0.82, 1.0, x)
    dig = max(0.0, -p) * 7.0                      # zaváhání: tělo se nejdřív přikrčí a předkloní k partnerovi
    return {f"reach_{hand}": (target, w), f"hand_{hand}": "fist", "lean": -44.0 * bell + 12.0 * dig,
            "shove": (0.0, 10.5 * bell), "crouch": 0.24 * dig + 0.10 * bell,
            "stride": 17.0 if 0.06 < x < 0.88 else 0.0, "shrug": 0.5 * bell, "brows": (0.0, 2.2 * bell),
            "twist": -6.0 * bell * (1.0 if hand == "a" else -1.0), "jaw": 0.3 * bell, "mouth": "frown" if bell > 0.5 else "neutral"}


def _item_spot(g: Gesture, grab: float):
    """Kde předmět leží: do uchopení se bere skutečná poloha, potom už zapamatovaná (předmět je v ruce)."""
    if "spot" not in g.cache or g.t < grab:
        g.cache["spot"] = g.actor.point_of(g.kw["target"])
    return g.cache["spot"]


def _thing(g: Gesture) -> bool:
    """Cílem je skutečná věc: ruce k ní vede film/touch.py, gesto hraje jen tělo a oči."""
    return hasattr(g.kw.get("target"), "grip")


def pick_up(g: Gesture) -> dict:
    """Zvedne předmět ze země: pohled dolů, dřep s nakročením, sáhne, uchopí (nejdřív v čase PICK_GRAB) a vstane s ním.
    Cílem je bod, nebo rekvizita (Prop) – ta se zvedne, až když na ní prsty opravdu dosednou, a nese ji dál."""
    k = g.length / 2.2
    t, hand = g.t / k, g.hand()[0]
    spot = _item_spot(g, PICK_GRAB * k)
    palm = (spot[0], spot[1], spot[2] + 4.5 * g.actor.unit)
    down = spline(t, [(0, 0), (0.14, -0.05), (0.74, 0.95), (0.95, 1.03), (1.1, 0.97), (1.85, 0.0), (2.2, 0.0)], free=True)
    reach = smoothstep(0.3, 0.85, t) * (1 - smoothstep(1.05, 1.5, t))
    carry = smoothstep(1.1, 1.5, t) * (1 - smoothstep(1.85, 2.2, t))
    if _thing(g):
        low = g.cache.setdefault("low", g.actor.lowness(spot) ** 0.7)
        down = spline(t, [(0, 0), (0.14, -0.05), (0.7, 0.95), (0.95, 1.0), (1.2, 0.98), (1.95, 0.0), (2.2, 0.0)], free=True) * low
        return {"crouch": 0.80 * down, "lean": 20.0 * down, "stride": 9.0 if 0.1 < t < 1.75 and low > 0.3 else 0.0,
                "watch": (spot, 0.8 * smoothstep(0.0, 0.3, t) * (1 - smoothstep(1.5, 2.1, t)))}
    return {"crouch": 0.82 * down, "lean": 21.0 * down, "stride": 9.0 if 0.1 < t < 1.75 else 0.0,
            f"reach_{hand}": (palm, reach), f"hand_{hand}": "open" if t < 0.95 else "fist",
            f"arm_{hand}": ((16.0, 72.0, 12.0, 6.0), carry), "watch": (spot, 0.7 * clamp(down * 1.5) * (1 - carry))}


def put_down(g: Gesture) -> dict:
    """Položí předmět z ruky na bod (zem, kláda, stůl): podívá se tam, sníží se podle výšky cíle, položí (čas
    PUT_AT), pustí a narovná se. Bez cíle ho položí na zem před sebe."""
    k = g.length / 1.9
    t, hand = g.t / k, g.hand()[0]
    if "spot" not in g.cache:
        target = g.kw.get("target")
        g.cache["spot"] = tuple(g.actor.point_of(target) if target is not None else g.actor.front_point(0.3, 0.0))
    spot = g.cache["spot"]
    if "low" not in g.cache:                      # jak moc se musí sehnout: podle dosahu ruky (vsedě na lavici skoro vůbec)
        g.cache["low"] = g.actor.stretch(spot, hand) * g.actor.lowness(spot) ** 0.5
        g.cache["side"] = g.actor.side_of(spot)
    low, side = g.cache["low"], g.cache["side"]
    palm = (spot[0], spot[1], spot[2] + 8.5 * g.actor.unit)
    down = spline(t, [(0, 0), (0.12, -0.04), (0.7, 1.0), (1.0, 1.0), (1.7, 0.0), (1.9, 0.0)], free=True)
    reach = smoothstep(0.2, 0.75, t) * (1 - smoothstep(1.0, 1.45, t))
    if g.actor._held or g.cache.get("hooked"):    # skutečný předmět: ruce vede film/touch.py, tělo se jen sníží
        down = spline(t, [(0, 0), (0.12, -0.04), (0.7, 1.0), (1.15, 1.0), (1.8, 0.0), (1.9, 0.0)], free=True)
        return {"crouch": 0.7 * low * down, "lean": (5.0 + 24.0 * low) * down, "stride": 9.0 * low if 0.1 < t < 1.5 else 0.0,
                "twist": 14.0 * side * down, "tilt": 5.0 * side * down * (1 - low), "nod": -0.12 * down,
                "watch": (spot, 0.75 * clamp(down * 1.5))}
    return {"crouch": 0.8 * low * down, "lean": (6.0 + 30.0 * low) * down, "stride": 9.0 * low if 0.1 < t < 1.5 else 0.0,
            "twist": 12.0 * side * down, "tilt": 6.0 * side * down * (1 - low),
            f"reach_{hand}": (palm, reach), f"hand_{hand}": "fist" if t < PUT_AT else "open",
            "watch": (spot, 0.55 * clamp(down * 1.5)), "nod": -0.12 * down}


def give(g: Gesture) -> dict:
    """Podá předmět z ruky druhé postavě: natáhne ruku mezi sebe a ji, v čase GIVE_AT ho předá a ruku stáhne."""
    k = g.length / 1.6
    t, hand = g.t / k, g.hand()[0]
    other = g.kw["target"]
    meet = g.actor.aim(other.chest_world() if hasattr(other, "chest_world") else other, hand, 0.82)
    w = spline(t, [(0, 0), (0.1, 0.0), (0.55, 1.0), (GIVE_AT + 0.15, 1.0), (1.6, 0.0)])
    if g.actor._held or g.cache.get("hooked"):    # skutečný předmět: oči napřed na něj, při pouštění na druhého
        w = spline(t, [(0, 0), (0.1, 0.0), (0.6, 1.0), (GIVE_AT + 0.42, 1.0), (1.6, 0.0)])
        return {"lean": 5.0 * w, "watch": (other, clamp(w * 1.5)), "brows": (1.0 * w, 0.0),
                "nod": -0.10 * _pulse((t - GIVE_AT - 0.3) / 0.5, 0.4)}
    return {f"reach_{hand}": (meet, w), "lean": 7.0 * w, "shove": (0.0, -1.5 * w), "watch": (other, clamp(w * 1.4)),
            "brows": (1.0 * w, 0.0), f"hand_{hand}": "fist" if t < GIVE_AT else "open"}


def take(g: Gesture) -> dict:
    """Vezme si předmět z ruky druhé postavy (pouští ho gesto give dárce; samo se spustí u příjemce)."""
    k = g.length / 1.6
    t, hand = g.t / k, g.hand()[0]
    giver = g.kw["target"]
    if getattr(giver, "_held", None) or g.cache.get("thing"):    # skutečný předmět: ruce vede film/touch.py
        if "thing" not in g.cache:
            g.cache["thing"] = next(iter(giver._held.values()))
        w = spline(t, [(0, 0), (0.15, 0.0), (GIVE_AT - 0.1, 1.0), (GIVE_AT + 0.4, 1.0), (1.6, 0.0)])
        eyes = giver if t > GIVE_AT + 0.45 else g.cache["thing"].where()
        return {"lean": 4.0 * w, "watch": (eyes, clamp(w * 1.4))}
    if t < GIVE_AT or "at" not in g.cache:
        g.cache["at"] = tuple(giver.hand_world(g.kw.get("from", "b"))) if hasattr(giver, "hand_world") else tuple(giver)
    spot = g.cache["at"]
    w = spline(t, [(0, 0), (0.22, 0.0), (GIVE_AT - 0.08, 1.0), (GIVE_AT + 0.1, 1.0), (1.45, 0.0), (1.6, 0.0)])
    return {f"reach_{hand}": ((spot[0], spot[1], spot[2] - 2.0 * g.actor.unit), w), "lean": 6.0 * w,
            "watch": (spot, clamp(w * 1.4) * (1 - smoothstep(GIVE_AT + 0.1, 1.4, t))), f"hand_{hand}": "open" if t < GIVE_AT else "fist"}


def stow(g: Gesture) -> dict:
    """Schová předmět z ruky k pasu (do váčku, za opasek): ruka jde k boku, předmět zmizí (čas STOW_AT) a ruka se vrátí."""
    k = g.length / 1.2
    t, hand = g.t / k, g.hand()[0]
    sgn = 1.0 if hand == "a" else -1.0
    w = spline(t, [(0, 0), (0.42, 1.0), (0.72, 1.0), (1.2, 0.0)])
    if g.actor._held or g.cache.get("hooked"):
        w = spline(t, [(0, 0), (0.42, 1.0), (0.75, 1.0), (1.2, 0.0)])
        return {"nod": -0.34 * w, "turn": sgn * 0.2 * w, "twist": sgn * 5.0 * w, "tilt": sgn * 3.0 * w, "gaze": (0.0, -0.6 * w)}
    pouch = g.actor.body_point(sgn * 12.0, -16.0, 48.0 * g.actor.dims["hips"] / 46.0)      # váček na opasku vpředu
    return {f"reach_{hand}": (pouch, w), f"wrist_{hand}": ((18.0, 0.0), w), "nod": -0.3 * w, "turn": sgn * 0.28 * w, "twist": sgn * 6.0 * w,
            "tilt": sgn * 3.0 * w, "gaze": (0.0, -0.5 * w)}


#: Kroky kouzel v podílu délky gesta. body = o kolik se tělo posune dopředu (jednotky), feet = (začátek, dopad, noha,
#: kam dopředu, šířka, vytočení špičky, zdvih); "rear" je noha na straně hole, "lead" ta druhá. Provádí je Actor._cast_steps.
CAST_STEPS = {
    "quick": {"body": [(0, 0), (0.24, -5), (0.48, 17), (0.58, 19), (0.72, 15), (0.95, 0)],
              "feet": [(0.24, 0.47, "lead", 35, 8, 4, 6.0), (0.7, 0.92, "lead", 0, 7, 8, 4.0)]},
    "heavy": {"body": [(0, 0), (0.1, 2), (0.26, -13), (0.36, -13), (0.5, 25), (0.55, 28), (0.66, 19), (0.84, 22), (1, 22)],
              "feet": [(0.07, 0.21, "rear", -24, 9, 38, 5.0), (0.36, 0.505, "rear", 44, 8, 6, 8.0), (0.64, 0.75, "lead", 16, 9, 14, 3.5),
                       (0.85, 0.96, "rear", 24, 8, 8, 3.5)]},
    "focus": {"body": [(0, 0), (0.3, -2), (0.44, -4), (0.51, 11), (0.6, 13), (0.8, 10), (1, 5)],
              "feet": [(0.42, 0.5, "lead", 22, 8, 4, 4.0), (0.84, 0.95, "lead", 5, 7, 8, 3.0)]},
}


def _aim(g: Gesture) -> float:
    """O kolik stupňů sklonit hůl od svislice, aby krystal mířil na cíl (90 = vodorovně)."""
    target = g.kw.get("target")
    if target is None:
        return 74.0
    d = g.actor.point_of(target) - g.actor.front_point(0.0, 0.85)
    return clamp(90.0 - math.degrees(math.atan2(d.z, max(0.05, d.xy.length))), 48.0, 86.0)


def cast(g: Gesture) -> dict:
    """Sešle kouzlo celým tělem; vyletí v polovině délky (CAST_PEAK). Kroky dodává CAST_STEPS, podoby jsou tři:

    form="quick" (asi 1,3 s) krátký nápřah u boku, výpad přední nohou a přímé bodnutí holí na cíl, návrat;
    form="heavy" (asi 2,4 s) úkrok dozadu, hůl za rameno, mocný úder přes krok zadní nohou, zpětný ráz tělo odhodí;
    form="focus" (asi 3 s) hůl stojí, volná ruka sbírá sílu před tělem, stoj na špičkách, vytlačení dlaní a dozvuk.
    Bez hole kouzlí volnou rukou dlaní vpřed.
    """
    x, s, kind = g.t / g.length, g.s, g.kw.get("form", "quick")
    staff = getattr(g.actor, "staff_hand", None)
    if staff:
        main, other, sign = (staff, "b", 1.0) if staff == "a" else (staff, "a", -1.0)
    else:
        main, other, sign = g.hand()
    w = smoothstep(0, 0.1, x) * (1 - smoothstep(0.82, 1.0, x))
    if kind == "focus":
        out = _cast_focus(g, x, w, main, other, sign, staff)
    else:
        aim = _aim(g)
        if kind == "heavy":
            twist = spline(x, [(0, 0), (0.12, -8), (0.28, 30), (0.38, 33), (0.5, -24), (0.56, -30), (0.7, -14), (1, 0)])
            hips = spline(x, [(0, 0), (0.25, 26), (0.34, 26), (0.48, -14), (0.6, -16), (0.85, -4), (1, 0)])
            lean = spline(x, [(0, 0), (0.12, 5), (0.3, -15), (0.38, -16), (0.5, 20), (0.545, 25), (0.62, 3), (0.72, 8), (1, 0)])
            crouch = spline(x, [(0, 0), (0.24, 0.32), (0.36, 0.42), (0.47, 0.1), (0.55, 0.42), (0.75, 0.3), (1, 0)])
            rot = spline(x, [(0, 0), (0.14, 10), (0.3, -40), (0.38, -46), (0.5, aim), (0.55, aim + 5), (0.63, aim - 34), (0.76, aim - 24), (1, 0)])
            lift = spline(x, [(0, 0), (0.28, -14), (0.38, -16), (0.5, 0), (0.75, 8), (1, 0)])
            main_arm = spline(x, [(0, (10, 60, 10, 0)), (0.13, (34, 60, 14, 0)), (0.29, (112, 78, 78, -24)), (0.38, (120, 82, 82, -26)),
                                  (0.5, (90, 6, 50, 0)), (0.55, (84, 4, 54, 0)), (0.63, (112, 34, 40, 0)), (0.78, (72, 44, 30, 0)),
                                  (1, (10, 60, 10, 0))])
            other_arm = spline(x, [(0, (8, 14, 6, 0)), (0.2, (60, 40, 14, 0)), (0.36, (84, 18, 10, 0)), (0.5, (-34, 30, 26, 0)),
                                   (0.58, (-42, 26, 34, 0)), (0.68, (4, 40, 46, 0)), (0.84, (10, 30, 18, 0)), (1, (8, 14, 6, 0))])
            shove = spline(x, [(0, 0), (0.3, 3), (0.5, -3), (0.63, 4), (0.8, 0)])
        else:
            twist = spline(x, [(0, 0), (0.22, 27), (0.29, 29), (0.48, -26), (0.56, -29), (0.76, -8), (1, 0)])
            hips = spline(x, [(0, 0), (0.22, 18), (0.28, 18), (0.45, -13), (0.6, -13), (0.85, 0)])
            lean = spline(x, [(0, 0), (0.22, -7), (0.29, -7), (0.48, 15), (0.56, 18), (0.75, 6), (1, 0)])
            crouch = spline(x, [(0, 0), (0.22, 0.2), (0.34, 0.24), (0.52, 0.2), (0.6, 0.26), (0.8, 0.1), (1, 0)])
            rot = spline(x, [(0, 0), (0.2, 34), (0.29, 40), (0.49, aim), (0.6, aim + 3), (0.76, 38), (1, 0)])
            lift = spline(x, [(0, 0), (0.25, 14), (0.32, 13), (0.5, 3), (0.75, 5), (1, 0)])
            main_arm = spline(x, [(0, (10, 60, 10, 0)), (0.2, (-26, 104, 26, 0)), (0.29, (-32, 108, 28, 0)), (0.49, (88, 5, 46, 0)),
                                  (0.6, (90, 3, 48, 0)), (0.76, (46, 46, 26, 0)), (1, (10, 60, 10, 0))])
            other_arm = spline(x, [(0, (8, 14, 6, 0)), (0.24, (62, 30, 14, 0)), (0.48, (-30, 34, 26, 0)), (0.6, (-34, 28, 28, 0)),
                                   (0.8, (0, 26, 14, 0)), (1, (8, 14, 6, 0))])
            shove = spline(x, [(0, 0), (0.25, 3), (0.5, -3), (0.8, 0)])
        out = {"twist": sign * twist * s, "hips": sign * hips * s, "lean": lean * s, "shove": (0.0, shove * s), "crouch": crouch * s,
               "turn": -sign * (twist + hips) * s / 66.0, "brows": (-0.5 * w, 2.8 * w), f"arm_{main}": (main_arm, w),
               f"arm_{other}": (other_arm, w), f"hand_{other}": "open", "jaw": 0.8 * _pulse((x - 0.44) / 0.22, 0.3),
               "shrug": 0.35 * _pulse(x / 0.45, 0.6)}
        if staff:
            out["staff_rot"], out["staff_tilt"], out["staff_plant"] = rot * s, sign * lift * s, False
        else:
            out[f"wrist_{main}"], out[f"hand_{main}"] = ((55.0 * smoothstep(0.4, 0.5, x), 0.0), w), "open"
    if g.kw.get("target") is not None:
        out["watch"] = (g.kw["target"], w)
    return out


def _cast_focus(g: Gesture, x: float, w: float, main: str, other: str, sign: float, staff) -> dict:
    """Soustředěné kouzlo: hůl drží zem, volná ruka krouží, stahuje sílu k hrudi a pak ji pomalu vytlačí od sebe."""
    s, free, side = g.s, other if staff else main, -sign if staff else sign
    gather = smoothstep(0.05, 0.3, x) * (1 - smoothstep(0.42, 0.5, x))
    ring = math.sin((x - 0.06) * g.length * 4.6) * gather                      # malé kroužení dlaně
    swirl = math.cos((x - 0.06) * g.length * 4.6) * gather
    arm = spline(x, [(0, (8, 14, 6, 0)), (0.12, (30, 62, 26, 10)), (0.34, (40, 98, 20, 26)), (0.43, (18, 122, 24, 26)), (0.5, (86, 10, 20, 0)),
                     (0.56, (93, 3, 22, 0)), (0.72, (84, 14, 20, 0)), (0.88, (36, 26, 10, 0)), (1, (8, 14, 6, 0))])
    arm = (arm[0] + 9 * ring, arm[1] + 7 * swirl, arm[2] + 8 * swirl, arm[3])
    twist = spline(x, [(0, 0), (0.34, 16), (0.43, 22), (0.5, -16), (0.58, -19), (0.8, -8), (1, 0)])
    push = smoothstep(0.44, 0.5, x) * (1 - smoothstep(0.62, 0.9, x))
    out = {"twist": side * twist * s, "hips": side * spline(x, [(0, 0), (0.42, 12), (0.5, -8), (0.8, -4), (1, 0)]) * s,
           "lean": spline(x, [(0, 0), (0.2, 4), (0.36, -5), (0.43, -9), (0.51, 12), (0.6, 13), (0.74, 5), (0.86, 7), (1, 0)]) * s,
           "crouch": spline(x, [(0, 0), (0.2, 0.18), (0.33, 0.1), (0.42, 0.0), (0.5, 0.2), (0.75, 0.1), (1, 0)]) * s,
           "heels": spline(x, [(0, 0), (0.24, 0), (0.4, 1.0), (0.45, 0.9), (0.51, 0), (1, 0)], free=False),
           "nod": spline(x, [(0, 0), (0.15, -0.35), (0.36, 0.1), (0.5, 0.0), (0.82, -0.2), (1, 0)]),
           "turn": -side * twist * s / 70.0, "brows": (0.4 * gather - 0.4 * push, 1.6 * w),
           f"arm_{free}": (arm, w), f"wrist_{free}": ((60.0 * push + 20.0 * gather, 30.0 * gather), w), f"hand_{free}": "open",
           "jaw": 0.55 * _pulse((x - 0.46) / 0.3, 0.25), "shrug": 0.7 * spline(x, [(0, 0), (0.4, 1.0), (0.5, 0.2), (0.78, -0.2), (1, 0)])}
    if 0.16 < x < 0.36:
        out["eyes"] = "half" if x < 0.2 or x > 0.32 else "closed"
    if staff:
        out["staff_plant"] = True
    return out


def hit(g: Gesture) -> dict:
    """Zásah: trup se prohne dozadu, hlava švihne, paže vyletí do stran a dozadu (ne k obličeji), kolena povolí;
    kroky dozadu dodá lokomoce (Actor)."""
    k = g.length / 1.4
    t, s = g.t / k, g.s
    hand, other, sgn = g.hand()
    side = g.kw.get("side", 0.0)                  # odkud rána přišla: -1..1 (kladné = od ruky a)
    lean = spline(t, [(0, 0), (0.19, -20), (0.34, -10), (0.56, 12), (0.9, 3), (1.4, 0)])
    nodv = spline(t, [(0, 0), (0.16, 0.47), (0.39, -0.33), (0.66, 0.05), (1.4, 0)])
    fling = spline(t, [(0, 0), (0.2, 1.0), (0.55, 0.5), (1.1, 0.0)])
    late = spline(t - 0.05, [(0, 0), (0.2, 1.0), (0.55, 0.5), (1.1, 0.0)])
    out = {"lean": lean * s, "nod": nodv * s, "tilt": -14.0 * side * fling * s, "twist": -16.0 * side * fling * s,
           "crouch": 0.26 * _pulse((t - 0.12) / 0.6, 0.35) * s, "shrug": 0.8 * fling, "jaw": 0.7 * fling,
           "brows": (-1.0 * fling, -2.5 * fling), f"arm_{hand}": ((-22.0, 34.0, 66.0, 0.0), fling), "blink": False,
           "staff_rot": -14.0 * fling * s, f"hand_{hand}": "open"}
    out[f"arm_{other}"] = ((-10.0, 46.0, 52.0, 0.0), late) if g.both else ((24.0, 84.0, 34.0, 0.0), fling * 0.8)
    if 0.02 < t < 0.3:
        out["eyes"] = "closed"
    elif t < 0.85:
        out["eyes"] = "wide"
    return out



# ---- pád po zásahu a vstávání -------------------------------------------------------------------
# Pád není gesto nad stojící postavou: od chvíle, kdy tělo ztratí oporu, vede celou kostru sled póz v soustavě, která
# se v tom okamžiku zastaví ve světě (viz Actor._fall_tick). Jednotky návrhu a stupně; +x = strana, na kterou padá,
# +y = dozadu, +z = nahoru. Časy jsou ve vteřinách od zásahu, náběhy úseků: "drop" zrychluje jako tíha, "rise" po
# odrazu zpomaluje, bez údaje je křivka hladká.

FALL_LOSE, FALL_HAND, FALL_HIP, FALL_BACK, FALL_REST = 0.40, 0.76, 0.84, 1.0, 1.7
RISE_GRAB, RISE_KNEEL, RISE_LEN = 0.42, 1.95, 3.1

_SEGMENT = {"drop": lambda x: 0.16 * x + 0.84 * x * x, "slam": lambda x: 0.35 * x + 0.65 * x * x, "rise": lambda x: 1 - (1 - x) ** 2,
            "sine": lambda x: 0.5 - 0.5 * math.cos(math.pi * x)}


def track(t: float, keys: list):
    """Klíče [(čas, hodnota[, náběh])]: úseky s náběhem mají na konci dopad (zlom rychlosti), ostatní jdou hladce."""
    if all(len(k) < 3 for k in keys):
        return spline(t, keys)
    if t <= keys[0][0]:
        return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            x = (t - a[0]) / (b[0] - a[0])
            return lerp(a[1], b[1], _SEGMENT[b[2] if len(b) > 2 else "sine"](x))
    return keys[-1][1]


FALL = {
    "pz": [(0.40, 41.0), (0.84, 11.5, "drop"), (0.93, 14.0, "rise"), (1.03, 10.5, "drop"), (1.3, 10.2)],
    "py": [(0.40, 5.0), (0.62, 16.0), (0.84, 31.0), (1.05, 37.5), (1.35, 39.0)],
    "px": [(0.40, 0.0), (0.62, 4.0), (0.84, 9.0), (1.1, 12.0), (1.4, 12.0)],
    "pitch": [(0.40, -8.0), (0.62, -23.0), (0.84, -51.0), (1.0, -73.0, "slam"), (1.09, -73.5, "rise"), (1.24, -84.0), (1.4, -84.0)],
    "spin": [(0.40, 6.0), (0.62, 26.0), (0.84, 56.0), (1.0, 50.0), (1.28, 22.0), (1.7, 16.0)],
    "yaw": [(0.40, 0.0), (0.84, 8.0), (1.3, 13.0)],
    "curl": [(0.40, 4.0), (0.62, 18.0), (0.84, 32.0), (1.0, 18.0), (1.1, -5.0), (1.28, 5.0), (1.6, 1.0)],
    "bend": [(0.40, -4.0), (0.66, -9.0), (0.84, -15.0), (1.0, 7.0), (1.2, 0.0), (1.6, -2.0)],
    "twist": [(0.40, -10.0), (0.66, 6.0), (0.84, 14.0), (1.05, -5.0), (1.5, 0.0)],
    "head": [(0.40, -8.0), (0.62, 10.0), (0.84, 26.0), (1.04, 36.0), (1.3, 6.0), (1.46, 12.0), (1.7, 5.0), (2.0, 7.0)],
    "head_turn": [(0.40, 4.0), (0.84, -14.0), (1.04, -8.0), (1.3, 6.0), (1.7, 20.0), (2.4, 17.0)],
    "head_roll": [(0.40, 4.0), (0.84, -8.0), (1.24, 6.0), (1.5, 3.0), (1.8, 7.0)],
    # chodidla (x, y, výška, sklon, vytočení): bližší ke straně pádu a vzdálenější; None = kde právě stojí
    "near": [(0.76, None), (0.97, (13.0, 9.0, 13.0, -42.0, 16.0)), (1.14, (18.0, 5.0, 0.0, -50.0, 26.0), "drop"),
             (1.2, (18.5, 4.0, 1.8, -52.0, 28.0), "rise"), (1.27, (19.0, 4.0, 0.0, -52.0, 30.0), "drop")],
    "far": [(0.80, None), (1.04, (-4.0, 8.0, 21.0, -48.0, -6.0)), (1.27, (-2.0, 1.0, 0.0, -62.0, -10.0), "drop"),
            (1.35, (-2.0, 0.5, 3.0, -64.0, -10.0), "rise"), (1.43, (-2.0, 0.0, 0.0, -66.0, -12.0), "drop")],
    # ruka na straně pádu hledá zem (bod a váha dosahu), pak povolí; druhá vyletí, setrvačností jde přes hlavu a sklouzne na břicho
    "catch": [(0.44, 0.0), (0.74, 1.0), (1.0, 1.0), (1.3, 0.0)],
    "near_arm": [(0.30, (-22.0, 34.0, 62.0, 0.0)), (0.62, (-30.0, 22.0, 46.0, 0.0)), (1.0, (-8.0, 40.0, 42.0, 0.0)), (1.4, (14.0, 26.0, 40.0, 0.0))],
    "far_arm": [(0.30, (30.0, 60.0, 50.0, 0.0)), (0.55, (72.0, 34.0, 58.0, -10.0)), (0.84, (92.0, 26.0, 44.0, 0.0)), (1.0, (116.0, 22.0, 34.0, 0.0)),
                (1.16, (104.0, 48.0, 22.0, 14.0)), (1.5, (36.0, 92.0, -4.0, 40.0)), (2.2, (30.0, 94.0, -5.0, 42.0))],
}
FALL_CATCH = (25.0, 41.0, 4.2)          # kam dosedne ruka, která tlumí pád

#: Vstávání po pádu: nadzvedne hlavu a sáhne po holi, přes bok a ruku se posadí, podsune nohu a přejde do kleku.
#: První klíč (None) se doplní pózou, ve které postava leží. Klek leží o RISE_SHIFT jednotek dál vzadu než pád.
RISE_SHIFT = 19.0
RISE = {
    "pz": [(0.0, None), (0.4, 10.5), (0.8, 12.0), (1.15, 12.5), (1.55, 20.5), (1.95, 21.5)],
    "py": [(0.0, None), (0.4, 39.0), (0.8, 37.5), (1.15, 35.0), (1.55, 26.0), (1.95, 22.0)],
    "px": [(0.0, None), (0.4, 13.0), (0.8, 14.0), (1.15, 11.0), (1.55, 5.0), (1.95, 0.0)],
    "pitch": [(0.0, None), (0.4, -76.0), (0.8, -48.0), (1.15, -12.0), (1.55, 21.0), (1.95, 13.0)],
    "spin": [(0.0, None), (0.4, 28.0), (0.8, 50.0), (1.15, 42.0), (1.55, 15.0), (1.95, 0.0)],
    "yaw": [(0.0, None), (0.8, 8.0), (1.55, 0.0)],
    "curl": [(0.0, None), (0.4, 16.0), (0.8, 27.0), (1.15, 19.0), (1.55, 20.0), (1.95, 10.0)],
    "bend": [(0.0, None), (0.4, -5.0), (0.8, -13.0), (1.15, -15.0), (1.55, -5.0), (1.95, 0.0)],
    "twist": [(0.0, None), (0.8, 8.0), (1.15, -4.0), (1.95, 0.0)],
    "head": [(0.0, None), (0.32, 24.0), (0.8, 4.0), (1.15, -8.0), (1.55, -12.0), (1.95, -10.0)],
    "head_turn": [(0.0, None), (0.32, -22.0), (0.8, -8.0), (1.15, -34.0), (1.55, -10.0), (1.95, 0.0)],
    "head_roll": [(0.0, None), (0.5, -4.0), (1.2, 3.0), (1.95, 0.0)],
    "near": [(0.0, None), (0.3, None), (0.75, (17.0, 14.0, 1.5, -18.0, 30.0)), (1.1, (18.0, 25.0, 2.0, 8.0, 24.0)),
             (1.5, (11.0, 43.0, 3.0, 48.0, 8.0)), (1.9, (6.5, 49.0, 0.0, 90.0, 0.0))],
    "far": [(0.0, None), (0.12, None), (0.42, (-6.0, 6.0, 4.0, -22.0, -8.0)), (0.7, (-7.0, 9.0, 0.0, 0.0, -5.0))],
    "catch": [(0.12, 0.0), (0.5, 1.0), (1.3, 1.0), (1.72, 0.0)],
    "near_arm": [(0.0, None), (0.5, (-20.0, 40.0, 30.0, 0.0)), (1.4, (0.0, 40.0, 24.0, 0.0)), (1.95, (44.0, 38.0, 4.0, 0.0))],
    "far_arm": [(0.0, None), (0.5, (30.0, 60.0, 10.0, 20.0)), (1.2, (34.0, 70.0, 8.0, 10.0)), (1.95, (16.0, 60.0, 12.0, 0.0))],
    # hůl: výška nad zemí ve stupních; hrot se přitom přisune k noze
    "staff": [(0.42, 0.0), (0.62, 3.0), (0.9, 24.0), (1.2, 50.0), (1.6, 79.0), (1.95, 88.0)],
}
RISE_CATCH = (27.0, 47.0, 4.2)


def fall_pose(t: float, feet: dict, table: dict = FALL, base: dict | None = None) -> dict:
    """Póza pádu (nebo vstávání) v čase t. feet = kde chodidla stála, base = póza ležící postavy pro první klíče."""
    out = {}
    for name, keys in table.items():
        start = feet.get(name) if base is None else base.get(name)
        out[name] = track(t, [(k[0], start, *k[2:]) if k[1] is None else k for k in keys])
    return out


def fall(g: Gesture) -> dict:
    """Zásah, který postavu porazí: trup se zlomí dozadu, hlava se opozdí a švihne, paže hledají rovnováhu, kolena
    povolí a kroky dozadu váhu nedoženou. Od FALL_LOSE vede tělo sled póz FALL."""
    t, s = g.t, min(1.15, g.s)
    side = g.kw.get("sign", 1.0)                  # +1 = padá k ruce a
    lean = spline(t, [(0, 0), (0.13, -17), (0.27, -10), (0.42, -14), (0.8, 0)])
    nodv = spline(t, [(0, 0), (0.1, -0.24), (0.32, 0.4), (0.46, 0.1), (0.7, 0)])
    fling = spline(t, [(0, 0), (0.15, 1.0), (0.6, 1.0), (1.0, 0.0)])
    late = spline(t - 0.05, [(0, 0), (0.17, 1.0), (0.6, 1.0), (1.0, 0.0)])
    near, far = ("a", "b") if side > 0 else ("b", "a")
    out = {"lean": lean * s, "nod": nodv, "tilt": side * spline(t, [(0, 0), (0.18, -7), (0.42, 9), (0.8, 0)]),
           "twist": side * spline(t, [(0, 0), (0.12, 15), (0.42, -10), (0.8, 0)]) * s, "shrug": 0.7 * fling, "jaw": 0.75 * fling,
           "crouch": spline(t, [(0, 0), (0.12, 0.05), (0.42, 0.32), (0.8, 0.2), (1.0, 0)]), "blink": False,
           "brows": (1.5 * fling, -3.0 * fling), "staff_rot": -20.0 * fling, "staff_tilt": -12.0 * side * fling,
           f"arm_{near}": ((-20.0, 34.0, 62.0, 0.0), late), f"arm_{far}": ((34.0, 56.0, 54.0, 0.0), fling),
           f"hand_{near}": "open", f"hand_{far}": "open", "mouth": "o" if t < 0.9 else "frown"}
    out["eyes"] = "closed" if t < 0.13 or t > 0.9 else "wide"
    return out


def listen(g: Gesture) -> dict:
    """Reakce na řeč a její dozvuk. beats jsou časy přízvuků od začátku listen (vteřiny)."""
    t = g.t
    speaker = g.kw.get("target")
    e = env(t, g.length, 0.4, 0.5)
    if "nods" not in g.cache:
        nods, at, i = [], g.rr(1, 0.5, 1.1), 0
        while at < g.length - 0.6:
            nods.append([at, g.rr(i * 3 + 2, 0.42, 0.68), int(g.r(i * 3 + 3) * 4), None])
            at += g.rr(i * 3 + 4, 0.9, 1.45)
            i += 1
        if "beats" in g.kw:
            first = int(g.kw.get("first", g.r(77) * 4))      # každý posluchač začne jinou reakcí
            nods = [[t0, 0.9, (first + i) % 4, None] for i, t0 in enumerate(g.kw["beats"])]
        g.cache["nods"] = nods
    out = {"lean": 3.0 * e, "head": 3.5 * noise(t * 0.33, g.seed + 9) * e, "nod": 0.0, "brows": (0.0, 0.0),
           "tilt": 1.5 * noise(t * 0.21, g.seed + 10) * e}
    talking = getattr(speaker, "is_talking", True)
    if talking:
        g.cache["last_word"] = t
    for item in g.cache["nods"]:
        start, amp, kind, live = item
        if t < start or t > start + 0.75:
            continue
        if live is None:
            item[3] = live = "beats" in g.kw or t - g.cache.get("last_word", -2) <= 1.0
        if not live:
            continue
        x = t - start
        react = _pulse(x / 0.75, 0.42)
        if kind == 3:                             # beze slova: nadechne se do ramen, uhne očima a vrátí pohled
            out["shrug"] = 0.8 * react
            out["lean"] -= 4.0 * react
            out["gaze"] = (0.75 * (1 if g.r(78) > 0.5 else -1) * _pulse((x - 0.1) / 0.5, 0.35), -0.3 * _pulse((x - 0.1) / 0.5, 0.35))
            out["brows"] = (1.0 * react, -1.2 * react)
            continue
        out["shrug"] = 0.42 * react
        out["tilt"] += 4.5 * react * (1 if g.r(79) > 0.4 else -1)
        if kind == 1 and 0.11 < x < 0.22:
            out["eyes"] = "closed"
        if x > 0.25:
            out["mouth"] = "smile"
        if kind == 2:                             # zvednuté obočí a náklon hlavy místo kývnutí
            out["brows"] = (1.8 * _pulse(x / 0.75, 0.3), 0.0)
            out["head"] += 6.0 * _pulse(x / 0.75, 0.4)
        else:
            dip = amp * spline(x, [(0, 0), (0.08, 0.12), (0.22, -0.7), (0.38, 0.06), (0.52, -0.3 * kind), (0.7, 0)],
                               free=True)
            out["nod"] += dip
            out["lean"] += 7.0 * max(0.0, -dip)
    if speaker is not None:
        out["watch"] = (speaker, e)
    return out


def reach_grab(g: Gesture) -> float:
    """Kdy sáhnutí s údajem grab=True předmět uchopí (vteřiny od začátku gesta)."""
    return g.kw.get("attack", 0.4) + 0.14


def reach(g: Gesture) -> dict:
    """Sáhne rukou na bod ve světě a po length vteřinách ji vrátí (váha IK najede a dojede plynule).
    S údajem grab=True a rekvizitou jako cílem ji ruka uchopí a nese dál."""
    hand = g.kw.get("hand", "b")
    w = env(g.t, g.length, g.kw.get("attack", 0.4), g.kw.get("release", 0.4)) * g.s
    actor = g.actor
    if _thing(g):                                                # věc nebo Spot: dlaň vede film/touch.py, tělo se natočí za ní
        spot = _item_spot(g, reach_grab(g)) if g.kw.get("grab") else actor.point_of(g.kw["target"])
        low = g.cache.setdefault("low", actor.lowness(spot))
        eyes = {"watch": (spot, 0.8 * w)} if g.kw.get("look", True) else {}
        return {"lean": 5.0 * low * w, "twist": 5.0 * w * (-1.0 if hand == "a" else 1.0), **eyes}
    if g.kw.get("grab"):
        spot = _item_spot(g, reach_grab(g))
        target = type(spot)((spot[0], spot[1], spot[2] + 4.5 * actor.unit))
    else:
        target = actor.point_of(g.kw["target"])
    low = actor.lowness(target)                                  # nízký a vzdálený cíl: tělo se za rukou předkloní
    far = clamp(((target - actor.pos).xy.length / actor.size - 0.25) / 0.45)
    out = {f"reach_{hand}": (target, w), "lean": (7.0 * low + 24.0 * low * far) * w,
           "twist": 10.0 * far * w * (-1.0 if hand == "a" else 1.0)}     # rameno sahající ruky jde dopředu
    if "shape" in g.kw:
        out[f"hand_{hand}"] = g.kw["shape"]
    return out


def shrug(g: Gesture) -> dict:
    """Pokrčí rameny: ramena nahoru, dlaně ven, hlava ke straně."""
    hand = g.hand()[0]
    w = spline(g.t / g.length, [(0, 0), (0.08, -0.08), (0.35, 1.0), (0.6, 0.95), (1, 0)], free=True)
    c = clamp(w)
    return {"shrug": 1.0 * w * g.s, f"arm_{hand}": ((22.0, 82.0, 22.0, -25.0), c), f"wrist_{hand}": ((-25.0, 60.0), c),
            f"hand_{hand}": "open", "head": 7.0 * w, "brows": (2.0 * c, -1.0 * c), "mouth": "frown" if c > 0.4 else "neutral"}


def shift_weight(g: Gesture) -> dict:
    """Úkrok nebo couvnutí celým tělem (spouští ho akce step): nejdřív přenese váhu proti směru kroku a přikrčí se,
    pak jde trup po směru (při couvnutí záklon, ruce jdou proti pohybu), nakonec se s přetažením usadí."""
    fwd, left = g.kw.get("move", (0.0, 0.0))
    hold, travel, t = g.kw.get("hold", 0.24), g.kw.get("travel", 0.6), g.t
    far = clamp(math.hypot(fwd, left) / 0.5, 0.4, 1.3) * g.s
    df, dl = (fwd / max(1e-6, math.hypot(fwd, left)), left / max(1e-6, math.hypot(fwd, left)))
    end = hold + travel
    go = spline(t, [(0, 0), (hold * 0.75, -1.0), (hold + 0.22, 1.0), (end, 0.8), (end + 0.24, -0.3), (g.length, 0.0)])
    dip = spline(t, [(0, 0), (hold, 1.0), (hold + 0.3, 0.2), (end + 0.12, 0.7), (g.length, 0.0)])
    wary = env(t, end + 0.3, 0.15, 0.4) * (1.0 if fwd < 0 else 0.4)
    hand, other, sgn = g.hand()
    out = {"lean": 10.5 * df * go * far, "tilt": 5.0 * dl * go * far, "shove": (-1.6 * dl * min(go, 0.0) * far, 2.2 * df * min(go, 0.0) * far),
           "crouch": 0.16 * dip * far, "brows": (1.4 * wary, -0.7 * wary), "nod": -0.1 * wary * far,
           "shrug": 0.25 * wary}
    if fwd < 0:                                   # při couvnutí jdou ruce před tělo jako protiváha
        bal = clamp(go) * far * (1 - 0.8 * smoothstep(hold + 0.18, end, t))
        out[f"arm_{hand}"] = ((12.0, 25.0, 16.0, 0.0), 0.62 * bal)
        out[f"hand_{hand}"] = "open"
    return out


#: jméno → (funkce, výchozí délka v s, skupina). Gesta téže skupiny se vystřídají prolnutím, různé skupiny se sčítají.
GESTURES = {
    "talk": (talk, 2.5, "talk"), "laugh": (laugh, 2.2, "act"), "nod": (nod, 0.6, "head"), "shake": (shake, 1.1, "head"),
    "wave": (wave, 1.9, "act"), "gasp": (gasp, 1.8, "act"), "think": (think, 2.6, "act"), "bow": (bow, 1.9, "act"),
    "cheer": (cheer, 1.6, "act"), "point": (point, 1.9, "act"), "offer_hand": (offer_hand, 2.2, "act"),
    "pull_up": (pull_up, 1.7, "act"), "pick_up": (pick_up, 2.2, "act"), "cast": (cast, 1.8, "act"), "hit": (hit, 1.4, "act"),
    "fall": (fall, 1.0, "act"),
    "listen": (listen, 4.0, "listen"), "reach": (reach, 1.5, "reach"), "shrug": (shrug, 1.3, "act"),
    "put_down": (put_down, 1.9, "act"), "give": (give, 1.6, "act"), "take": (take, 1.6, "act"), "stow": (stow, 1.2, "act"),
    "shift_weight": (shift_weight, 1.4, "move"),
}
#: Gesta, která berou cíl jako první poziční argument.
TARGETED = ("point", "offer_hand", "pull_up", "pick_up", "cast", "listen", "reach", "hit", "fall", "put_down", "give", "take")
CAST_PEAK = 0.5          # podíl délky gesta cast, kdy kouzlo vyletí
PICK_GRAB = 0.95         # vteřiny od začátku pick_up (při výchozí délce 2,2 s), kdy ruka předmět uchopí
PUT_AT = 0.85            # vteřiny od začátku put_down (výchozí délka 1,9 s), kdy ruka předmět pustí
GIVE_AT = 0.75           # vteřiny od začátku give / take (výchozí délka 1,6 s), kdy předmět změní ruku
STOW_AT = 0.55           # vteřiny od začátku stow (výchozí délka 1,2 s), kdy předmět zmizí
#: Gesta s předmětem: jméno → (co se stane, kdy). Provádí je Actor._item_hook.
ITEM_HOOKS = {"pick_up": ("take", PICK_GRAB), "put_down": ("put", PUT_AT), "give": ("give", GIVE_AT), "stow": ("stow", STOW_AT)}
