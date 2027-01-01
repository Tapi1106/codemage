"""Lidé při práci: malé výjevy, kterými žije vesnice i město (nosič s bednou, metařka, čtenář, hovor, děti při hře).

Každý výjev se naplánuje jednou v build() a hraje jen ve svém okně (od–do), jinak jsou postavy skryté a nic nestojí:

  crowd = Crowd(st)
  crowd.add("town_porter", 58, 66, (88.7, 650.0), 90, seed=3).carry("crate").walk(58, [(88.7, 662)])
  frame(): crowd.update(t)

Souřadnice jsou filmové (x, y), výšku země si výjev zjistí z mapy světa.
"""
from __future__ import annotations

import math

import bpy
from mathutils import Matrix, Vector

from film.puppet import Actor
from scenes import _krajina as kraj

V = Vector
#: Ruce kolem bedny nebo sudu před tělem a na násadě koštěte.
CARRY = {"arm_a": (52, 48, 6), "arm_b": (52, 48, 6), "lean": -4.0}
READ = {"arm_a": (44, 72, 4), "arm_b": (44, 72, 4), "nod": -0.4}
CHILDREN = [("child", 1.0), ("town_maid", 0.68), ("town_sailor", 0.7), ("town_woman", 0.64)]
SWEEP = {"arm_a": (62, 74, 4), "arm_b": (34, 18, 2), "lean": 11.0, "nod": -0.45}


class Person:
    """Jedna postava výjevu; metody plánují její děj a vracejí ji zpátky, takže se dají řetězit."""

    def __init__(self, crowd: "Crowd", name: str, start: float, end: float, at, facing: float, seed: int, scale: float) -> None:
        self.crowd, self.start, self.end = crowd, start, end
        self.actor = actor = Actor(crowd.st, name, seed=seed) if scale == 1.0 else Actor(crowd.st, name, seed=seed, scale=scale)
        self.at, self.held = kraj.spot(*at), None
        actor.do(start, "place", tuple(self.at), facing)
        if name.startswith("town_") or name.startswith("vendor_") or name == "child":
            actor.do(start, "pose", staff=None)

    def do(self, t: float, kind: str, *args, **kw) -> "Person":
        args = tuple(a.actor if isinstance(a, Person) else a for a in args)
        self.actor.do(t, kind, *args, **kw)
        return self

    def walk(self, t: float, points, speed: float = 0.95, run: bool = False, then=None) -> "Person":
        """Projde (proběhne) body (x, y) po zemi."""
        points = [tuple(kraj.spot(*p[:2])) for p in points]
        extra = {} if then is None else {"then": then}
        self.actor.do(t, "run_to" if run else "walk_to", points if len(points) > 1 else points[0], speed=speed, **extra)
        return self

    def carry(self, model: str = "crate", scale: float = 0.44, turn: float = 0.0) -> "Person":
        """Nese věc ze hry v náručí."""
        self.actor.do(self.start, "pose", staff=None, **CARRY)
        self.held = Load(self.crowd.st, self.actor, model, scale, turn)
        return self

    def sweep(self) -> "Person":
        """Zametá: koště v obou rukou a pravidelné tahy."""
        self.actor.do(self.start, "pose", staff=None, **SWEEP)
        self.held = Broom(self.crowd.st, self.actor)
        self.crowd.sweepers.append(self)
        return self

    def read(self, cover: str = "wine") -> "Person":
        """Čte otevřenou knihu, kterou drží před sebou."""
        self.actor.do(self.start, "pose", staff=None, **READ)
        self.held = Pages(self.crowd.st, self.actor, cover)
        return self

    def update(self, t: float) -> None:
        shown = self.start <= t < self.end
        self.actor.visible = shown
        if self.held is not None:
            self.held.show(shown)


