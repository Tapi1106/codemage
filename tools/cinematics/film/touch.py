"""Dotyk: ruce na předmětech, dveřích a kamenech, předávání z ruky do ruky a jízda na pohyblivé podlaze.

Předmět vede, ruce se k němu přikládají. Rekvizita (Prop) má v každém okamžiku jedinou polohu a natočení ve světě a mezi
polohami (leží → nese se → podává se → leží) přechází plynule. Ruka má k předmětu Grip: kde se ho dotkne dlaň nebo špičky
prstů, kam míří prsty a kde se opře palec. Touch vede ruku k úchopu (otevřená dlaň přijede od předmětu, dosedne, prsty se
zavřou), drží ji na něm a zase ji pustí. Předmět se zvedne až ve chvíli, kdy prsty opravdu dosedly.

Zápěstí, natočení dlaně a prsty dopočítá apply() po pohybu těla; když ruka nedosáhne, tělo se za ní nakloní (assist).
"""
from __future__ import annotations

import math

from mathutils import Matrix, Quaternion, Vector

from .motion import smoother, smoothstep
from .timeline import clamp, lerp

UP = Vector((0.0, 0.0, 1.0))
#: Ruka modelu (jednotky loutky, zápěstí v počátku, prsty −Z, palec −Y, dlaň k −s·X): kůže dlaně, klouby a délky prstů.
PALM = Vector((-1.45, -0.1, -4.3))
KNUCKLE, F1, F2, PAD = 5.6, 2.7, 3.15, 0.95
T1, T2, TT = Vector((-0.6, -2.5, -1.6)), Vector((-1.5, -4.0, -4.4)), Vector((-1.7, -4.6, -6.7))
RELAX = (16.0, 22.0)                       # volně otevřené prsty při přiblížení


def basis(y: Vector, z: Vector, at=(0, 0, 0)) -> Matrix:
    """Matice z os y a z (z se zachová, y se srovná kolmo, x = y × z)."""
    z = Vector(z).normalized()
    y = Vector(y)
    y = y - z * y.dot(z)
    y = y.normalized() if y.length > 1e-6 else z.orthogonal().normalized()
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = Vector(at)
    return m


def blend(a: Matrix, b: Matrix, w: float) -> Matrix:
    m = a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix().to_4x4()
    m.translation = a.translation.lerp(b.translation, w)
    return m


def rigid(m: Matrix) -> Matrix:
    """Matice bez měřítka."""
    return Matrix.LocRotScale(m.translation, m.to_quaternion(), None)


class Grip:
    """Úchop v souřadnicích předmětu (metry).

    point    kde se ho dotýká dlaň (anchor="palm") nebo bříška prstů (anchor="tip")
    normal   kam dlaň tlačí (do předmětu) · fingers = kam míří natažené prsty
    tips     (bod, normála povrchu): kam se zavřou špičky prstů; None = prsty leží s ohnutím curl
    thumb    (bod, normála povrchu) pro palec; None = palec volně podél dlaně
    curl     (první, druhý článek) ve stupních, když tips není zadáno
    away     odkud ruka přijíždí a kam odjíždí (výchozí proti normále)
    """

    def __init__(self, point, normal, fingers, tips=None, thumb=None, curl=(6.0, 8.0), anchor="palm", away=None) -> None:
        self.point, self.normal, self.fingers = Vector(point), Vector(normal).normalized(), Vector(fingers).normalized()
        self.tips, self.thumb, self.curl, self.anchor = tips, thumb, curl, anchor
        self.away = Vector(away).normalized() if away is not None else -self.normal

    def solve(self, s: int, unit: float):
        """Ruka v souřadnicích předmětu: (matice zápěstí bez měřítka, prst1, prst2, palec1, palec2)."""
        f = self.fingers - self.normal * self.fingers.dot(self.normal)
        f = f.normalized() if f.length > 1e-5 else self.normal.orthogonal().normalized()
        x, z = self.normal * -s, -f
        turn = Matrix((x, z.cross(x), z)).transposed()
        t1, t2 = self.curl
        if self.anchor == "palm":
            local = Vector((PALM.x * s, PALM.y, PALM.z))
        else:
            tip = finger_tip(s, t1, t2)
            pad = Matrix.Rotation(math.radians(s * (t1 + t2)), 3, "Y") @ Vector((-s * PAD, 0, 0))
            local = tip + pad
        m = turn.to_4x4()
        m.translation = self.point - turn @ local * unit
        into = lambda q: turn.transposed() @ (Vector(q[0]) + Vector(q[1]).normalized() * PAD * unit - m.translation) / unit
        if self.tips is not None:
            t1, t2 = finger_ik(s, into(self.tips))
        thumb = thumb_ik(s, into(self.thumb)) if self.thumb is not None else (Quaternion(), Quaternion())
        return m, t1, t2, *thumb


def finger_tip(s: int, t1: float, t2: float) -> Vector:
    a, b = math.radians(t1), math.radians(t1 + t2)
    return Vector((s * (0.4 - math.sin(a) * F1 - math.sin(b) * F2), 0.0, -KNUCKLE - math.cos(a) * F1 - math.cos(b) * F2))


def finger_ik(s: int, q: Vector) -> tuple[float, float]:
    """Ohnutí obou článků prstů, aby bříško dosedlo na bod q (soustava ruky)."""
    x, z = -s * (q.x - 0.4 * s), -(q.z + KNUCKLE)
    d = clamp(math.hypot(x, z), abs(F2 - F1) + 0.4, F1 + F2 - 0.02)
    t2 = math.pi - math.acos(clamp((F1 * F1 + F2 * F2 - d * d) / (2 * F1 * F2), -1, 1))
    t1 = math.atan2(x, z) - math.atan2(F2 * math.sin(t2), F1 + F2 * math.cos(t2))
    return clamp(math.degrees(t1), -14.0, 96.0), clamp(math.degrees(t2), 0.0, 112.0)


def thumb_ik(s: int, q: Vector) -> tuple[Quaternion, Quaternion]:
    """Palec: natočení obou článků (absolutně v soustavě ruky), aby bříško dosedlo na bod q."""
    side = lambda v: Vector((v.x * s, v.y, v.z))
    a, r1, r2 = side(T1), side(T2 - T1), side(TT - T2)
    l1, l2 = r1.length, r2.length
    d = q - a
    far = clamp(d.length, abs(l1 - l2) + 0.3, l1 + l2 - 0.02)
    way = d.normalized() if d.length > 1e-5 else r1.normalized()
    along = (l1 * l1 + far * far - l2 * l2) / (2 * far)
    pole = Vector((0.35 * s, -1.0, -0.1))
    pole = pole - way * pole.dot(way)
    joint = a + way * along + pole.normalized() * math.sqrt(max(0.0, l1 * l1 - along * along))
    q1 = r1.rotation_difference(joint - a)
    if q1.angle > 1.45:
        q1 = Quaternion(q1.axis, 1.45)
        joint = a + q1 @ r1
    return q1, r2.rotation_difference(a + way * far - joint)


# ============================================================================================================ úchopy tvarů
def pinch(edge, inward, up, thick, s: int, deep=0.02) -> Grip:
    """Deska držená za hranu: prsty naplocho pod ní, palec nahoře. edge = bod na spodní hraně, inward = od hrany dovnitř,
    s = 1 pro ruku a, −1 pro ruku b."""
    edge, inward, up = Vector(edge), Vector(inward).normalized(), Vector(up).normalized()
    side = up.cross(inward).normalized() * (0.022 * s)
    return Grip(edge + inward * deep, up, inward, thumb=(edge + inward * (deep + 0.028) + side + up * thick, up), curl=(4.0, 5.0), away=-inward - up * 0.25)


