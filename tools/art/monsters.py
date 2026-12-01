"""Běžná monstra (D-124) kreslená rendererem sculpt.py: slizy, bug, vlk, golem. Animace idle / move /
attack (nápřah → výpad → úder → návrat) / hit / death. Bossové jsou v bosses.py."""
from __future__ import annotations

import json
import math

from PIL import Image

import bosses
from common import out, sheet
from sculpt import Rig, aura, dissolve, flash, tint_hurt

ANIM_SPEC = {"idle": (5.0, True), "move": (9.0, True), "attack": (12.0, False), "hit": (10.0, False), "death": (10.0, False)}


def _write(name: str, rows, size: int) -> str:
    meta = {"frame_size": [size, size], "directions": ["down"], "animations": {}}
    for i, anim in enumerate(ANIM_SPEC):
        fps, loop = ANIM_SPEC[anim]
        meta["animations"][anim] = {"row": i, "frames": len(rows[i]), "fps": fps, "loop": loop}
    sheet(rows).save(out(f"sprites/enemies/{name}.png"))
    out(f"sprites/enemies/{name}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8", newline="\n")
    return f"sprites/enemies/{name}.png"


# ------------------------------------------------------------------------- sliz (48 px)
SLIME_LOOKS = {"lime": ("slime", "pink", "cyan"), "cyan": ("slime_blue", "white", "pink")}


def slime(rig: Rig, p: dict, look: str = "lime") -> None:
    mat, eye, bits = SLIME_LOOKS[look]
    sq = p.get("squash", 0.0)            # + = rozpláclý, - = natažený
    lift = p.get("lift", 0.0)
    cx, base = 24 + p.get("dx", 0.0), 44 - lift
    rx, ry = 16 * (1 + sq * 0.35), 13 * (1 - sq * 0.4)
    rig.blob([(cx, base - ry, ry), (cx - rx * 0.45, base - ry * 0.7, ry * 0.75), (cx + rx * 0.45, base - ry * 0.7, ry * 0.75)], mat, z=1)
    rig.ellipse(cx, base - ry * 0.55, rx, ry * 0.6, mat, z=1.1)
    # glitch pixely uvnitř
    for i, (ox, oy) in enumerate(((-6, -6), (5, -3), (-2, -1), (7, -9))):
        rig.rect(cx + ox, base - ry + 8 + oy, cx + ox + 1, base - ry + 9 + oy, bits if i % 2 else "violet", z=1.2, glow=True)
    # lesk
    rig.ellipse(cx - rx * 0.45, base - ry * 1.45, 3, 2, "white", z=1.3, glow=True)
    # oči a pusa
    ey = base - ry * 1.05
    angry = p.get("angry", 0.0)
    for side in (-1, 1):
        rig.ellipse(cx + side * 5, ey, 2.5, 3, "stone_dark", z=1.4)
        rig.rect(cx + side * 5 - 0.5, ey - 1.5, cx + side * 5 + 0.5, ey - 0.5, eye, z=1.5, glow=True)
        if angry > 0.3:
            rig.line([(cx + side * 2, ey - 4), (cx + side * 8, ey - 6)], "black")
    if p.get("mouth", 0.0) > 0.2:
        rig.ellipse(cx, ey + 6, 3, 1 + p["mouth"] * 3, "stone_dark", z=1.4)
    # kapky
    for d in p.get("drops", []):
        rig.ellipse(d[0], d[1], 2, 2, mat, z=2)


def slime_rows(look: str):
    def r(**kw):
        rig = Rig(48, 48, 5)
        slime(rig, kw, look)
        return rig.render()
    idle = [r(squash=s) for s in (0.0, 0.08, 0.15, 0.08)]
    move = [r(squash=0.25), r(squash=-0.2, lift=4), r(squash=-0.05, lift=6), r(squash=0.2)]
    attack = [r(squash=0.4, angry=1), r(squash=0.5, angry=1, mouth=0.4), r(squash=-0.35, lift=7, dx=3, angry=1, mouth=1),
              r(squash=0.45, dx=5, angry=1, mouth=0.6, drops=[(42, 40), (8, 38)]), r(squash=0.1, angry=0.5)]
    base = idle[0]
    hit = [flash(base), tint_hurt(base)]
    dead = r(squash=0.6)
    death = [flash(dead), dead] + [dissolve(dead, 0.2 + k * 0.2, "lime" if look == "lime" else "cyan", 3) for k in range(4)]
    return [idle, move, attack, hit, death]


