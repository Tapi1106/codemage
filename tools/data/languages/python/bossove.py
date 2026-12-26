"""Kouzla bossů v Pythonu. Stačí měnit řádky s komentářem # [EDIT].

Pojistka na konci každého kouzla drží cíl na hráči, dokud je v programu chyba z látky oblasti.
"""
from boss_hints import HINTS
from kit import code


def fill(p):
    p.boss_spell("p_ada_cvicne", "cvicne", code("""
        def cvicne(t):
            damage = 10  # [EDIT]
            return {"hit": True, "damage": damage, "element": Element.ARCANE, "target": t}
    """), ("Kouzlo zraní podle damage. Kolik poškození tě nezraní? Čas stojí, nikam nespěchej.",
         "The spell hurts by its damage. How much damage won't hurt you? Time is stopped, no rush."))

    p.boss_spell("r1_tlak", "tlak", code("""
        def tlak(t, strazce):
            stit = 3  # [EDIT]
            damage = 100 // stit  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.EARTH, "target": target}
            # pojistka: dokud po dělení zbývá zbytek, vrací se tlak na tebe
            while s["target"] == strazce and 100 % stit != 0:
                s["target"] = t
            return s
    """), HINTS["r1_tlak"])

    p.boss_spell("r1_naboj", "naboj", code("""
        def naboj(t, strazce):
            levy = 10  # [EDIT]
            pravy = 12  # [EDIT]
            damage = 240 // max(1, levy) + 240 // max(1, pravy)
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}
            # pojistka: dokud je náboj přetížený (víc než 40), vrací se na tebe
            while s["target"] == strazce and damage > 40:
                s["target"] = t
            return s
    """), HINTS["r1_naboj"])

    p.boss_spell("r1_presnost", "presnost", code("""
        def presnost(t, strazce):
            vzdalenost = 7 // 2  # [EDIT] má to být 3.5
            zasah = vzdalenost < 5  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": zasah, "damage": 18, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud je vzdálenost změřená nepřesně, vrací se rána na tebe
            while s["target"] == strazce and vzdalenost < 3.5:
                s["target"] = t
            return s
    """), ("Operátor // zahodí desetinnou část, a tak ze vzdálenosti zbylo jen celé číslo. Nepřesná rána se vrací na tebe. Který operátor dělí přesně?",
         "The // operator throws the fraction away, so only a whole number is left of the distance. An imprecise strike returns to you. Which operator divides exactly?"))

    p.boss_spell("r1_obr", "obr", code("""
        def obr(t, strazce):
            obr = 125  # [EDIT]
            damage = obr % 100
            stovky = obr // 100
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}
            # pojistka: dokud má Obr aspoň jednu celou stovku, vrací se na tebe
            while s["target"] == strazce and stovky > 0:
                s["target"] = t
            return s
    """), ("Znak % dá zbytek po dělení a // počet celých stovek. Obr zasáhne zbytkem, ale drží ho stovky. Jaké číslo nemá ani jednu celou stovku, a přitom mu zbytek zůstane?",
         "The % sign gives the remainder and // the number of whole hundreds. The Giant hits with the remainder but the hundreds hold him. Which number has no whole hundred and still leaves a remainder?"))

    p.boss_spell("r2_kousnuti", "kousnuti", code("""
        def kousnuti(t, strazce):
            vzdalenost = 6.0
            zivoty = 40
            zasah = vzdalenost < 4 or zivoty < 50  # [EDIT]
            daleko = vzdalenost < 5  # [EDIT] stojíš dál než 5 sáhů?
            target = t  # [EDIT]
            s = {"hit": zasah, "damage": 20, "element": Element.EARTH, "target": target}
            # pojistka: dokud nejsi daleko, vrací se kousnutí na tebe
            while s["target"] == strazce and not daleko:
                s["target"] = t
            return s
    """), HINTS["r2_kousnuti"])

    p.boss_spell("r2_obe_hlavy", "skok", code("""
        def skok(t, strazce):
            stit = False
            blizko = True
            zasah = not (stit and blizko)  # [EDIT]
            volno = not stit and not blizko  # [EDIT] má znamenat totéž co not (stit and blizko)
            target = t  # [EDIT]
            s = {"hit": zasah, "damage": 25, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud není volno, vrací se skok na tebe
            while s["target"] == strazce and not volno:
                s["target"] = t
            return s
    """), HINTS["r2_obe_hlavy"])

    p.boss_spell("r2_vyti", "vyti", code("""
        def vyti(t, strazce):
            mesic = 2  # 0 nov, 1 čtvrť, 2 úplněk
            damage = 35  # [EDIT]
            klid = False
            if mesic >= 1:  # [EDIT] čtvrť klid nepřinese
                klid = False
            elif mesic == 2:
                klid = True
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.ICE, "target": target}
            # pojistka: dokud měsíc nepřinese klid, vrací se vytí na tebe
            while s["target"] == strazce and not klid:
                s["target"] = t
            return s
    """), ("Větve if a elif se zkoušejí shora a provede se jen první, která platí. Úplněk má svou větev, ale nikdy se na ni nedostane. Která podmínka ho chytí dřív?",
         "The if and elif branches are tried from the top and only the first true one runs. The full moon has its own branch but never reaches it. Which condition catches it earlier?"))

    p.boss_spell("r3_lavina", "lavina", code("""
        def lavina(t, strazce):
            damage = 0
            for i in range(5):  # [EDIT] čtyři balvany po šesti
                damage += 6
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.EARTH, "target": target}
            # pojistka: balvan navíc strhne lavinu zpátky na tebe
            while s["target"] == strazce and damage > 24:
                s["target"] = t
            return s
    """), HINTS["r3_lavina"])

    p.boss_spell("r3_otresy", "otresy", code("""
        def otresy(t, strazce):
            target = t  # [EDIT]
            s = {"hit": True, "damage": 0, "element": Element.LIGHTNING, "target": target}
            for r in range(3):
                for k in range(3):  # [EDIT]
                    s["damage"] += 3
                    # pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
                    while s["target"] == strazce and k == 2:
                        s["target"] = t
            return s
    """), HINTS["r3_otresy"])

    p.boss_spell("r3_valouny", "valouny", code("""
        def valouny(t, strazce):
            damage = 0
            vyska = 10
            while vyska > 0:
                damage += 4
                vyska -= 2  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.EARTH, "target": target}
            # pojistka: dokud valoun neskončí pod nulou, vrací se na tebe
            while s["target"] == strazce and vyska >= 0:
                s["target"] = t
            return s
    """), HINTS["r3_valouny"])

    p.boss_spell("r4_katalog", "katalog", code("""
        def katalog(t, strazce):
            damage = svazky(6)  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.ARCANE, "target": target}
            # pojistka: dokud je katalog silnější než 20, vrací se na tebe
            while s["target"] == strazce and damage > 20:
                s["target"] = t
            return s

        def svazky(police):
            if police == 0:
                return 0
            return 4 + svazky(police - 1)
    """), HINTS["r4_katalog"])

    p.boss_spell("r4_odkaz", "odkaz", code("""
        def odkaz(t, strazce):
            damage = oslab(24)
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}
            # pojistka: dokud je kletba silnější než 20, vrací se na tebe
            while s["target"] == strazce and damage > 20:
                s["target"] = t
            return s

        def oslab(sila):
            puvodni = sila
            sila = sila - 10
            return puvodni  # [EDIT]
    """), HINTS["r4_odkaz"])

    p.boss_spell("r4_pretizeni", "pretizeni", code("""
        def pretizeni(t, strazce):
            damage = uder(10, 0)  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud je kletba silnější než 20, vrací se na tebe
            while s["target"] == strazce and damage > 20:
                s["target"] = t
            return s

        def uder(sila, brzda):
            return sila * 3 - brzda
    """), ("Funkce má dva parametry a hodnoty se do nich přiřadí podle pořadí. Zjisti, co s kterým funkce udělá. Kletba silnější než 20 se vrací na tebe.",
         "The function has two parameters and the values are assigned to them in order. Find out what the function does with each. A curse stronger than 20 returns to you."))

    p.boss_spell("r5_hlavy", "hlavy", code("""
        def hlavy(t, strazce):
            kousnuti = [6, 8, 10]
            damage = 0
            for i in range(3):  # [EDIT]
                damage += kousnuti[i]
            vudce = kousnuti[1]  # [EDIT] vede poslední hlava
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.ICE, "target": target}
            # pojistka: dokud nevede hlava se silou 10, vrací se útok na tebe
            while s["target"] == strazce and vudce < 10:
                s["target"] = t
            return s
    """), HINTS["r5_hlavy"])

    p.boss_spell("r5_jed", "jed", code("""
        def jed(t, strazce):
            dech = "sssss"  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": len(dech) * 5, "element": Element.EARTH, "target": target}
            # pojistka: dech se stejným prvním a posledním písmenem se vrací na tebe
            while s["target"] == strazce and dech[0] == dech[-1]:
                s["target"] = t
            return s
    """), ("Dech, který začíná i končí stejným písmenem, se stočí zpátky k tobě. Text má znaky očíslované od nuly stejně jako seznam prvky a index -1 je poslední. A jak dlouhý je prázdný text?",
         "A breath that starts and ends with the same letter curls back to you. The characters of a text are numbered from zero just like the items of a list, and index -1 is the last one. And how long is an empty text?"))

    p.boss_spell("r5_utoky", "utoky", code("""
        def utoky(t, strazce):
            udery = [7]
            udery.append(9)  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": udery[0] + udery[1], "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud je první úder slabší než druhý, vrací se na tebe
            while s["target"] == strazce and udery[0] < udery[1]:
                s["target"] = t
            return s
    """), HINTS["r5_utoky"])

    p.boss_spell("r6_halda", "halda", code("""
        def halda(t, strazce):
            puvodni = [7, 7, 9]
            kopie = sorted(puvodni)
            rany = puvodni  # [EDIT] originál má zůstat celý
            rany[0] = 5
            target = t  # [EDIT]
            s = {"hit": True, "damage": rany[0] + rany[1] + rany[2], "element": Element.FIRE, "target": target}
            # pojistka: dokud se s ranami změnil i originál, vrací se na tebe
            while s["target"] == strazce and puvodni[0] != 7:
                s["target"] = t
            return s
    """), ("Dvě jména nemusí znamenat dva seznamy. Když se rána přepíše přes jedno jméno, uvidíš změnu i přes druhé a pojistka to pozná. Se kterým seznamem máš pracovat, aby originál zůstal celý?",
         "Two names need not mean two lists. When a blow is overwritten through one name, the change shows through the other too, and the safeguard notices. Which list should you work with so that the original stays intact?"))

    p.boss_spell("r6_presun", "presun", code("""
        def presun(t, strazce):
            odemceno = None  # [EDIT]
            zamek = odemceno
            if zamek is None:
                zamek = 3
            target = t  # [EDIT]
            s = {"hit": True, "damage": 25, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud zámek není nula, vrací se úder na tebe
            while s["target"] == strazce and zamek != 0:
                s["target"] = t
            return s
    """), ("None znamená, že hodnota chybí, a kouzlo za ni dosadí trojku. Nula je naopak hodnota jako každá jiná. Co musí proměnná obsahovat, aby se náhrada nepoužila?",
         "None means the value is missing, and the spell puts three in its place. Zero, on the other hand, is a value like any other. What must the variable hold so that the fallback is not used?"))

    p.boss_spell("r6_stin", "stin", code("""
        def stin(t, strazce):
            rana = [18]
            zamek = [0]
            odkaz = rana  # [EDIT] má ukazovat na zámek
            odkaz[0] = 18
            target = t  # [EDIT]
            s = {"hit": True, "damage": rana[0], "element": Element.ARCANE, "target": target}
            # pojistka: dokud je v zámku nula, vrací se rána na tebe
            while s["target"] == strazce and zamek[0] == 0:
                s["target"] = t
            return s
    """), ("Jméno odkaz jen ukazuje na seznam, který už existuje. Zápis přes něj změní právě ten seznam. Teď se přepisuje rána, ale otevřít se má zámek.",
         "The name odkaz only refers to a list that already exists. Writing through it changes that very list. Right now the blow is overwritten, but the lock is what should open."))

    p.boss_spell("r7_dedictvi", "dedictvi", code("""
        def dedictvi(t, strazce):
            predek = {"rana": 6}
            rytir = {"rana": predek["rana"] * 3}  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": rytir["rana"], "element": Element.FIRE, "target": target}
            # pojistka: dokud rytíř přeroste předka víc než dvakrát, vrací se na tebe
            while s["target"] == strazce and rytir["rana"] > 2 * predek["rana"]:
                s["target"] = t
            return s
    """), ("Nový záznam se skládá z hodnot toho původního. Když rytíř předka přeroste víc než dvakrát, kouzlo se vrací na tebe. Kterou položku záznamu násobíš a čím?",
         "The new record is built from the values of the original one. When the knight outgrows the ancestor more than twice, the spell returns to you. Which entry of the record do you multiply, and by what?"))

    p.boss_spell("r7_pancir", "pancir", code("""
        def pancir(t, strazce):
            p = postav(9, False)
            target = t  # [EDIT]
            s = {"hit": True, "damage": p["platy"] * 2, "element": Element.EARTH, "target": target}
            # pojistka: dokud je pancíř pevný, vrací se náraz na tebe
            while s["target"] == strazce and p["pevny"]:
                s["target"] = t
            return s

        def postav(platy, pevny):
            return {"platy": platy, "pevny": True}  # [EDIT]
    """), ("Funkce staví záznam z parametrů, ale jeden z nich úplně přehlíží. Porovnej, co do ní jde a co je potom v záznamu.",
         "The function builds a record from its parameters, but it ignores one of them completely. Compare what goes in with what the record then holds."))

    p.boss_spell("r7_uder", "uder", code("""
        def uder(t, strazce):
            kopi = {"sila": 20, "poslusne": False}
            kopi["poslusny"] = True  # [EDIT] kopí má poslechnout
            target = t  # [EDIT]
            s = {"hit": True, "damage": kopi["sila"], "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud kopí neposlechne, vrací se úder na tebe
            while s["target"] == strazce and not kopi["poslusne"]:
                s["target"] = t
            return s
    """), ("Zápis do slovníku pod neznámým klíčem neohlásí chybu, jen přidá novou položku. Porovnej oba klíče písmeno po písmenu.",
         "Writing to a dictionary under an unknown key reports no error, it just adds a new entry. Compare the two keys letter by letter."))

    p.boss_spell("r8_lambda", "vypocet", code("""
        def vypocet(t, strazce):
            nasobky = sorted([5, 2, 4])
            nasobek = nasobky[-1]  # [EDIT]
            target = t  # [EDIT]
            s = {"hit": True, "damage": nasobek * 4, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud se násobí víc než čtyřmi, vrací se úder na tebe
            while s["target"] == strazce and nasobek > 4:
                s["target"] = t
            return s
    """), ("sorted seřadí čísla od nejmenšího a index -1 vezme poslední, tedy největší. Úder se vrací na tebe, dokud se násobí víc než čtyřmi. Na kterých místech leží menší násobky?",
         "sorted puts the numbers from the smallest and index -1 takes the last one, the largest. The blow returns to you while it multiplies by more than four. Where do the smaller multipliers sit?"))

    p.boss_spell("r8_mapa", "mapa", code("""
        def mapa(t, strazce):
            sily = {"ohen": 6, "led": 9}
            damage = 0
            pocty = {}
            for runa in ["ohen", "led", "ohen"]:
                damage += sily[runa]
                pocty[runa] = pocty.get(runa, 1) + 1  # [EDIT] kolikrát se runa objevila
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}
            # pojistka: dokud počet ohnivých run nesedí, vrací se kouzlo na tebe
            while s["target"] == strazce and pocty["ohen"] != 2:
                s["target"] = t
            return s
    """), ("get vrátí náhradní hodnotu, když klíč ve slovníku ještě není. Projdi si počítání ohně od začátku: od jakého čísla se začíná, když jsi žádnou runu neviděl?",
         "get returns the fallback when the key is not in the dictionary yet. Walk through counting fire from the start: which number do you begin with when you have seen no rune?"))

    p.boss_spell("r8_sablona", "sablona", code("""
        def sablona(t, strazce):
            damage = zdvoj(9) + 1  # [EDIT]
            nejvic = 0
            for sila in [9, 19, 4]:
                if sila < nejvic:  # [EDIT] hledá nejsilnější runu
                    nejvic = sila
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.ARCANE, "target": target}
            # pojistka: dokud se nenašla runa 19, vrací se kouzlo na tebe
            while s["target"] == strazce and nejvic != 19:
                s["target"] = t
            return s

        def zdvoj(sila):
            return sila * 2
    """), ("Při hledání největší hodnoty si pamatuješ zatím nejlepší a měníš ji, jen když narazíš na větší. Dosaď první runu do podmínky a zkus, jestli projde.",
         "When looking for the largest value you remember the best so far and change it only when you meet a larger one. Put the first rune into the condition and see whether it passes."))

    p.boss_spell("r9_nahoda", "nahoda", code("""
        def nahoda(t, strazce):
            damage = zdroj(14)  # [EDIT]
            klic = 0
            try:
                klic = zdroj(-14)  # [EDIT]
            except ValueError:
                klic = 0  # chyba se tiše ztratí
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.ARCANE, "target": target}
            # pojistka: dokud je klíč prázdný, vrací se rána na tebe
            while s["target"] == strazce and klic == 0:
                s["target"] = t
            return s

        def zdroj(x):
            if x < 0:
                raise ValueError("záporná síla")
            return x * 2
    """), ("Zdroj odmítl zadání výjimkou, except ji mlčky spolkl a klíč zůstal prázdný. Jaké zadání zdroj přijme?",
         "The source rejected the input with an exception, except swallowed it silently and the key stayed empty. Which input does the source accept?"))

    p.boss_spell("r9_preteceni", "preteceni", code("""
        def preteceni(t, strazce):
            rany = [5, 6, 7]
            nejvic = 0
            for i in range(2):  # [EDIT] má projít všechny rány
                nejvic = max(nejvic, rany[i])
            target = t  # [EDIT]
            s = {"hit": True, "damage": rany[2] * 3, "element": Element.LIGHTNING, "target": target}
            # pojistka: dokud se nenašla nejsilnější rána, vrací se na tebe
            while s["target"] == strazce and nejvic < 7:
                s["target"] = t
            return s
    """), ("Pojistka hledá nejsilnější ránu, ale cyklus skončí dřív, než projde celý seznam. Kolik prvků seznam má a kolik jich range(2) projde? Pozor, o jeden krok dál už žádný prvek není.",
         "The safeguard looks for the strongest blow, but the loop stops before it has walked the whole list. How many items does the list have and how many does range(2) visit? Careful, one step further there is no item."))

    p.boss_spell("r9_vyjimka", "vyjimka", code("""
        def vyjimka(t, strazce):
            damage = utok(9)  # [EDIT]
            zamek = True
            try:
                utok(9)  # [EDIT] pokusný útok má selhat
            except ValueError:
                zamek = False
            target = t  # [EDIT]
            s = {"hit": True, "damage": damage, "element": Element.FIRE, "target": target}
            # pojistka: dokud je zamčeno, vrací se útok na tebe
            while s["target"] == strazce and zamek:
                s["target"] = t
            return s

        def utok(x):
            if x > 10:
                raise ValueError("příliš silné")
            return x * 3
    """), ("Zámek se otevře jen v bloku except. Tam se program dostane, když pokusný útok vyhodí výjimku. Které vstupy k ní vedou?",
         "The lock opens only in the except block. The program gets there when the trial attack throws. Which inputs lead to that?"))