def lip(edge, inward, up, thick) -> Grip:
    """Deska ležící na podložce: bříška prstů na boku hrany, palec nahoře, dlaň nad stolem."""
    edge, inward, up = Vector(edge), Vector(inward).normalized(), Vector(up).normalized()
    return Grip(edge + up * min(0.032, 0.62 * thick), inward * 0.94 + up * 0.34, inward * 0.34 - up * 0.94, anchor="tip", curl=(9.0, 13.0),
                thumb=(edge + inward * 0.026 + up * thick, up), away=-inward * 0.8 + up * 0.5)


def wrap(center, axis, normal, radius, long=None) -> Grip:
    """Oblá nebo hranatá drobnost v dlani: axis = podélná osa, normal = kam dlaň tlačí, radius = (podél prstů, k dlani)."""
    axis, normal, center = Vector(axis).normalized(), Vector(normal).normalized(), Vector(center)
    fingers = axis.cross(normal).normalized()
    across, deep = radius if isinstance(radius, (tuple, list)) else (radius, radius)

    def on(angle):                          # bod na obvodu: 0 = u dlaně, + ke špičkám prstů
        a = math.radians(angle)
        way = -normal * math.cos(a) + fingers * math.sin(a)
        r = 1.0 / math.sqrt((math.cos(a) / deep) ** 2 + (math.sin(a) / across) ** 2)
        return center + way * r, way
    return Grip(center - normal * deep, normal, fingers, tips=on(148.0), thumb=on(-112.0), away=-normal)


class Spot:
    """Místo, na které se dá sáhnout celou dlaní: kámen, zeď, deska, dveře. base = objekt nebo funkce → matice, se kterou
    se místo hýbe (bod a normála jsou pak v jeho souřadnicích). Použití: actor.do(t, "reach", Spot(bod, normála), hand="b")."""

    def __init__(self, point, normal, fingers=UP, base=None, curl=(5.0, 7.0), tip: bool = False) -> None:
        self.point, self.normal, self.fingers, self.base, self.curl, self.tip = Vector(point), Vector(normal), Vector(fingers), base, curl, tip

    @property
    def pose(self) -> Matrix:
        if self.base is None:
            return Matrix.Identity(4)
        return rigid(self.base() if callable(self.base) else self.base.matrix_world)

    def where(self) -> Vector:
        return self.pose @ self.point

    def grip(self, actor, which: str, name: str | None = None) -> Grip:
        return Grip(self.point, -self.normal, self.fingers, curl=self.curl, anchor="tip" if self.tip else "palm")


# ============================================================================================================ jedna ruka
def hold(actor, which: str, target, grip, now: float | None = None, arrive: float = 0.05) -> "Touch":
    """Ruka drží věc trvale (bidlo, zábradlí, kormidlo): target = cokoli s maticí pose (Spot, Prop), grip = Grip nebo funkce.
    Pustí ji vrácený Touch.let_go(čas)."""
    return Touch(actor, which, target, grip, actor.stage.time if now is None else now, arrive=arrive)


class Touch:
    """Ruka which postavy actor na věci target (cokoli s maticí pose). grip = Grip nebo funkce () → Grip."""

    def __init__(self, actor, which: str, target, grip, t0: float, arrive: float = 0.45, close: float = 0.14, gap: float = 0.06) -> None:
        self.actor, self.which, self.target, self.grip = actor, which, target, grip
        self.t0, self.arrive, self.close, self.gap = t0, max(0.02, arrive), max(0.02, close), gap * actor.size ** 0.5
        self.leave, self.off = None, 0.35
        self.old, self.t_old, self.d_old = None, 0.0, 0.01
        self.shut, self.miss, self.last = 0.0, 9.0, None
        self.prev, self.t_prev = None, -9.0
        old = actor._touch.get(which)
        if old is not None and old.weight(t0) > 0.02 and old.last is not None:      # ruka přechází z jedné věci na druhou
            self.first = (old.last[0].copy(), old.weight(t0), old.last[1:])
        else:
            self.first = None
        actor._touch[which] = self

    # ---- průběh ---------------------------------------------------------------------------------
    def regrip(self, grip, now: float, length: float = 0.4) -> None:
        """Přehmátne na jiný úchop téhož předmětu, aniž by ho pustila."""
        self.old, self.t_old, self.d_old = self._now(now), now, length
        self.grip = grip

    def let_go(self, now: float, off: float = 0.4) -> None:
        """Prsty se otevřou, dlaň se odlepí a ruka se vrátí k tělu."""
        if self.leave is None:
            self.leave, self.off = now, off

    def leaving(self, now: float) -> bool:
        return self.leave is not None and now >= self.leave

    def weight(self, now: float) -> float:
        w = smoother((now - self.t0) / (self.arrive * 0.82))
        if self.first is not None:
            w = max(w, self.first[1])
        if self.leave is not None:
            w *= 1.0 - smoother((now - self.leave - 0.09) / self.off)
        return w

    def grasp(self, now: float) -> float:
        """0 = otevřená dlaň, 1 = sevřeno."""
        c = smoothstep(0.0, self.close, now - self.t0 - self.arrive)
        return c * (1.0 - smoothstep(0.0, 0.13, now - self.leave)) if self.leave is not None else c

    def done(self, now: float) -> bool:
        return self.leave is not None and now > self.leave + 0.09 + self.off

    def held(self, now: float) -> bool:
        """Prsty jsou na předmětu a ruka tam opravdu je (do 1 cm)."""
        return self.leave is None and self.grasp(now) > 0.85 and self.miss < 0.010

    def _now(self, now: float):
        """Úchop v souřadnicích předmětu včetně přehmatu: (matice, prst1, prst2, palec1, palec2, odjezd)."""
        g = self.grip() if callable(self.grip) else self.grip
        new = (*g.solve(1 if self.which == "a" else -1, self.actor.unit), g.away)
        prev, before = self.prev, self.t_prev
        if self.old is None and callable(self.grip) and prev is not None and 0.0 < now - before < 0.2 \
                and (prev[0].translation - new[0].translation).length > 0.030:      # úchop skočil jinam (kniha se rozevřela): přehmátne plynule
            self.old, self.t_old, self.d_old = prev, before, 0.42
        self.prev, self.t_prev = new, now
        if self.old is None:
            return new
        w = smoother((now - self.t_old) / self.d_old)
        if w >= 1.0:
            self.old = None
            return new
        old = self.old
        m = blend(old[0], new[0], w)
        away = old[5].lerp(new[5], w)
        m.translation += away * (0.012 * math.sin(math.pi * w))
        return m, lerp(old[1], new[1], w), lerp(old[2], new[2], w), old[3].slerp(new[3], w), old[4].slerp(new[4], w), away

    def world(self, now: float):
        """Kde má ruka v tomto snímku být: (matice zápěstí ve světě, váha, prst1, prst2, palec1, palec2)."""
        m, f1, f2, t1, t2, away = self._now(now)
        pose, c = self.target.pose, self.grasp(now)
        x = (now - self.t0) / self.arrive
        gap = self.gap * (1.0 - smoother((x - 0.45) / 0.55))
        if self.leaving(now):
            gap = self.gap * 1.2 * smoother((now - self.leave - 0.05) / (self.off * 0.8))
        out = pose @ m
        out.translation += (pose.to_3x3() @ away) * gap
        tense = 0.0 if self.leaving(now) else 1.0
        f1, f2 = lerp(min(RELAX[0], f1 * 0.45), f1, c), lerp(min(RELAX[1], f2 * 0.45), f2, c)
        spread = Quaternion((0, 0, 1), math.radians(16.0 if self.which == "a" else -16.0) * (0.4 + 0.6 * tense))
        t1, t2 = spread.slerp(t1, c), spread.slerp(t2, c)
        w = self.weight(now)
        if self.first is not None:
            k = smoother(x / 0.9)
            if k >= 1.0:
                self.first = None
            else:
                m0, _, (g1, g2, u1, u2) = self.first
                out = blend(m0, out, k)
                f1, f2, t1, t2 = lerp(g1, f1, k), lerp(g2, f2, k), u1.slerp(t1, k), u2.slerp(t2, k)
        self.last = (out.copy(), f1, f2, t1, t2)
        return out, w, f1, f2, t1, t2


