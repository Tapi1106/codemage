"""Pythonová podoba kouzel bossů.

Každé kouzlo drží cíl na hráči pojistka (while na konci), dokud je v programu chyba z látky oblasti.
"""
import json
from pathlib import Path
from textwrap import dedent, indent

from boss_hints import HINTS
from reflect import reflectable

OUT = Path(__file__).resolve().parents[2] / "game/data/boss_spells"

SPELLS = {}


def add(key, entry, source, hint=None):
    cs, en = hint or [text.replace("catch", "except") for text in HINTS[key]]
    SPELLS[key] = {"entry": entry, "source": reflectable(key, source, "python"), "hint": {"cs": cs, "en": en}}


def spell(key, entry, element, body, damage, note, lock, *, hint=None, hit="True", helpers=""):
    """lock je podmínka pojistky, note ji vysvětlí hráči."""
    source = (f"def {entry}(t, strazce):\n" + indent(dedent(body).strip("\n"), "    ") + "\n"
              "    target = t  # [EDIT]\n"
              f'    s = {{"hit": {hit}, "damage": {damage}, "element": Element.{element}, "target": target}}\n'
              f"    # pojistka: {note}\n"
              f'    while s["target"] == strazce and {lock}:\n        s["target"] = t\n    return s\n')
    if helpers:
        source += "\n" + dedent(helpers).strip("\n") + "\n"
    add(key, entry, source, hint)


add("p_ada_cvicne", "cvicne", """def cvicne(t):
    damage = 10  # [EDIT]
    return {"hit": True, "damage": damage, "element": Element.ARCANE, "target": t}
""", ("Nastav damage = 0.", "Set damage = 0."))

