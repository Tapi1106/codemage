"""Běžná monstra (D-124) kreslená rendererem sculpt.py. Animace idle / move / attack (nápřah → výpad → úder →
návrat) / hit / death. Slizy jsou tady, ostatní monstra v beasts.py (D-270), bossové v bosses.py."""
from __future__ import annotations

import json

import beasts
import casters
import natives
import wildlife
from common import out, sheet
from sculpt import Rig, dissolve, flash, tint_hurt

ANIM_SPEC = {"idle": (5.0, True), "move": (9.0, True), "attack": (12.0, False), "hit": (10.0, False), "death": (10.0, False)}


def _write(name: str, rows, size: int, rates: dict = {}) -> str:
    meta = {"frame_size": [size, size], "directions": ["down"], "animations": {}}
    for i, anim in enumerate(ANIM_SPEC):
        fps, loop = ANIM_SPEC[anim]
        meta["animations"][anim] = {"row": i, "frames": len(rows[i]), "fps": rates.get(anim, fps), "loop": loop}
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


def build_all() -> list[str]:
    files = [
        _write("slime", slime_rows("lime"), 48),
        _write("slime_blue", slime_rows("cyan"), 48),
    ]
    for name, look in beasts.BEASTS.items():
        files.append(_write(name, beasts.rows(*look), look[1]))
    for name in natives.NATIVES:      # D-274: domácí monstra oblastí
        files.append(_write(name, *natives.build(name)))
    for module, names in ((wildlife, wildlife.WILDLIFE), (casters, casters.CASTERS)):      # D-279: druhy divočiny
        for name in names:
            files.append(_write(name, *module.build(name)))
    return files


if __name__ == "__main__":
    for f in build_all():
        print(f)