# ============================================================================================================ paže
def apply(actor, root: Matrix, chest: Matrix, solved: dict, shrug: float, squash: float, dt: float, snap: bool) -> None:
    """Přiloží ruce k předmětům: přepíše paže spočítané loutkou (solved) a připraví prsty pro sochané tělo."""
    now = actor.stage.time
    for which, touch in list(actor._touch.items()):
        if touch.done(now):
            del actor._touch[which]
            actor.fingers.pop(which, None)
    if not actor._touch:
        return
    inverse, unit = root.inverted(), actor.unit
    props = {id(t.target): t.target for t in actor._touch.values() if isinstance(t.target, Prop)}
    for prop in props.values():
        prop.carry(actor, now)
    longest = actor.arm_len[0] + actor.dims["fore_h"] - 0.35
    shoulders = {w: actor._shoulder(chest, s, shrug, squash).translation for w, s in (("a", 1), ("b", -1))}
    goals = {w: t.world(now) for w, t in actor._touch.items()}
    for prop in props.values():                                    # kdo předmět nese, přitáhne si ho na dosah obou rukou
        prop.short = 0.0
        if prop.owner is not actor or prop.fixed and not prop.laying:
            continue
        for _ in range(3):
            shift = Vector((0, 0, 0))
            for which, touch in actor._touch.items():
                if touch.target is prop and not touch.leaving(now) and goals[which][1] > 0.98:
                    d = shoulders[which] - inverse @ goals[which][0].translation
                    if d.length > longest:
                        shift += d.normalized() * (d.length - longest)
            if shift.length < 0.02:
                break
            prop.pose.translation += root.to_3x3() @ shift
            prop.short += shift.length
            goals = {w: t.world(now) for w, t in actor._touch.items()}
        prop.write()
    need = 0.0
    for which, touch in actor._touch.items():
        s = 1 if which == "a" else -1
        world, w, f1, f2, t1, t2 = goals[which]
        want = inverse @ rigid(world)
        spot = want.translation
        upper0, fore0, hand0 = solved[which]
        wrist0 = hand0.translation
        at = wrist0.lerp(spot, w)
        at.y -= 2.2 * math.sin(math.pi * w) * (0.6 if touch.leaving(now) else 1.0)      # oblouk před tělem
        shoulder = shoulders[which]
        d = at - shoulder
        far = clamp(d.length, 6.0, longest + 0.3)
        way = d.normalized() if d.length > 1e-5 else Vector((0, 0, -1))
        up_len, fore_len = actor.arm_len[0], actor.dims["fore_h"]
        along = (up_len ** 2 + far ** 2 - fore_len ** 2) / (2 * far)
        side = math.sqrt(max(0.0, up_len ** 2 - along ** 2))
        fingers = -(want.to_3x3() @ UP)
        base = way.cross(Vector((0, 0, 1)) if abs(way.z) < 0.93 else Vector((0, -1, 0))).normalized()
        other = way.cross(base)
        body = actor.dims["torso"]
        best, cost = None, 1e9
        for k in range(28):                                       # loket: zápěstí co nejméně zlomené, loket dolů a ven, ne v trupu
            a = k * math.tau / 28
            out = base * math.cos(a) + other * math.sin(a)
            elbow = shoulder + way * along + out * side
            fore = (shoulder + way * far - elbow).normalized()
            bend = math.degrees(fore.angle(fingers, 0.0))
            price = (bend / 55.0) ** 2 + max(0.0, bend - 70.0) * 0.12
            price += 0.75 * (1.0 - out.dot(Vector((s * 0.55, 0.25, -0.8)).normalized()))
            price += 0.12 * max(0.0, body[0] * 0.5 + 2.5 - s * elbow.x) * (abs(elbow.y) < body[1] * 0.5 + 3.0)
            if price < cost:
                best, cost = out, price
        elbow0 = fore0.translation - shoulder
        fk_out = elbow0 - way * elbow0.dot(way)
        fk_out = fk_out.normalized() if fk_out.length > 0.6 else best
        pole = fk_out.lerp(best, smoothstep(0.0, 0.8, w))
        pole = pole - way * pole.dot(way)
        pole = pole.normalized() if pole.length > 0.05 else best
        key = "pole_" + which
        last = actor._touch_state.get(key)
        if last is not None and not snap:                         # loket se přetáčí plynule
            last = last - way * last.dot(way)
            if last.length > 0.05:
                k = 1.0 - math.exp(-dt / 0.07)
                turn = last.normalized().rotation_difference(pole)
                pole = Quaternion(turn.axis, turn.angle * k) @ last.normalized() if turn.angle > 1e-4 else pole
        actor._touch_state[key] = pole.copy()
        elbow = shoulder + way * along + pole * side
        end = shoulder + way * far
        upper = _swing(upper0, elbow - shoulder, shoulder)
        fore = _swing(fore0, end - elbow, elbow)
        bent = fore0.to_quaternion().rotation_difference(fore.to_quaternion())
        hand = (bent @ hand0.to_quaternion()).to_matrix().to_4x4()
        hand.translation = end
        if actor.sculpt is None:
            hand = blend(hand, want, w)
            hand.translation = end
        solved[which] = (upper, fore, hand)
        actor._hand_w[which] = root @ hand
        touch.miss = (end - spot).length * unit if w > 0.98 else 9.0
        if not touch.leaving(now) and w > 0.25:
            need = max(need, (spot - shoulder).length - longest + 0.6 + getattr(touch.target, "short", 0.0))
        actor.fingers[which] = dict(turn=want.to_quaternion(), w=w, f1=f1, f2=f2, t1=t1, t2=t2)
        actor._touch_note[which] = dict(on=getattr(touch.target, "name", type(touch.target).__name__), grasp=round(touch.grasp(now), 2),
                                        w=round(w, 2), miss=round(min(touch.miss, 9.0) * 1000, 1))
    actor._touch_state["need"] = need


def _swing(old: Matrix, way: Vector, at: Vector) -> Matrix:
    """Článek paže natočí nejkratší cestou do nového směru (místní −Z)."""
    was = -(old.to_3x3() @ UP)
    turn = was.rotation_difference(way)
    m = (turn @ old.to_quaternion()).to_matrix().to_4x4()
    m.translation = at
    return m