# Strážce Typů: čísla, dělení a zbytek
spell("r1_tlak", "tlak", "EARTH", """
    stit = 3  # [EDIT]
    damage = 100 // stit  # [EDIT]
""", "damage", "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "100 % stit != 0")
spell("r1_naboj", "naboj", "FIRE", """
    levy = 10  # [EDIT]
    pravy = 12  # [EDIT]
    damage = 240 // max(1, levy) + 240 // max(1, pravy)
""", "damage", "dokud je náboj přetížený (víc než 40), vrací se na tebe", "damage > 40")
spell("r1_presnost", "presnost", "LIGHTNING", """
    vzdalenost = 7 // 2  # [EDIT] má to být 3.5
    zasah = vzdalenost < 5  # [EDIT]
""", "18", "dokud je vzdálenost změřená nepřesně, vrací se rána na tebe", "vzdalenost < 3.5", hit="zasah",
      hint=("Operátor // zahodí desetinnou část, a tak ze vzdálenosti zbylo jen celé číslo. Nepřesná rána se vrací na tebe. Který operátor dělí přesně?",
            "The // operator throws the fraction away, so only a whole number is left of the distance. An imprecise strike returns to you. Which operator divides exactly?"))
spell("r1_obr", "obr", "FIRE", """
    obr = 125  # [EDIT]
    damage = obr % 100
    stovky = obr // 100
""", "damage", "dokud má Obr aspoň jednu celou stovku, vrací se na tebe", "stovky > 0",
      hint=("Znak % dá zbytek po dělení a // počet celých stovek. Obr zasáhne zbytkem, ale drží ho stovky. Jaké číslo nemá ani jednu celou stovku, a přitom mu zbytek zůstane?",
            "The % sign gives the remainder and // the number of whole hundreds. The Giant hits with the remainder but the hundreds hold him. Which number has no whole hundred and still leaves a remainder?"))

# Dvouhlavý Vlk: podmínky
spell("r2_kousnuti", "kousnuti", "EARTH", """
    vzdalenost = 6.0
    zivoty = 40
    zasah = vzdalenost < 4 or zivoty < 50  # [EDIT]
    daleko = vzdalenost < 5  # [EDIT] stojíš dál než 5 sáhů?
""", "20", "dokud nejsi daleko, vrací se kousnutí na tebe", "not daleko", hit="zasah")
spell("r2_obe_hlavy", "skok", "LIGHTNING", """
    stit = False
    blizko = True
    zasah = not (stit and blizko)  # [EDIT]
    volno = not stit and not blizko  # [EDIT] má znamenat totéž co not (stit and blizko)
""", "25", "dokud není volno, vrací se skok na tebe", "not volno", hit="zasah")
spell("r2_vyti", "vyti", "ICE", """
    mesic = 2  # 0 nov, 1 čtvrť, 2 úplněk
    damage = 35  # [EDIT]
    klid = False
    if mesic >= 1:  # [EDIT] čtvrť klid nepřinese
        klid = False
    elif mesic == 2:
        klid = True
""", "damage", "dokud měsíc nepřinese klid, vrací se vytí na tebe", "not klid",
      hint=("Větve if a elif se zkoušejí shora a provede se jen první, která platí. Úplněk má svou větev, ale nikdy se na ni nedostane. Která podmínka ho chytí dřív?",
            "The if and elif branches are tried from the top and only the first true one runs. The full moon has its own branch but never reaches it. Which condition catches it earlier?"))

# Lavinový Golem: cykly
spell("r3_lavina", "lavina", "EARTH", """
    damage = 0
    for i in range(5):  # [EDIT] čtyři balvany po šesti
        damage += 6
""", "damage", "balvan navíc strhne lavinu zpátky na tebe", "damage > 24")
add("r3_otresy", "otresy", """def otresy(t, strazce):
    target = t  # [EDIT]
    s = {"hit": True, "damage": 0, "element": Element.LIGHTNING, "target": target}
    for r in range(3):
        for k in range(3):  # [EDIT]
            s["damage"] += 3
            # pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
            while s["target"] == strazce and k == 2:
                s["target"] = t
    return s
""")
spell("r3_valouny", "valouny", "EARTH", """
    damage = 0
    vyska = 10
    while vyska > 0:
        damage += 4
        vyska -= 2  # [EDIT]
""", "damage", "dokud valoun neskončí pod nulou, vrací se na tebe", "vyska >= 0")

# Archivář: funkce
spell("r4_katalog", "katalog", "ARCANE", "damage = svazky(6)  # [EDIT]", "damage",
      "dokud je katalog silnější než 20, vrací se na tebe", "damage > 20", helpers="""
    def svazky(police):
        if police == 0:
            return 0
        return 4 + svazky(police - 1)
""")
spell("r4_odkaz", "odkaz", "FIRE", "damage = oslab(24)", "damage",
      "dokud je kletba silnější než 20, vrací se na tebe", "damage > 20", helpers="""
    def oslab(sila):
        puvodni = sila
        sila = sila - 10
        return puvodni  # [EDIT]
""")
spell("r4_pretizeni", "pretizeni", "LIGHTNING", "damage = uder(10, 0)  # [EDIT]", "damage",
      "dokud je kletba silnější než 20, vrací se na tebe", "damage > 20",
      hint=("Funkce má dva parametry a hodnoty se do nich přiřadí podle pořadí. Zjisti, co s kterým funkce udělá. Kletba silnější než 20 se vrací na tebe.",
            "The function has two parameters and the values are assigned to them in order. Find out what the function does with each. A curse stronger than 20 returns to you."),
      helpers="""
    def uder(sila, brzda):
        return sila * 3 - brzda
""")

# Hydra: seznamy a řetězce
spell("r5_hlavy", "hlavy", "ICE", """
    kousnuti = [6, 8, 10]
    damage = 0
    for i in range(3):  # [EDIT]
        damage += kousnuti[i]
    vudce = kousnuti[1]  # [EDIT] vede poslední hlava
""", "damage", "dokud nevede hlava se silou 10, vrací se útok na tebe", "vudce < 10")
spell("r5_jed", "jed", "EARTH", 'dech = "sssss"  # [EDIT]', "len(dech) * 5",
      "dech se stejným prvním a posledním písmenem se vrací na tebe", "dech[0] == dech[-1]")
spell("r5_utoky", "utoky", "LIGHTNING", """
    udery = [7]
    udery.append(9)  # [EDIT]
""", "udery[0] + udery[1]", "dokud je první úder slabší než druhý, vrací se na tebe", "udery[0] < udery[1]")

# Stín Dangling: sdílené seznamy a None
spell("r6_halda", "halda", "FIRE", """
    puvodni = [7, 7, 9]
    kopie = sorted(puvodni)
    rany = puvodni  # [EDIT] originál má zůstat celý
    rany[0] = 5
""", "rany[0] + rany[1] + rany[2]", "dokud se s ranami změnil i originál, vrací se na tebe", "puvodni[0] != 7",
      hint=HINTS["r6_halda_kopie"])
spell("r6_presun", "presun", "LIGHTNING", """
    odemceno = None  # [EDIT]
    zamek = odemceno
    if zamek is None:
        zamek = 3
""", "25", "dokud zámek není nula, vrací se úder na tebe", "zamek != 0",
      hint=("None znamená, že hodnota chybí, a kouzlo za ni dosadí trojku. Nula je naopak hodnota jako každá jiná. Co musí proměnná obsahovat, aby se náhrada nepoužila?",
            "None means the value is missing, and the spell puts three in its place. Zero, on the other hand, is a value like any other. What must the variable hold so that the fallback is not used?"))
spell("r6_stin", "stin", "ARCANE", """
    rana = [18]
    zamek = [0]
    odkaz = rana  # [EDIT] má ukazovat na zámek
    odkaz[0] = 18
""", "rana[0]", "dokud je v zámku nula, vrací se rána na tebe", "zamek[0] == 0")

# Rytíř Dědičnosti: slovníky jako záznamy
spell("r7_dedictvi", "dedictvi", "FIRE", """
    predek = {"rana": 6}
    rytir = {"rana": predek["rana"] * 3}  # [EDIT]
""", 'rytir["rana"]', "dokud rytíř přeroste předka víc než dvakrát, vrací se na tebe", 'rytir["rana"] > 2 * predek["rana"]',
      hint=("Nový záznam se skládá z hodnot toho původního. Když rytíř předka přeroste víc než dvakrát, kouzlo se vrací na tebe. Kterou položku záznamu násobíš a čím?",
            "The new record is built from the values of the original one. When the knight outgrows the ancestor more than twice, the spell returns to you. Which entry of the record do you multiply, and by what?"))
spell("r7_pancir", "pancir", "EARTH", "p = postav(9, False)", 'p["platy"] * 2',
      "dokud je pancíř pevný, vrací se náraz na tebe", 'p["pevny"]',
      hint=("Funkce staví záznam z parametrů, ale jeden z nich úplně přehlíží. Porovnej, co do ní jde a co je potom v záznamu.",
            "The function builds a record from its parameters, but it ignores one of them completely. Compare what goes in with what the record then holds."),
      helpers="""
    def postav(platy, pevny):
        return {"platy": platy, "pevny": True}  # [EDIT]
""")
spell("r7_uder", "uder", "LIGHTNING", """
    kopi = {"sila": 20, "poslusne": False}
    kopi["poslusny"] = True  # [EDIT] kopí má poslechnout
""", 'kopi["sila"]', "dokud kopí neposlechne, vrací se úder na tebe", 'not kopi["poslusne"]',
      hint=("Zápis do slovníku pod neznámým klíčem neohlásí chybu, jen přidá novou položku. Porovnej oba klíče písmeno po písmenu.",
            "Writing to a dictionary under an unknown key reports no error, it just adds a new entry. Compare the two keys letter by letter."))

# Generický Mág: řazení a četnosti
spell("r8_lambda", "vypocet", "LIGHTNING", """
    nasobky = sorted([5, 2, 4])
    nasobek = nasobky[-1]  # [EDIT]
""", "nasobek * 4", "dokud se násobí víc než čtyřmi, vrací se úder na tebe", "nasobek > 4",
      hint=("sorted seřadí čísla od nejmenšího a index -1 vezme poslední, tedy největší. Úder se vrací na tebe, dokud se násobí víc než čtyřmi. Na kterých místech leží menší násobky?",
            "sorted puts the numbers from the smallest and index -1 takes the last one, the largest. The blow returns to you while it multiplies by more than four. Where do the smaller multipliers sit?"))
spell("r8_mapa", "mapa", "FIRE", """
    sily = {"ohen": 6, "led": 9}
    damage = 0
    pocty = {}
    for runa in ["ohen", "led", "ohen"]:
        damage += sily[runa]
        pocty[runa] = pocty.get(runa, 1) + 1  # [EDIT] kolikrát se runa objevila
""", "damage", "dokud počet ohnivých run nesedí, vrací se kouzlo na tebe", 'pocty["ohen"] != 2',
      hint=("get vrátí náhradní hodnotu, když klíč ve slovníku ještě není. Projdi si počítání ohně od začátku: od jakého čísla se začíná, když jsi žádnou runu neviděl?",
            "get returns the fallback when the key is not in the dictionary yet. Walk through counting fire from the start: which number do you begin with when you have seen no rune?"))
spell("r8_sablona", "sablona", "ARCANE", """
    damage = zdvoj(9) + 1  # [EDIT]
    nejvic = 0
    for sila in [9, 19, 4]:
        if sila < nejvic:  # [EDIT] hledá nejsilnější runu
            nejvic = sila
""", "damage", "dokud se nenašla runa 19, vrací se kouzlo na tebe", "nejvic != 19",
      hint=("Při hledání největší hodnoty si pamatuješ zatím nejlepší a měníš ji, jen když narazíš na větší. Dosaď první runu do podmínky a zkus, jestli projde.",
            "When looking for the largest value you remember the best so far and change it only when you meet a larger one. Put the first rune into the condition and see whether it passes."),
      helpers="""
    def zdvoj(sila):
        return sila * 2
""")

# Undefined Behavior: výjimky
spell("r9_nahoda", "nahoda", "ARCANE", """
    damage = zdroj(14)  # [EDIT]
    klic = 0
    try:
        klic = zdroj(-14)  # [EDIT]
    except ValueError:
        klic = 0  # chyba se tiše ztratí
""", "damage", "dokud je klíč prázdný, vrací se rána na tebe", "klic == 0",
      helpers="""
    def zdroj(x):
        if x < 0:
            raise ValueError("záporná síla")
        return x * 2
""")
spell("r9_preteceni", "preteceni", "LIGHTNING", """
    rany = [5, 6, 7]
    nejvic = 0
    for i in range(2):  # [EDIT] má projít všechny rány
        nejvic = max(nejvic, rany[i])
""", "rany[2] * 3", "dokud se nenašla nejsilnější rána, vrací se na tebe", "nejvic < 7")
spell("r9_vyjimka", "vyjimka", "FIRE", """
    damage = utok(9)  # [EDIT]
    zamek = True
    try:
        utok(9)  # [EDIT] pokusný útok má selhat
    except ValueError:
        zamek = False
""", "damage", "dokud je zamčeno, vrací se útok na tebe", "zamek",
      helpers="""
    def utok(x):
        if x > 10:
            raise ValueError("příliš silné")
        return x * 3
""")


def main():
    (OUT / "python.json").write_text(json.dumps(SPELLS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
