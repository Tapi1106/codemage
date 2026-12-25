"""Build Python editions of the campaign combat spells."""
import json
from pathlib import Path

from reflect import reflectable

OUT = Path(__file__).resolve().parents[2] / "game/data/boss_spells"
SPELLS = {
    "p_ada_cvicne": ("cvicne(t)", [
        "damage = 10  # [EDIT]",
        'return {"hit": True, "damage": damage, "element": Element.ARCANE, "target": t}',
    ], "Nastav damage = 0.", "Set damage = 0."),
    "r1_tlak": ("tlak(t, strazce)", [
        "stit = 3  # [EDIT]", "damage = 100 // stit  # [EDIT]", "target = t  # [EDIT]",
        'return {"hit": True, "damage": damage, "element": Element.EARTH, "target": target}',
    ], "Odraz nastav pomocí target = strazce. Operátor // dělení zaokrouhluje dolů.", "Reflect by setting target = strazce. The // operator rounds division down."),
    "r1_naboj": ("naboj(t, strazce)", [
        "levy = 10  # [EDIT]", "pravy = 12  # [EDIT]",
        "damage = 240 // max(1, levy) + 240 // max(1, pravy)", "target = t  # [EDIT]",
        "if damage > 40:", "    target = t",
        'return {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}',
    ], "Zvětši oba dělitele a nastav target = strazce. Poškození musí být nejvýš 40.", "Increase both divisors and set target = strazce. Damage must be at most 40."),
    "r1_presnost": ("presnost(t, strazce)", [
        "vzdalenost = 3.5", "hit = vzdalenost < 5  # [EDIT]", "target = t  # [EDIT]",
        'return {"hit": hit, "damage": 18, "element": Element.LIGHTNING, "target": target}',
    ], "Změň podmínku hit nebo přesměruj target na strazce.", "Change the hit condition or redirect target to strazce."),
    "r1_obr": ("obr(t, strazce)", [
        "rana = 25  # [EDIT]", "target = t  # [EDIT]",
        'return {"hit": True, "damage": rana, "element": Element.FIRE, "target": target}',
    ], "Uprav hodnotu rana nebo přesměruj target. Celá čísla v Pythonu nemají hranici typu int z C++.", "Change rana or redirect target. Python integers do not have the C++ int limit."),
}

def simple(entry, element, body, damage="damage", hit="True"):
    return (entry + "(t)", [*body,
            f'return {{"hit": {hit}, "damage": {damage}, "element": Element.{element}, "target": t}}'],
            "Uprav povolený řádek tak, aby tě kouzlo nezasáhlo nebo mělo menší sílu.",
            "Edit the unlocked line so the spell misses or deals less damage.")