def assist(actor, p: dict, dt: float) -> None:
    """Ruka na předmět nedosáhne: trup se za ní nakloní a kolena povolí, dokud dlaň nedosedne. Pak se zase narovná."""
    state = actor._touch_state
    need, level = state.get("need", 0.0) if actor._touch else 0.0, state.get("level", 0.0)
    rate = clamp(need * 0.55, 0.0, 3.4) if need > 0.05 else (-0.9 if need < -4.0 or not actor._touch else 0.0)
    speed = state.get("rate", 0.0) + (rate - state.get("rate", 0.0)) * (1.0 - math.exp(-dt / 0.06))
    top = 1.7 + 1.1 * max(p["sit"], p["kneel"])                    # vsedě a vkleče nepomůžou kolena, trup se ohne víc
    level = clamp(level + speed * dt, 0.0, top)
    state["rate"], state["level"] = (speed if 0.0 < level < top else 0.0), level
    if level < 1e-3 or "low" not in state:
        return
    low, side = state["low"], state["side"]
    seated = max(p["sit"], p["kneel"])
    soft = level / (1.0 + 0.25 * level)
    p["lean"] += soft * lerp(16.0, 40.0, low)
    p["crouch"] = min(1.15, p["crouch"] + soft * 0.62 * low * (1.0 - seated))
    p["twist"] += soft * 15.0 * side
    p["tilt"] += soft * 9.0 * side * low
    p["shove"] = (p["shove"][0], p["shove"][1] - 4.5 * soft)


def lean_to(actor, point, which: str) -> None:
    """Zapamatuje si, kam se tělo má za rukou naklonit (nízko/vysoko, na kterou stranu)."""
    actor._touch_state["low"] = actor.lowness(Vector(point)) ** 0.6
    actor._touch_state["side"] = (-1.0 if which == "a" else 1.0) * 0.6 + 0.4 * -actor.side_of(Vector(point))


