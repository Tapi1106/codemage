"""Nápovědy ke kouzlům bossů r1 až r9 (česky, anglicky), společné všem jazykům.

Pojistka každého kouzla drží cíl na hráči, dokud je v programu chyba z látky oblasti. Nápověda řekne princip, ne řádek.
Kde jazyk učí v kouzle něco jiného, má vlastní nápovědu ve svém souboru.
"""

import json
from pathlib import Path

HINTS = {
    "r1_tlak": ("Pojistka drží kouzlo na tobě, dokud po dělení stovky štítem zbývá zbytek (%). Kterým číslem jde sto rozdělit beze zbytku? Hodně velký dělitel zase srazí sílu na nulu.",
                "The safeguard keeps the spell on you while dividing one hundred by the shield leaves a remainder (%). Which number divides one hundred evenly? A very large divisor drops the power to zero instead."),
    "r1_naboj": ("Přetížený náboj, tedy silnější než 40, se vždycky vrátí na tebe. Nejdřív ho zeslab přes dělitele, potom teprve má smysl měnit cíl.",
                 "An overloaded charge, stronger than 40, always returns to you. Weaken it through the divisors first; only then does changing the target make sense."),
    "r1_presnost": ("Vzdálenost má být přesně tři a půl, jenže dělení zahodilo desetinnou část. Nepřesná rána se vrací na tebe. Jak se dělí tak, aby část za čárkou zůstala?",
                    "The distance should be exactly three and a half, but the division threw the fraction away. An imprecise strike returns to you. How do you divide so that the fraction survives?"),
    "r1_obr": ("Největší int je 2147483647. Obr k němu má blízko a pojistka drží, dokud mu zbývá víc než 10 volných míst. Kolik mu ještě můžeš přidat, než narazí na mez?",
               "The largest int is 2147483647. The Giant is close to it and the safeguard holds while more than 10 free places remain. How much can you add before he hits the limit?"),
    "r2_kousnuti": ("Vlk pustí kouzlo zpátky, jen když stojíš daleko. Přečti nahlas porovnání, které to má zjistit: neptá se náhodou na opak? Kousnutí samo platí, když vyjde aspoň jedna strana podmínky.",
                    "The wolf lets the spell go back only when you stand far away. Read aloud the comparison that should find out: does it ask the opposite? The bite itself holds when at least one side of its condition is true."),
    "r2_obe_hlavy": ("„Neplatí obojí najednou“ je něco jiného než „neplatí ani jedno“. Když negaci rozdělíš na obě části podmínky, změní se i spojka mezi nimi.",
                     "\"Not both at once\" differs from \"neither of them\". When you split a negation over both parts of a condition, the operator between them changes too."),
    "r2_vyti": ("Úplněk nemá na konci break, takže proběhne i další větev a vytí je silnější, než má být. Příliš silné vytí se vrací na tebe.",
                "The full moon branch has no break, so the next branch runs too and the howl is stronger than it should be. A howl that is too strong returns to you."),
    "r3_lavina": ("Lavina má mít čtyři balvany po šesti. Spočítej na prstech, kolikrát cyklus opravdu proběhne. Balvan navíc strhne kouzlo zpátky na tebe.",
                  "The avalanche should have four boulders of six. Count on your fingers how many times the loop really runs. An extra boulder drags the spell back to you."),
    "r3_otresy": ("Třetí otřes v každé řadě přepíše cíl zpátky na tebe, a to při každém průchodu vnějšího cyklu. Co když se vnitřní cyklus k třetímu otřesu vůbec nedostane?",
                  "The third tremor in each row sets the target back to you, on every pass of the outer loop. What if the inner loop never gets to a third tremor?"),
    "r3_valouny": ("Pojistka povolí, když valoun skončí pod nulou. Projdi si hodnoty výšky krok za krokem: na čem se cyklus zastaví teď a na čem by se zastavil s jiným krokem?",
                   "The safeguard lets go when the boulder ends below zero. Follow the height step by step: where does the loop stop now and where would it stop with a different step?"),
    "r4_katalog": ("Funkce volá sama sebe a každá police přidá 4. Katalog silnější než 20 se vrací na tebe. Kolik polic smíš předat? A kolik vrátí nula polic?",
                   "The function calls itself and each shelf adds 4. A catalogue stronger than 20 returns to you. How many shelves may you pass? And what do zero shelves return?"),
    "r4_odkaz": ("Funkce ránu opravdu zeslabí, jen se o tom kouzlo nedozví. Sleduj, kterou hodnotu vrací: tu původní, nebo tu změněnou?",
                 "The function does weaken the blow, but the spell never learns about it. Watch which value it returns: the original one or the changed one?"),
    "r4_pretizeni": ("Dvě funkce mají stejné jméno a vybírá se podle typu argumentu. Celé číslo zavolá tu silnou a silná kletba se vrací na tebe. Co musíš předat, aby se zavolala druhá?",
                     "Two functions share one name and the argument type picks between them. A whole number calls the strong one, and a strong curse returns to you. What must you pass to call the other?"),
    "r5_hlavy": ("Hydru vede poslední hlava, ale kouzlo se ptá jiné. První prvek má index 0. Jaký index má poslední ze tří?",
                 "The last head leads the Hydra, but the spell asks a different one. The first element has index 0. Which index has the last of three?"),
    "r5_jed": ("Dech, který začíná i končí stejným písmenem, se stočí zpátky k tobě. Řetězec jde číst po znacích jako pole. A jak dlouhý je prázdný řetězec?",
               "A breath that starts and ends with the same letter curls back to you. A string can be read character by character like an array. And how long is an empty string?"),
    "r5_utoky": ("Pojistka porovnává dva prvky: dokud je první úder slabší než druhý, kouzlo se vrací. Změň hodnoty nebo pořadí, v jakém se do seznamu dostanou.",
                 "The safeguard compares two elements: while the first blow is weaker than the second, the spell returns. Change the values or the order in which they enter the list."),
    "r6_halda": ("Hodnota přes ukazatel patří jen té adrese, na kterou míří. Pojistka chce poslední ránu z pole, ukazatel se ale posunul jen o jednu.",
                 "A value read through a pointer belongs only to the address it holds. The safeguard wants the last blow of the array, but the pointer moved by just one."),
    "r6_halda_kopie": ("Dvě jména nemusí znamenat dvě pole. Když se rána přepíše přes jedno jméno, uvidíš změnu i přes druhé a pojistka to pozná. Se kterým polem máš pracovat, aby originál zůstal celý?",
                       "Two names need not mean two arrays. When a blow is overwritten through one name, the change shows through the other too, and the safeguard notices. Which array should you work with so that the original stays intact?"),
    "r6_presun": ("Úder patří Stínu, dokud mu ho někdo nevezme. Podívej se, čí vlastnictví se tu ve skutečnosti předává.",
                  "The blow belongs to the Shadow until someone takes it. Look at whose ownership is really being handed over here."),
    "r6_stin": ("Zápis přes ukazatel nebo odkaz změní to, na co míří. Teď se přepisuje rána, ale otevřít se má zámek.",
                "Writing through a pointer or a reference changes whatever it refers to. Right now the blow is overwritten, but the lock is what should open."),
    "r7_dedictvi": ("Dědic volá metodu předka a její výsledek násobí. Když předka přeroste víc než dvakrát, kouzlo se vrací na tebe.",
                    "The heir calls the ancestor's method and multiplies its result. When he outgrows the ancestor more than twice, the spell returns to you."),
    "r7_pancir": ("Parametr konstruktoru se jmenuje stejně jako vlastnost objektu a zakryje ji. Přiřazení tak mění jen parametr a objekt zůstane pevný. Jak řekneš, že myslíš vlastnost tohoto objektu?",
                  "The constructor's parameter has the same name as the object's member and hides it. The assignment changes only the parameter and the object stays solid. How do you say you mean this object's member?"),
    "r7_uder": ("Kopí by poslechlo, ale zavolá se metoda předka. Potomek ji nepřepsal, jen má vedle ní svou vlastní. Porovnej obě hlavičky.",
                "The spear would obey, but the ancestor's method gets called. The subclass did not override it, it only has its own beside it. Compare the two headers."),
    "r8_lambda": ("Lambda si pamatuje násobek. Zjisti, jakou hodnotu má ve chvíli, kdy ji zavoláš. Dokud násobí víc než čtyřmi, kouzlo se vrací na tebe.",
                  "The lambda remembers the multiplier. Find out what value it has at the moment you call it. While it multiplies by more than four, the spell returns to you."),
    "r8_mapa": ("Kouzlo vede první runa po seřazení a pojistka chce na prvním místě tu nejsilnější. Kterým směrem se teď řadí?",
                "The first rune after sorting leads the spell, and the safeguard wants the strongest one first. Which way does it sort now?"),
    "r8_sablona": ("Typ se odvodí z hodnoty, kterou předáš. Půlka z celého čísla je zase celé číslo, takže z klíče nezbyde nic.",
                   "The type is deduced from the value you pass. Half of a whole number is a whole number again, so nothing remains of the key."),
    "r9_nahoda": ("Zdroj odmítl zadání výjimkou, catch ji mlčky spolkl a klíč zůstal prázdný. Jaké zadání zdroj přijme?",
                  "The source rejected the input with an exception, catch swallowed it silently and the key stayed empty. Which input does the source accept?"),
    "r9_preteceni": ("Pojistka hledá nejsilnější ránu, ale cyklus skončí dřív, než projde celé pole. Pozor, o jeden krok dál už pole není.",
                     "The safeguard looks for the strongest blow, but the loop stops before it has visited the whole array. Careful, one step further there is no array."),
    "r9_vyjimka": ("Zámek se otevře jen v bloku catch. Tam se program dostane, když pokusný útok vyhodí výjimku. Které vstupy k ní vedou?",
                   "The lock opens only in the catch block. The program gets there when the trial attack throws. Which inputs lead to that?"),
}