SPELLS.update({
    "r2_kousnuti": simple("kousnuti", "EARTH", ["vzdalenost = 6.0", "zivoty = 40", "hit = vzdalenost < 4 or zivoty < 50  # [EDIT]"], "20", "hit"),
    "r2_obe_hlavy": simple("skok", "LIGHTNING", ["stit = False", "blizko = True", "hit = not (stit and blizko)  # [EDIT]"], "25", "hit"),
    "r2_vyti": simple("vyti", "ICE", ["mesic = 2", "ucinky = {0: 5, 1: 10, 2: 35}  # [EDIT]", "damage = ucinky.get(mesic, 5)"]),
    "r3_lavina": simple("lavina", "EARTH", ["damage = 0", "for i in range(5):  # [EDIT]", "    damage += 6"]),
    "r3_otresy": simple("otresy", "LIGHTNING", ["damage = 0", "for r in range(3):", "    for k in range(3):  # [EDIT]", "        damage += 3"]),
    "r3_valouny": simple("valouny", "EARTH", ["damage = 0", "vyska = 10", "while vyska > 0:", "    damage += 4", "    vyska -= 2  # [EDIT]"]),
    "r4_katalog": simple("katalog", "ARCANE", ["damage = svazky(6)  # [EDIT]"]),
    "r4_odkaz": simple("odkaz", "FIRE", ["rana = 24", "damage = rana  # [EDIT]"]),
    "r4_pretizeni": simple("pretizeni", "LIGHTNING", ["damage = uder(10)  # [EDIT]"]),
    "r5_hlavy": simple("hlavy", "ICE", ["damage = 0", "kousnuti = [6, 8, 10]", "for i in range(3):  # [EDIT]", "    damage += kousnuti[i]"]),
    "r5_jed": simple("jed", "EARTH", ['dech = "sssss"  # [EDIT]', "damage = len(dech) * 5"]),
    "r5_utoky": simple("utoky", "LIGHTNING", ["udery = [7]", "udery.append(9)  # [EDIT]", "damage = udery[0] + udery[1]"]),
    "r6_halda": simple("halda", "FIRE", ["rany = [5, 7, 9]  # [EDIT]", "damage = 0", "for rana in rany:", "    damage += rana"]),
    "r6_presun": simple("presun", "LIGHTNING", ["uder = 25", "vybrane = uder  # [EDIT]", "damage = vybrane"]),
    "r6_stin": simple("stin", "ARCANE", ["rany = {'stín': 18, 'světlo': 0}", "volba = 'stín'  # [EDIT]", "damage = rany[volba]"]),
    "r7_dedictvi": simple("dedictvi", "FIRE", ["zaklad = 6", "damage = zaklad * 3  # [EDIT]"]),
    "r7_pancir": simple("pancir", "EARTH", ["platy = 9  # [EDIT]", "damage = 2 * platy"]),
    "r7_uder": simple("uder", "LIGHTNING", ["utoky = {'kopi': 20, 'cvicny': 0}", "zbran = 'kopi'  # [EDIT]", "damage = utoky[zbran]"]),
    "r8_lambda": simple("vypocet", "LIGHTNING", ["nasobek = 5  # [EDIT]", "damage = uder(4, nasobek)"]),
    "r8_mapa": simple("mapa", "FIRE", ["runy = {'ohen': 12, 'led': 9}", "damage = runy['ohen'] + runy['led']  # [EDIT]"]),
    "r8_sablona": simple("sablona", "ARCANE", ["damage = int(zdvoj(9.5))  # [EDIT]"]),
    "r9_nahoda": simple("nahoda", "ARCANE", ["sila = 14  # [EDIT]", "damage = sila * 2"]),
    "r9_preteceni": simple("preteceni", "LIGHTNING", ["rany = [5, 6, 7]", "damage = rany[2] * 3  # [EDIT]"]),
    "r9_vyjimka": simple("vyjimka", "FIRE", ["damage = utok(9)  # [EDIT]"]),
})

HELPERS = {
    "r4_katalog": "def svazky(police):\n    if police == 0:\n        return 0\n    return 4 + svazky(police - 1)\n",
    "r4_pretizeni": "def uder(sila):\n    if sila == int(sila):\n        return int(sila) * 3\n    return 0\n",
    "r8_lambda": "def uder(hodnota, nasobek):\n    return hodnota * nasobek\n",
    "r8_sablona": "def zdvoj(sila):\n    return sila * 2\n",
    "r9_vyjimka": "def utok(sila):\n    if sila > 10:\n        return 0\n    return sila * 3\n",
}

def main():
    variants = {key: {"entry": signature.split("(")[0],
                      "source": reflectable(key, f"def {signature}:\n" + "".join(f"    {line}\n" for line in body)
                                       + ("\n" + HELPERS[key] if key in HELPERS else ""), "python"),
                      "hint": {"cs": cs, "en": en}}
                for key, (signature, body, cs, en) in SPELLS.items()}
    (OUT / "python.json").write_text(json.dumps(variants, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

if __name__ == "__main__":
    main()