# ============================================================================================================ předmět
class Prop:
    """Rekvizita, kterou postavy berou do rukou.

    prop = Prop(st, věc)                               # věc z film/props.py (Book, Thing) nebo objekt Blenderu ve scéně
    actor.do(t, "pick_up", prop)                       # sehne se, sevře ji (nejdřív v čase PICK_GRAB) a teprve pak zvedne
    actor.do(t, "reach", prop, hand="b", grab=True)    # totéž z místa, kde postava je (klečí, sedí)
    actor.do(t, "give", jiná_postava)                  # podá ji; chvíli ji drží oba, pak první pustí
    actor.do(t, "put_down", bod, yaw=úhel)             # položí, prsty vyklouznou až na podložce
    actor.do(t, "stow") · "drop"                       # schová za opasek · pustí na zem
    prop.mode("read" | "show" | "hug" | "hold", délka) # jak ji postava, která ji drží, nese (dá se i kdykoli změnit)

    Kniha a jiné desky se nesou u hrudi, drobnosti v ruce před tělem. Poloha ve světě je prop.pose (bez měřítka).
    """

    def __init__(self, stage, thing, floor: float | None = None, grip=None, size=None, name: str | None = None) -> None:
        self.stage, self.thing = stage, thing
        self.obj = obj = getattr(thing, "root", thing)
        self.name = name or getattr(thing, "name", obj.name)
        obj.rotation_mode = "QUATERNION" if obj.rotation_mode == "QUATERNION" else obj.rotation_mode
        self.scale = Vector(obj.scale)
        frame = thing.frame() if hasattr(thing, "frame") else Matrix.Identity(4)
        self.pose = Matrix.LocRotScale(obj.location, obj.rotation_euler.to_quaternion() if obj.rotation_mode != "QUATERNION"
                                       else obj.rotation_quaternion, None) @ frame.inverted()
        self._box = None if size is None else (Vector((0, 0, 0)), Vector(size) * 0.5)
        self.floor = self.pose.translation.z if floor is None else floor
        self.owner, self.fixed = None, True                        # kdo ji nese; fixed = drží místo ve světě
        self.style, self.tune, self.crew = None, {}, {}            # crew = které ruce kdo k předmětu dává
        self.hidden, self._size, self._vz = False, 1.0, None
        self.laying, self.short = False, 0.0                        # právě se pokládá; short = kolik ještě chybí na dosah (jednotky)
        self._goal, self._from, self._t0, self._len, self._lift = None, None, 0.0, 0.01, 0.0
        self._ticked, self._jobs, self._dip = -1.0, [], -9.0
        stage.tickers.append(self)

    # ---- rozměry ----------------------------------------------------------------------------------
    def box(self):
        """(střed, polorozměry) v souřadnicích předmětu, v metrech."""
        if hasattr(self.thing, "extent"):
            return self.thing.extent()
        if self._box is None:
            obj = self.obj
            points = [Vector(c) for c in obj.bound_box] if getattr(obj, "data", None) is not None else [Vector((-.05,) * 3), Vector((.05,) * 3)]
            lo = Vector([min(p[k] for p in points) * self.scale[k] for k in range(3)])
            hi = Vector([max(p[k] for p in points) * self.scale[k] for k in range(3)])
            self._box = ((lo + hi) * 0.5, (hi - lo) * 0.5)
        return self._box

    @property
    def slab(self) -> bool:
        """Deska (kniha, tác): nese se u hrudi a bere za hrany. Jinak drobnost do dlaně."""
        half = sorted(self.box()[1])
        return half[1] > 0.055

    @property
    def pos(self) -> Vector:
        return self.where()

    @property
    def holder(self):
        if self.owner is None:
            return None
        hand = next((w for w, t in self.owner._touch.items() if t.target is self), None)
        return (self.owner, hand or "b")

    def where(self) -> Vector:
        """Střed předmětu ve světě."""
        return self.pose @ self.box()[0]

    # ---- úchopy -----------------------------------------------------------------------------------
    def hands(self, actor, asked=None) -> tuple:
        """Které ruce předmět vezmou: desku obě volné, jinak jedna (asked má přednost)."""
        if asked in ("both", "ab"):
            return ("a", "b")
        busy = {actor.staff_hand} | {w for w, p in actor._held.items() if p is not self}
        free = [w for w in ("b", "a") if w not in busy]
        if self.slab and len(free) == 2 and not self.tune.get("one"):
            return ("b", "a")
        if asked in free:
            return (asked,)
        return (free[0],) if free else ("b",)

    def local(self, actor, which: str, vector) -> Vector:
        """Směr ze soustavy těla postavy (x k ruce a, −y vpřed, z nahoru) do soustavy předmětu."""
        a = math.radians(actor.yaw) + math.pi / 2
        world = Matrix.Rotation(a, 3, "Z") @ Vector(vector)
        return self.pose.to_3x3().transposed() @ world

    def grip(self, actor, which: str, name: str | None = None):
        """Úchop podle toho, co se s předmětem děje: rest (leží), hug, hold, show, read, offer, accept."""
        special = getattr(self.thing, "grip", None)
        if special is not None:
            found = special(self, actor, which, name)
            if found is not None:
                return found
        center, half = self.box()
        if not self.slab:
            axis = max(range(3), key=lambda k: half[k])
            long = Vector([float(k == axis) for k in range(3)])
            key = ("wrap", id(actor), which)
            stored = self.tune.get(key)
            if stored is None or name == "rest":
                normal = self.local(actor, which, (0, 0, -1)) if name == "rest" else self.local(actor, which, (0.35 if which == "b" else -0.35, 0, 1))
                normal = normal - long * normal.dot(long)
                normal = normal.normalized() if normal.length > 0.2 else long.orthogonal().normalized()
                ahead = self.local(actor, which, (0, -1, 0))
                stored = self.tune[key] = (long if long.cross(normal).dot(ahead) > 0 else -long, normal)
            long, normal = stored
            fingers = long.cross(normal)
            reach = lambda v: 1.0 / max(1e-6, max(abs(v[k]) / half[k] for k in range(3)))
            r = (min(reach(fingers), 0.05), min(reach(normal), 0.05))
            # delší drobnost drží za spodní konec: víc než půlka vyčnívá nad palec (palec je na straně s·long), ať je vidět
            low = max(0.0, half[axis] - 0.034) * 0.85
            return wrap(center - long * low * (1 if which == "a" else -1), long, normal, r)
        s = 1 if which == "a" else -1
        side = self.local(actor, which, (s, 0, 0))
        X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
        two = len(self.crew.get(id(actor)) or self.hands(actor)) == 2
        if name == "hug":                                          # dlaň naplocho na vnější desce, prsty šikmo vzhůru
            u = clamp(side.dot(X) * 9, -1, 1)
            if two and which == "b":                               # druhá ruka knihu podpírá zespodu, znak na deskách zůstane vidět
                return pinch(center + Vector((u * half.x * 0.35, -half.y, -half.z)), Y - X * u * 0.3, Z, 2 * half.z, s, deep=0.03)
            point = center + Vector((u * half.x * (0.62 if two else 0.12), -half.y * (0.30 if two else 0.22), half.z))
            return Grip(point, -Z, -X * u * 0.86 + Y * 0.5, curl=(5, 9), away=Z)
        if name in ("offer", "accept"):                            # dárce drží horní okraj (+y), příjemce spodní
            e = 1 if name == "offer" else -1
            u = clamp(side.dot(X) * 9, -1, 1) if two else 0.12 * s
            edge = center + Vector((u * half.x * 0.62, e * half.y, -half.z))
            return pinch(edge, -Y * e - X * u * 0.22, Z, 2 * half.z, s)
        if name in ("rest", "lift", "land"):                       # leží: hrana blíž k ruce, bříška prstů pod přesahem
            up = Z if self.pose.to_3x3().col[2].z > 0 else -Z
            flat = [(X, half.x, half.y), (-X, half.x, half.y), (Y, half.y, half.x), (-Y, half.y, half.x)]
            to = side if two else (self.local(actor, which, (0.55 * s, 0.85, 0)))
            way, reach_, _ = max(flat, key=lambda f: f[0].dot(to))
            return lip(center + way * reach_ - up * half.z, -way, up, 2 * half.z)
        # read a ostatní: zespodu za boční okraj
        u = clamp(side.dot(X) * 9, -1, 1)
        return pinch(center + Vector((u * half.x, -half.y * 0.25, -half.z)), -X * u * 0.75 + Y * 0.65, Z, 2 * half.z, s)

    # ---- polohy u těla ------------------------------------------------------------------------------
    def carry_pose(self, actor, style: str) -> Matrix:
        """Kde předmět je, když ho postava nese způsobem style (svět)."""
        u, dims = actor.unit, actor.dims
        chest = actor._chest_w
        head = actor._head_w @ Vector((0, 0, dims["head"][2] * 0.45))
        mid = chest @ Vector((0, 0, actor.chest_h * 0.5))
        up = (UP * 0.6 + (chest.to_3x3() @ UP).normalized() * 0.4).normalized()
        yaw = Matrix.Rotation(math.radians(actor.yaw) + math.pi / 2, 3, "Z")
        turn = (chest.to_3x3() @ Vector((0, -1, 0))).normalized()
        ahead = yaw @ Vector((0, -1, 0))
        ahead = Vector((ahead.x + 0.6 * turn.x, ahead.y + 0.6 * turn.y, 0)).normalized()
        left = UP.cross(ahead)
        center, half = self.box()
        depth = dims["torso"][1] * 0.5 * u
        tune = self.tune
        if self.slab:
            if style == "read":                                    # otevřená před hrudí, nakloněná k očím
                tip = math.radians(tune.get("tilt", 38.0))
                z = (up * math.cos(tip) - ahead * math.sin(tip)).normalized()
                y = (ahead * math.cos(tip) + up * math.sin(tip)).normalized()
                at = mid + ahead * (depth + tune.get("far", 0.125) * actor.size + 0.4 * half.y) + up * (tune.get("high", -0.02) * actor.size)
                m = basis(y, z, at)
            elif style == "show":                                  # deska čelem ven, před hrudí
                m = basis(up, ahead, mid + ahead * (depth + 0.17 * actor.size) + up * 0.05 * actor.size)
            else:                                                  # hug: přitisknutá k hrudi, znak ven
                z = (ahead + up * 0.10).normalized()
                bulge = 1.6 * u
                m = basis(up, z, mid + ahead * (depth + half.z + bulge) - up * (0.5 * u) + left * tune.get("side", 0.0))
            m.translation = m @ -center
            return m
        # Drobnost: řídí se rukou. Zápěstí má polohu a natočení, předmět sedí v úchopu.
        hand = next((w for w, t in actor._touch.items() if t.target is self), "b")
        s = 1 if hand == "a" else -1
        now = self.stage.time
        if style == "show":
            face = head + ahead * (0.31 * actor.size) + left * (s * 0.165 * actor.size) - up * (0.115 * actor.size)
            normal = (-left * s * 0.86 - ahead * 0.40 + up * 0.12).normalized()      # palec nahoře, volný konec věci ční nad pěst
            fingers = (ahead * 0.86 - left * s * 0.42 + up * 0.10).normalized()
            spin = tune.get("spin", 0.0)
            roll = Quaternion(up, spin)
            normal, fingers, point = roll @ normal, roll @ fingers, face
        elif style == "belt":
            point = actor.body_point(s * 9.5, -14.5, dims["hips"] + 5.0)
            normal, fingers = (-ahead * 0.9 - left * s * 0.2).normalized(), (-up * 0.55 - left * s * 0.8).normalized()
        elif style == "inside":
            point = actor.body_point(s * 8.0, -4.0, dims["hips"] - 1.0)
            normal, fingers = (-ahead * 0.9 - left * s * 0.2).normalized(), (-up * 0.55 - left * s * 0.8).normalized()
        elif style == "offer":
            point = self.tune["meet"]
            normal, fingers = (up * 0.9 + ahead * 0.1).normalized(), (ahead * 0.95 - left * s * 0.1).normalized()
        else:                                                      # hold: před tělem ve výši pasu
            point = mid + ahead * (depth + 0.15 * actor.size) + left * (s * 0.15 * actor.size) - up * (0.115 * actor.size)
            normal, fingers = (up * 0.62 - left * s * 0.7).normalized(), (ahead * 0.85 - left * s * 0.35 + up * 0.12).normalized()
        g = self.grip(actor, hand)
        f = g.fingers - g.normal * g.fingers.dot(g.normal)
        here = basis(f, g.normal)
        there = basis(fingers, normal)
        m = (there.to_3x3() @ here.to_3x3().transposed()).to_4x4()
        m.translation = point - m.to_3x3() @ center
        return m

    # ---- pohyb --------------------------------------------------------------------------------------
    def go(self, goal, length: float, lift: float = 0.0, fixed: bool = False) -> None:
        """Přejde plynule do polohy goal (matice, nebo funkce → matice). Nikdy neskočí: odchylka od cíle se rozplyne."""
        self._goal, self._from = goal, self.pose.copy()
        self._t0, self._len, self._lift, self.fixed = self.stage.time, max(0.02, length), lift, fixed
        target = goal() if callable(goal) else goal
        turn = self._from.to_quaternion() @ target.to_quaternion().inverted()
        if turn.w < 0:
            turn.negate()
        self._from = (self._from.translation - target.translation, turn)

    def at(self, when: float, what) -> None:
        """Naplánuje krok (funkci) na čas when."""
        self._jobs.append((when, what))
        self._jobs.sort(key=lambda j: j[0])

    def carry(self, actor, now: float) -> None:
        """Poloha v tomto snímku. Volá ji postava, která předmět drží, jakmile zná polohu hrudi."""
        if self._ticked == now or (self.owner is not None and self.owner is not actor):
            return
        self._ticked = now
        self._step(now)

    def _step(self, now: float) -> None:
        while self._jobs and self._jobs[0][0] <= now + 1e-6:
            self._jobs.pop(0)[1]()
        if self._goal is not None:
            goal = self._goal() if callable(self._goal) else self._goal
            x = (now - self._t0) / self._len
            w = clamp(smoother(x))
            if self.stage.is_cut and x > 0.35:
                w = 1.0
            shift, turn = self._from
            m = (Quaternion().slerp(turn, 1.0 - w) @ goal.to_quaternion()).to_matrix().to_4x4()
            m.translation = goal.translation + shift * (1.0 - w) + UP * (self._lift * math.sin(math.pi * clamp(x)) ** 2)
            d = now - self._dip
            if 0.0 < d < 0.7:                                      # váha předmětu: po převzetí ruce kousek klesnou
                m.translation.z -= 0.022 * math.sin(math.pi * clamp(d / 0.7)) ** 2
            self.pose = m
            if x >= 1.0 and not callable(self._goal) and self.owner is None:
                self._goal = None
        elif self._vz is not None:                                 # volný pád na zem
            dt = self.stage.dt
            self._vz -= 9.8 * dt
            q = self.pose.to_quaternion()
            up = q @ UP
            flat = up.rotation_difference(UP if up.z > 0 else -UP) @ q
            self.pose = Matrix.LocRotScale(self.pose.translation + UP * self._vz * dt, q.slerp(flat, min(1.0, dt / 0.12)), None)
            center, half = self.box()
            low = (self.pose @ center).z - (half.z if self.slab else min(half))
            if low <= self.floor:
                self.pose = Matrix.LocRotScale(self.pose.translation + UP * (self.floor - low), flat, None)
                self._vz = None
                self.stage.emit("body", pos=tuple(self.where()), strength=0.25, action="land")
        self.write()

    def write(self) -> None:
        """Zapíše polohu do objektu Blenderu."""
        self._size += ((0.0 if self.hidden else 1.0) - self._size) * (1.0 if self.stage.is_cut or self.hidden else min(1.0, self.stage.dt / 0.09))
        frame = self.thing.frame() if hasattr(self.thing, "frame") else Matrix.Identity(4)
        if hasattr(self.thing, "show"):
            self.thing.show(self._size > 0.03)
        else:
            self.obj.hide_render = self._size < 0.03
        self.obj.matrix_world = self.pose @ frame @ Matrix.Diagonal((*(self.scale * max(0.001, self._size)), 1.0))

    def tick(self, stage) -> None:
        if self._ticked != stage.time:
            self._ticked = stage.time
            self._step(stage.time)

    # ---- děje -----------------------------------------------------------------------------------------
    def _hold(self, actor, which: str) -> None:
        actor._held[which] = self

    def _free(self, actor) -> None:
        for which in [w for w, p in actor._held.items() if p is self]:
            del actor._held[which]

    def pick(self, actor, now: float, contact: float, hand=None, style=None, length: float = 0.75) -> None:
        """Začne sahat; contact = vteřin do sevření. Zvedne se, až prsty opravdu dosednou."""
        hands = self.crew[id(actor)] = self.hands(actor, hand)
        self.style = style or self.tune.get("style") or ("hug" if self.slab else "hold")
        arrive = max(0.12, contact - 0.14)
        for which in hands:
            self.tune.pop(("wrap", id(actor), which), None)
            grip = self.grip(actor, which, "rest")
            lean_to(actor, self.pose @ grip.point, hands[0])
            Touch(actor, which, self, grip, now, arrive=arrive)
        if len(hands) == 2:
            actor._touch_state["side"] = 0.0
        self.tune["late"] = now + contact + 0.8

        def try_lift():
            t = self.stage.time
            ready = all(actor._touch.get(w) is not None and actor._touch[w].held(t) for w in hands)
            if not ready and t < self.tune["late"]:
                self.at(t + 0.5 * self.stage.dt, try_lift)
                return
            if not ready:
                self.stage.note("touch_miss", self.name, {"t": round(t, 3), "actor": actor.tag})
            self._own(actor, hands)
            self.stage.emit("cloth", pos=tuple(self.where()), strength=0.25, actor=actor.tag, length=0.3)
            self._settle(actor, hands, length, 0.02)
        self.at(now + contact, try_lift)

    def _own(self, actor, hands) -> None:
        if self.owner is not None and self.owner is not actor:
            self._free(self.owner)
        self.owner, self.hidden, self._vz = actor, False, None
        for which in hands:
            self._hold(actor, which)
        self._dip = self.stage.time

    def _settle(self, actor, hands, length: float, lift: float = 0.0) -> None:
        """Z rukou do nošení: předmět jde k tělu a ruce si ho cestou přehmátnou."""
        self.go(lambda: self.carry_pose(actor, self.style), length, lift)
        if self.slab:
            def change():
                for which in hands:
                    touch = actor._touch.get(which)
                    if touch is not None and touch.target is self and touch.leave is None:
                        touch.regrip(lambda w=which: self.grip(actor, w, self.style), self.stage.time, max(0.3, length * 0.75))
            self.at(self.stage.time + length * 0.18, change)

    def mode(self, style: str, length: float = 0.6, **tune) -> None:
        """Změní, jak postava předmět nese: "hug" u hrudi, "read" otevřená před očima, "show" ukázaná, "hold" v ruce."""
        self.tune.update(tune)
        if self.owner is None:
            self.style = style
            return
        if style == self.style:
            return
        self.style = style
        self._settle(self.owner, [w for w, t in self.owner._touch.items() if t.target is self and t.leave is None], length)

    def take(self, actor, hand: str = "b") -> None:
        """Okamžité převzetí bez gesta: postava předmět drží už od tohoto snímku (začátek záběru)."""
        hands = self.crew[id(actor)] = self.hands(actor, hand)
        self.style = self.tune.get("style") or ("hug" if self.slab else "hold")
        for which in hands:
            self.tune.pop(("wrap", id(actor), which), None)
            Touch(actor, which, self, lambda w=which: self.grip(actor, w, self.style), self.stage.time - 0.2, arrive=0.02, close=0.02)
        self._own(actor, hands)
        self.pose = self.carry_pose(actor, self.style)
        self.go(lambda: self.carry_pose(actor, self.style), 0.02)

    def lay(self, actor, now: float, spot, contact: float, yaw: float | None = None) -> None:
        """Položí předmět na bod spot (podložka) za contact vteřin a pustí ho."""
        center, half = self.box()
        a = math.radians(actor.yaw if yaw is None else yaw)
        ahead = Vector((math.cos(a), math.sin(a), 0))
        if self.slab:
            goal = basis(ahead, UP)
            low = half.z
        else:                                                      # drobnost leží na boku: podélná osa vodorovně
            k = max(range(3), key=lambda i: half[i])
            thin = min((i for i in range(3) if i != k), key=lambda i: half[i])
            up = Vector([float(i == thin) for i in range(3)])
            if (self.pose.to_3x3() @ up).z < 0:
                up = -up
            long = self.pose.to_3x3() @ Vector([float(i == k) for i in range(3)])
            long = Vector((long.x, long.y, 0))
            long = long.normalized() if long.length > 0.15 else ahead
            here = basis(Vector([float(i == k) for i in range(3)]), up)
            goal = (basis(long, UP).to_3x3() @ here.to_3x3().transposed()).to_4x4()
            low = half[thin]
        spot = Vector(spot)
        goal.translation = spot + UP * low - goal.to_3x3() @ center
        hands = [w for w, t in actor._touch.items() if t.target is self and t.leave is None]
        lean_to(actor, spot + UP * 0.05, hands[0] if hands else "b")
        if len(hands) == 2:
            actor._touch_state["side"] = 0.0
        above = goal.copy()
        above.translation += UP * 0.055
        self.go(above, contact * 0.86, 0.02, fixed=True)
        self.laying = True                                         # ruce ho nepustí, ani když na místo ještě nedosáhnou: trup se dokloní
        if self.slab:
            def turn_hands():
                keep, self.pose = self.pose, goal                  # hranu vybírá podle toho, jak bude kniha ležet
                grips = {w: self.grip(actor, w, "land") for w in hands}
                self.pose = keep
                for w, g in grips.items():
                    if w in actor._touch:
                        actor._touch[w].regrip(g, self.stage.time, contact * 0.5)
            self.at(now + contact * 0.22, turn_hands)
        self.at(now + contact * 0.86, lambda: self.go(goal, contact * 0.14 + 0.05, 0.0, fixed=True))

        def leave():
            t = self.stage.time
            if self.short * actor.unit > 0.006 and t < now + contact + 0.9:
                self.at(t + 0.5 * self.stage.dt, leave)
                return
            self.floor, self.laying = spot.z, False
            if self.short > 0.0:
                self.go(goal, 0.12, 0.0, fixed=True)
            self.stage.emit("wood", pos=tuple(spot), strength=0.45 if self.slab else 0.25, action="knock")
            for w in hands:
                if w in actor._touch:
                    actor._touch[w].let_go(t + 0.05, 0.45)
            self._free(actor)
            self.owner = None
            actor._touch_state["need"] = 0.0
        self.at(now + contact + 0.06, leave)

    def release(self, at=None, yaw: float | None = None) -> None:
        """Pustí předmět: s bodem ho položí tam, bez bodu spadne na zem pod rukou."""
        actor, now = self.owner, self.stage.time
        if at is not None and actor is not None:
            self.lay(actor, now, at, 0.4, yaw)
            return
        if actor is not None:
            for t in actor._touch.values():
                if t.target is self:
                    t.let_go(now, 0.4)
            self._free(actor)
        self.owner, self._goal, self._vz, self.fixed, self.laying = None, None, 0.0, True, False
        self._jobs.clear()

    def hand_over(self, giver, other, now: float, contact: float, together: float, hand=None) -> None:
        """Předání: předmět dojede doprostřed, druhý ho uchopí za protější okraj, chvíli ho drží oba, pak první pustí."""
        mine = [w for w, t in giver._touch.items() if t.target is self and t.leave is None]
        his = self.crew[id(other)] = self.hands(other, hand)
        center, half = self.box()
        a, b = giver.chest_world(), other.chest_world()
        line = Vector((b.x - a.x, b.y - a.y, 0))
        away, line = line.length, line.normalized() if line.length > 1e-4 else Vector((1, 0, 0))
        reach = sum(giver.arm_len) * giver.unit, sum(other.arm_len) * other.unit
        k = clamp(reach[0] / (reach[0] + reach[1]), 0.35, 0.65)
        meet = a + line * (away * k)
        meet.z = lerp(a.z, b.z, 0.5) - 0.05 * min(giver.size, other.size)
        self.tune["meet"] = meet
        if self.slab:
            z = (UP * 0.93 + line * 0.36).normalized()             # znak se nakloní k příjemci, hlava knihy k dárci
            goal = basis(-line, z)
            goal.translation = meet - goal.to_3x3() @ center
        else:
            goal = self.carry_pose(giver, "offer")
        self.go(goal, contact * 0.72, 0.015, fixed=True)
        if self.slab:
            for w in mine:
                giver._touch[w].regrip(lambda w=w: self.grip(giver, w, "offer"), now, contact * 0.6)
        for person, w in ((giver, mine[0] if mine else "b"), (other, his[0])):
            person._touch_state["low"] = clamp((person.chest_world().z - meet.z) / (0.5 * person.size)) ** 0.7
            person._touch_state["side"] = 0.0

        def accept():
            for w in his:
                self.tune.pop(("wrap", id(other), w), None)
                if self.slab:
                    Touch(other, w, self, lambda w=w: self.grip(other, w, "accept"), self.stage.time, arrive=contact * 0.6 - 0.12)
                else:
                    g = giver_free_grip(self, giver, other, w)
                    Touch(other, w, self, g, self.stage.time, arrive=contact * 0.6 - 0.12)
        self.at(now + contact * 0.4, accept)

        def let():
            t = self.stage.time
            ready = all(w in other._touch and other._touch[w].held(t) for w in his)
            if not ready and t < now + contact + together + 0.6:
                self.at(t + 0.5 * self.stage.dt, let)
                return
            for w in mine:
                if w in giver._touch and giver._touch[w].target is self:
                    giver._touch[w].let_go(t, 0.5)
            self._free(giver)
            self.style = self.tune.get("style") or ("hug" if self.slab else "hold")
            self._own(other, his)
            self.stage.emit("cloth", pos=tuple(self.where()), strength=0.3, actor=other.tag, length=0.4)
            self.at(t + 0.55, lambda: self._settle(other, his, 1.3))     # věc si nejdřív prohlédne v natažených rukou, pak ji klidně přitáhne
        self.at(now + contact + together, let)

    def stow(self, now: float | None = None, contact: float = 0.5) -> None:
        """Schová předmět za opasek: ruka ho donese k přezce, zasune dolů za látku a teprve pak zmizí."""
        actor = self.owner
        if actor is None:
            self.hidden = True
            return
        now = self.stage.time if now is None else now
        hands = [w for w, t in actor._touch.items() if t.target is self and t.leave is None]
        self.go(lambda: self.carry_pose(actor, "belt"), contact * 0.8, 0.0)

        def slip():
            self.go(lambda: self.carry_pose(actor, "inside"), 0.26, 0.0)
            for w in hands:
                if w in actor._touch:
                    actor._touch[w].let_go(self.stage.time + 0.10, 0.4)
            self.stage.emit("cloth", pos=tuple(self.where()), strength=0.4, actor=actor.tag)

        def vanish():
            self._free(actor)
            self.owner, self.hidden, self._goal = None, True, None
        self.at(now + contact * 0.86, slip)
        self.at(now + contact * 0.86 + 0.27, vanish)