# Kouzla C++, která učí něco jiného než ostatní jazyky. České znění je v game/data/boss_spells/<id>.json.
CPP_ENGLISH = {
    "p_ada_cvicne": "The spell hurts you for s.damage. How much damage does not hurt? Time stands still, take as long as you need.",
    "r4_odkaz": "oslab really weakens the blow, but only its own copy of the number. What do you add to the parameter type so that the function works with the original variable? A curse stronger than 20 returns to you.",
    "r6_stin": "Writing through a reference changes whatever it refers to. Right now the blow is overwritten, but the lock is what should open.",
    "r7_uder": "u is a reference to the ancestor. Which poslusny gets called through it when the method is not virtual? The type of the reference decides until the ancestor says that the method may be overridden.",
    "r8_lambda": "The lambda copied the multiplier, so it does not know that it changed later. How does capture by value differ from capture by reference? While it multiplies by more than four, the blow returns to you.",
    "r8_mapa": "Square brackets on a map report no error: when the key does not exist, they create it with a zero. Compare the keys letter by letter. at() would stop at a missing key.",
    "r9_nahoda": "A variable without an initial value may contain anything. While the spell flies at you nobody reads the key, but once you turn it, the read is undefined behaviour and the spell collapses. Find out why the key was never set.",
}

NAMES = {
    "p_ada_cvicne": "Ada's Practice Spell", "r1_naboj": "Twin Charge", "r1_obr": "Giant", "r1_presnost": "Precise Strike", "r1_tlak": "Pressure",
    "r2_kousnuti": "Bite", "r2_obe_hlavy": "Double Leap", "r2_vyti": "Howl", "r3_lavina": "Avalanche", "r3_otresy": "Tremors", "r3_valouny": "Boulders",
    "r4_katalog": "Endless Catalogue", "r4_odkaz": "Copy of a Curse", "r4_pretizeni": "Overloaded Curse", "r5_hlavy": "Attack of All Heads",
    "r5_jed": "Poison Breath", "r5_utoky": "Double Blow", "r6_halda": "Blows from the Heap", "r6_presun": "Owned Blow", "r6_stin": "Strike by Address",
    "r7_dedictvi": "Ancestral Legacy", "r7_pancir": "Armoured Ram", "r7_uder": "Inherited Blow", "r8_lambda": "Borrowed Power", "r8_mapa": "Runes from the Map",
    "r8_sablona": "A Spell for Every Type", "r9_nahoda": "Random Strike", "r9_preteceni": "Reaching over the Edge", "r9_vyjimka": "Reflected Exception",
}


def main() -> None:
    """Doplní anglické názvy a nápovědy do metadat kouzel C++."""
    folder = Path(__file__).resolve().parents[2] / "game/data/boss_spells"
    for spell, name in NAMES.items():
        path = folder / f"{spell}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["name_en"] = name
        data["hint_en"] = CPP_ENGLISH.get(spell) or HINTS[spell][1]
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