# ------------------------------------------------------------------------- bug (48 px)
def bug(rig: Rig, p: dict) -> None:
    """Brouk „Bug“: lesklý krunýř s tečkami, kusadla, šest noh, svítící oči, glitchové pruhy."""
    step = p.get("step", 0)
    lunge = p.get("lunge", 0.0)
    cx, cy = 24, 26 + lunge * 3
    for side in (-1, 1):
        for k in range(3):
            ph = (1 if (k + step) % 2 else -1) * 2
            rig.limb(cx + side * 6, cy - 4 + k * 6, cx + side * 15, cy - 8 + k * 7 + ph, 1.5, 1, "stone_dark", z=0.5)
            rig.limb(cx + side * 15, cy - 8 + k * 7 + ph, cx + side * 19, cy - 2 + k * 8 + ph, 1, 0.7, "stone_dark", z=0.5)
    open_ = p.get("open", 0.0)
    rig.ellipse(cx, cy + 2, 12, 14, "red", z=1, cells=0)
    rig.line([(cx, cy - 11), (cx, cy + 15)], "black")
    for (dx, dy, r) in ((-5, -2, 2.5), (5, -2, 2.5), (-6, 7, 2), (6, 7, 2), (0, 11, 1.5)):
        rig.ellipse(cx + dx, cy + dy, r, r, "stone_dark", z=1.2)
    rig.ellipse(cx, cy - 13, 8, 6, "stone_dark", z=2)
    for side in (-1, 1):
        rig.ellipse(cx + side * 4, cy - 14, 1.5, 1.5, "amber", z=2.2, glow=True)
        rig.poly([(cx + side * 3, cy - 18), (cx + side * (7 + open_ * 3), cy - 24 - open_ * 2), (cx + side * (5 + open_), cy - 18)], "bone", z=2.1)
        rig.limb(cx + side * 3, cy - 18, cx + side * 9, cy - 28, 0.7, 0.6, "stone_dark", z=1.9)
    if p.get("glitch", 0):
        for i, (x, y, w) in enumerate(((4, 18, 8), (32, 26, 10), (8, 34, 7))):
            rig.line([(x, y + step), (x + w, y + step)], "cyan" if i % 2 else "pink")


def bug_rows(variant: str = "red"):
    def r(**kw):
        rig = Rig(48, 48, 6)
        bug(rig, kw)
        img = rig.render()
        return img
    idle = [r(step=0), r(step=0, glitch=1), r(step=1), r(step=1, glitch=1)]
    move = [r(step=i % 2, glitch=i == 2) for i in range(4)]
    attack = [r(lunge=-1, open=0.6), r(lunge=-1.3, open=1), r(lunge=2, open=1, glitch=1), r(lunge=1.5, open=0.2), r(lunge=0.5)]
    hit = [flash(idle[0]), tint_hurt(idle[0])]
    death = [flash(idle[0]), idle[0]] + [dissolve(idle[0], 0.2 + k * 0.2, "pink", 4) for k in range(4)]
    return [idle, move, attack, hit, death]


# ------------------------------------------------------------------------- vlk (64 px) a golem (96 px)
def _scaled_rows(draw, size: int, k: float, oy: float, ember: str, glow: str, **kw):
    def r(pp):
        rig = Rig(size, size, 7, k=k, ox=0, oy=oy)
        draw(rig, pp, **kw)
        return rig.render()
    P = bosses.P
    idle = [r(P(breath=math.sin(i / 4 * math.tau) * 0.5 + 0.5, t=i / 4, glow=0.3)) for i in range(4)]
    move = [r(P(step=s, breath=0.3, t=i / 4, lean=0.15)) for i, s in enumerate((1, 0, -1, 0))]
    attack = [r(P(crouch=0.6, lean=-0.4, arm_l=0.6, arm_r=0.6, glow=0.6)), r(P(crouch=0.8, lean=-0.6, arm_l=0.9, arm_r=0.9, glow=0.9)),
              aura(r(P(lean=0.9, arm_l=0.2, arm_r=1.0, open=1.0, glow=1.0)), glow, 0, width=1, density=3),
              r(P(lean=0.6, arm_l=0.1, arm_r=0.3, open=0.6, glow=0.7)), r(P(lean=0.1, glow=0.4))]
    hit = [flash(idle[0]), tint_hurt(idle[0])]
    dead = r(P(crouch=0.8, glow=0.8))
    death = [flash(dead), dead] + [dissolve(dead, 0.2 + j * 0.2, ember, 9) for j in range(4)]
    return [idle, move, attack, hit, death]


def golem(rig: Rig, p: dict) -> None:
    bosses.guardian(rig, p, mat="stone", accent=("lime", "lime"), crystals=None)
    cx, top = 64 + p["lean"] * 5, 30 + p["crouch"] * 8 - p["breath"] * 1.5
    for x, y in ((-40, -4), (36, -6), (-14, 16), (20, 40), (-30, 50)):   # mech
        rig.blob([(cx + x, top + y, 4), (cx + x + 4, top + y + 1, 3)], "moss", z=8.9)


def build_all() -> list[str]:
    files = [
        _write("slime", slime_rows("lime"), 48),
        _write("slime_blue", slime_rows("cyan"), 48),
        _write("bug", bug_rows(), 48),
        _write("wolf", _scaled_rows(lambda rig, p: bosses.two_headed_wolf(rig, p, heads=1), 64, 0.5, 2, "amber", "amber"), 64),
        _write("golem", _scaled_rows(golem, 96, 0.75, 1, "lime", "lime"), 96),
    ]
    return files


if __name__ == "__main__":
    for f in build_all():
        print(f)