def giver_free_grip(prop: Prop, giver, other, which: str) -> Grip:
    """Drobnost z ruky do ruky: příjemce ji bere z opačné strany než dárce (shora), za volný konec."""
    center, half = prop.box()
    mine = next((t for t in giver._touch.values() if t.target is prop), None)
    g = mine.grip() if mine is not None and callable(mine.grip) else (mine.grip if mine is not None else prop.grip(giver, "b"))
    axis = max(range(3), key=lambda k: half[k])
    long = Vector([float(k == axis) for k in range(3)])
    normal = -g.normal
    ahead = prop.local(other, which, (0, -1, 0))
    long = long if long.cross(normal).dot(ahead) > 0 else -long
    end = center + long * half[axis] * 0.35 * (1 if long.dot(prop.local(other, which, (0, -1, 0))) < 0 else -1)
    r = min(0.05, sorted(half)[0]), min(0.05, sorted(half)[1])
    prop.tune[("wrap", id(other), which)] = (long, normal)
    return wrap(end, long, normal, r)


# ============================================================================================================ gesta
def hook(actor, g, start: float, items: dict, defaults: dict) -> None:
    """Napojí gesto na předmět: volá se každý snímek, co gesto běží, ale děj spustí jen jednou."""
    if g.cache.get("hooked"):
        return
    now, k = actor.stage.time, g.length / defaults.get(g.name, g.length)
    target = g.kw.get("target")
    if g.name in ("pick_up", "reach"):
        if isinstance(target, Prop) and (g.name == "pick_up" or g.kw.get("grab")):
            contact = items["pick_up"] * k if g.name == "pick_up" else items["reach"](g)
            begin = 0.28 * k if g.name == "pick_up" else 0.0
            if g.t < begin:
                return
            target.pick(actor, now, max(0.2, contact - g.t), g.kw.get("hand"), g.kw.get("style"))
            g.cache["hooked"] = True
        elif g.name == "reach" and hasattr(target, "grip"):        # dlaň na dveřích, na kameni, na předmětu
            which = g.kw.get("hand", "b")
            grip = lambda: target.grip(actor, which, g.kw.get("grip"))
            old = actor._touch.get(which)
            if isinstance(target, Prop) and target.owner is actor and old is not None and old.target is target:
                # druhá ruka jen přehmátne (otočí list, ukáže na znak) a vrátí se, odkud vyšla
                back = old.grip
                old.regrip(grip, now, g.kw.get("attack", 0.5))
                target.at(now + g.length - g.kw.get("release", 0.45), lambda: old.regrip(back, actor.stage.time, g.kw.get("release", 0.45)))
                g.cache["hooked"] = True
                return
            lean_to(actor, target.pose @ grip().point, which)
            touch = Touch(actor, which, target, grip, now, arrive=g.kw.get("attack", 0.5), close=0.1, gap=g.kw.get("gap", 0.05))
            touch.let_go(now + g.length - g.kw.get("release", 0.45), g.kw.get("release", 0.45))
            g.cache["hooked"] = True
        return
    held = next((p for p in actor._held.values()), None)
    if held is None or g.name not in ("put_down", "give", "stow"):
        return
    g.cache["hooked"] = True
    if g.name == "put_down":
        spot = actor.point_of(target) if target is not None else actor.front_point(0.34, 0.0)
        held.lay(actor, now, spot, max(0.3, items["put_down"] * k - g.t), g.kw.get("yaw"))
    elif g.name == "give":
        contact = max(0.4, items["give"] * k - g.t)
        held.hand_over(actor, target, now, contact, max(0.36, 0.4 * k), g.kw.get("to"))
    else:
        held.stow(now, max(0.25, items["stow"] * k - g.t))