class Crowd:
    """Všichni lidé filmu a jejich výjevy."""

    def __init__(self, st) -> None:
        self.st, self.people, self.sweepers = st, [], []

    def add(self, name: str, start: float, end: float, at, facing: float = 90.0, seed: int | None = None,
            scale: float = 1.0) -> Person:
        person = Person(self, name, start, end, at, facing, len(self.people) + 11 if seed is None else seed, scale)
        self.people.append(person)
        return person

    def child(self, kind: int, start: float, end: float, at, facing: float = 90.0) -> Person:
        """Dítě; druhy (0–3) se liší oblečením i výškou, aby parta nevypadala jako jeden okopírovaný kluk."""
        name, scale = CHILDREN[kind % len(CHILDREN)]
        return self.add(name, start, end, at, facing, 20 + kind, scale)

    def talk(self, start: float, end: float, one, two, first: float = 0.4) -> tuple[Person, Person]:
        """Dva lidé proti sobě v hovoru: one, two = (jméno, (x, y)). Střídají se, druhý poslouchá a přikyvuje."""
        (a, at_a), (b, at_b) = one, two
        face = math.degrees(math.atan2(at_b[1] - at_a[1], at_b[0] - at_a[0]))
        left, right = self.add(a, start, end, at_a, face), self.add(b, start, end, at_b, face + 180)
        left.do(start, "watch", right)
        right.do(start, "watch", left)
        t, speaker, other, turn = start + first, left, right, 0
        while t < end - 0.8:
            length = 2.3 + 0.5 * (turn % 3)
            speaker.do(t, "talk", length=length)
            other.do(t + 0.2, "listen", speaker, length=length)
            t, speaker, other, turn = t + length + 0.15, other, speaker, turn + 1
        return left, right

    def update(self, t: float) -> None:
        for person in self.people:
            person.update(t)
        for person in self.sweepers:
            if person.start <= t < person.end:
                swing = math.sin((t - person.start) * 4.2)
                person.actor.add(twist=swing * 16.0, tilt=swing * 3.0)


class Load:
    """Věc ze hry nesená před tělem: drží se hrudníku a zůstává vodorovně."""

    def __init__(self, st, actor, model: str, scale: float, turn: float) -> None:
        self.actor, self.scale, self.turn = actor, scale, turn
        self.obj = st.model(model, scale=scale)
        self.parts = [self.obj]
        st.tickers.append(self)

    def show(self, shown: bool) -> None:
        for obj in self.parts:
            obj.hide_render = not shown

    def tick(self, stage) -> None:
        if self.obj.hide_render:
            return
        a, u = self.actor, self.actor.unit
        depth = a.dims["torso"][1] * 0.5 * u
        yaw = math.radians(a.yaw)
        ahead = V((math.cos(yaw), math.sin(yaw), 0.0))
        at = a._chest_w @ V((0, 0, a.chest_h * 0.02)) + ahead * (depth + 0.23)
        self.obj.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw + math.radians(self.turn), 4, "Z") \
            @ Matrix.Scale(self.scale, 4)


class Broom(Load):
    """Koště: násada jde od horní ruky přes spodní až na zem."""

    def __init__(self, st, actor) -> None:
        self.actor = actor
        self.root = bpy.data.objects.new("broom", None)
        st.scene.collection.objects.link(self.root)
        self.parts = [st.box((0.028, 0.028, 0.95), (0, 0, 0.18), "tan"), st.box((0.20, 0.07, 0.06), (0, 0, 0.14), "bark"),
                      st.box((0.24, 0.09, 0.15), (0, 0, 0.0), "amber")]
        for part in self.parts:
            part.parent = self.root
        self.obj = self.parts[0]
        st.tickers.append(self)

    def tick(self, stage) -> None:
        if self.obj.hide_render:
            return
        hands = self.actor._hand_w
        if len(hands) < 2:
            return
        top, low = (hands[w] @ V((0, 0, -4)) for w in ("a", "b"))
        way = (low - top).normalized() if (low - top).length > 0.05 else V((0, 0, -1))
        way = (way + V((0, 0, -0.6))).normalized()
        floor = self.actor.pos.z
        reach = (top.z - floor) / max(0.2, -way.z)
        foot = top + way * reach
        turn = (-way).to_track_quat("Z", "Y").to_matrix().to_4x4()
        self.root.matrix_world = Matrix.Translation(foot) @ turn


class Pages(Load):
    """Otevřená kniha z několika kvádrů: dvě desky, dva bloky listů."""

    def __init__(self, st, actor, cover: str) -> None:
        self.actor = actor
        self.root = bpy.data.objects.new("pages", None)
        st.scene.collection.objects.link(self.root)
        self.parts = []
        for side in (-1, 1):
            for size, up, color in (((0.17, 0.25, 0.014), 0.0, cover), ((0.155, 0.225, 0.022), 0.014, "cream")):
                part = st.box(size, (side * 0.083, 0, up), color)
                part.rotation_euler = (0, -side * math.radians(9), 0)
                part.parent = self.root
                self.parts.append(part)
        self.obj = self.parts[0]
        st.tickers.append(self)

    def tick(self, stage) -> None:
        if self.obj.hide_render:
            return
        a, u = self.actor, self.actor.unit
        yaw = math.radians(a.yaw)
        ahead = V((math.cos(yaw), math.sin(yaw), 0.0))
        at = a._chest_w @ V((0, 0, a.chest_h * 0.36)) + ahead * (a.dims["torso"][1] * 0.5 * u + 0.2)
        self.root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw - math.pi / 2, 4, "Z") \
            @ Matrix.Rotation(math.radians(34), 4, "X")