# ============================================================================================================ jízda
class Ride:
    """Postava stojí na něčem, co se hýbe (loďka, most, plošina): nese ji to i s chodidly a tělo vyrovnává náklon."""

    def __init__(self, actor, obj, balance: float = 1.0) -> None:
        self.obj, self.balance = obj, balance
        self.last = self._matrix()
        self.speed, self.tip, self.wob = Vector((0, 0, 0)), [0.0, 0.0], [[0.0, 0.0], [0.0, 0.0]]

    def _matrix(self) -> Matrix:
        obj = getattr(self.obj, "root", self.obj)
        return rigid(self.obj() if callable(self.obj) else obj.matrix_world)

    def step(self, actor, dt: float, cut: bool) -> None:
        m = self._matrix()
        move = m @ self.last.inverted()
        self.last = m
        turn = math.degrees(move.to_euler().z)
        before = actor.pos.copy()
        actor.pos = move @ actor.pos
        speed = (actor.pos - before) / dt
        actor._offset = move.to_3x3() @ actor._offset
        if actor._here is not None:
            actor._here = move @ actor._here
        if actor._head_last is not None:
            actor._head_last = move @ actor._head_last
        actor._world = {name: move @ point for name, point in actor._world.items()}
        staff = actor._staff
        for part in (staff, staff["swing"] if isinstance(staff["swing"], dict) else {}):
            for name, value in part.items():
                if isinstance(value, Vector) and len(value) == 3 and name not in ("v", "clear"):
                    part[name] = move @ value
        for foot in actor.feet.values():                          # chodidla stojí na palubě, ne ve světě
            for name in ("pos", "from_pos", "goal", "raw"):
                value = getattr(foot, name)
                if value is not None:
                    at = move @ Vector((value.x, value.y, actor.pos.z))
                    setattr(foot, name, Vector((at.x, at.y)))
            foot.yaw += turn
            foot.from_yaw += turn
        actor.yaw += turn
        actor.facing += turn
        actor._facing_last += turn
        if actor._head_base is not None:
            actor._head_base += turn
        drive = actor._drive
        if drive is not None:                                     # cíl chůze po palubě jede s ní
            drive["points"] = [move @ p for p in drive["points"]]
            d = move.to_3x3() @ Vector((*drive["dir"], 0))
            drive["dir"] = Vector((d.x, d.y))
        push = (speed - self.speed) / dt if not cut else Vector((0, 0, 0))
        self.speed = speed
        a = math.radians(actor.yaw)
        fwd, left = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        deck = m.to_3x3() @ UP
        for k, (way, limit) in enumerate(((fwd, 11.0), (left, 9.0))):       # tělo zůstává svisle a proti zrychlení se nakloní
            goal = clamp(push.dot(way) * 3.2 - math.degrees(math.asin(clamp(deck.dot(way), -1, 1))) * 0.7, -limit, limit) * self.balance
            v = self.wob[k]
            if cut:
                v[0], v[1] = goal * 0.3, 0.0
            v[1] += ((goal - v[0]) * 26.0 - v[1] * 5.2) * dt
            v[0] += v[1] * dt
        self.tip = [self.wob[0][0], self.wob[1][0]]

    def balance_pose(self, p: dict) -> None:
        """Přičte k póze vyrovnávání: trup proti náklonu, kolena povolená."""
        lean, tilt = self.tip
        p["lean"] += lean
        p["tilt"] += tilt
        p["shove"] = (p["shove"][0] - tilt * 0.12, p["shove"][1] + lean * 0.10)
        p["crouch"] = min(1.1, p["crouch"] + 0.05 + 0.012 * min(12.0, abs(lean) + abs(tilt)))


__all__ = ["Grip", "Prop", "Ride", "Spot", "Touch", "apply", "assist", "hold", "hook", "lip", "pinch", "wrap"]
