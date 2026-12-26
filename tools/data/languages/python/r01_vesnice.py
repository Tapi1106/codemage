"""Python, oblast 1: Vesnice Proměnných. Jména hodnot, int a float, /, //, %, f-string a první funkce s return."""
from kit import code, hide, show


def fill(py):
    zustatek = (("Zbytek dřeva", "Wood left over"), code("""
        def drevo(nasbirano, spaleno):
            zustalo = nasbirano - spaleno
            return zustalo
    """), ("Jméno zustalo pojmenuje výsledek odčítání a return ho vrátí ven z funkce. Pro 9 a 4 vyjde 5.",
           "The name zustalo holds the result of the subtraction and return hands it out of the function. For 9 and 4 the result is 5."))
    deleni = (("Látka na pláště", "Cloth for cloaks"), code("""
        def latka(lokty):
            print(lokty / 4)
            print(lokty // 4)
            print(lokty % 4)
    """), ("Pro 14 loktů se vypíše 3.5, potom 3 celé pláště a zbytek 2.",
           "For 14 yards it prints 3.5, then 3 whole cloaks and the remainder 2."))
    zbytek = (("Den v týdnu", "Day of the week"), code("""
        def den(uplynulo):
            return uplynulo % 7
    """), ("Dny číslujeme od nuly. Po devíti dnech je den číslo 2, protože jeden celý týden se nepočítá.",
           "Days are counted from zero. After nine days it is day number 2, because the one full week is dropped."))
    stitek = (("Štítek na bednu", "A label for a crate"), code("""
        def stitek(kusy, druh):
            return f"{druh}: {kusy * 2} ks"
    """), ("Text s f před uvozovkami dosadí to, co je ve složených závorkách. Pro 3 a mrkev vznikne mrkev: 6 ks.",
           "A text with f before the quotes fills in whatever is inside the braces. For 3 and mrkev it gives mrkev: 6 ks."))

    py.blanks("r1_q01", "elder", ("Vesnická pokladnice", "The village treasury"),
        ("V pokladnici leží zlaťáky v truhle a další v měšci. Kouzlo, které je počítá, má díru. "
         "Zápisem = uložíš hodnotu pod jméno: celkem bude součet obou hromádek. Doplň místo ____ znaménko.",
         "Gold coins lie in the chest and more in the purse. The spell that counts them has a hole. "
         "Writing = stores a value under a name: celkem will hold the sum of both piles. Fill the ____ with an operator."),
        entry="poklad",
        starter=code("""
            def poklad(v_truhle, v_mesci):
                celkem = v_truhle ____ v_mesci
                return celkem
        """),
        solution=code("""
            def poklad(v_truhle, v_mesci):
                celkem = v_truhle + v_mesci
                return celkem
        """),
        tests=[show([7, 3], 10), show([12, 5], 17), hide([0, 0], 0, "prázdná pokladnice"), hide([0, 9], 9, "prázdná truhla")],
        hints=[("Chceš vědět, kolik mincí je dohromady.", "You want to know how many coins there are altogether."),
               ("Dvě hromádky mincí spojíš stejně jako dvě čísla v matematice.", "You join two piles of coins just like two numbers in maths.")],
        scene=("Stařešina otevře pokladnici a napočítá {result} zlaťáků.", "The elder opens the treasury and counts {result} coins.",
               "Stařešina počítá… {result}? „Kam se poděl zbytek?“", "The elder counts… {result}? “Where did the rest go?”"),
        similar=zustatek)

    py.demo("r1_e1", "teacher", ("Ukázka: jak počítá magie", "Demo: how magic counts"),
        ("Učitel ti ukáže tři druhy dělení. / dělí přesně a vrací desetinné číslo, // vrací jen celé díly "
         "a % vrací, co zbylo. f před uvozovkami vloží hodnotu do textu. Spusť ukázku, změň čísla a spusť znovu.",
         "The teacher shows you three kinds of division. / divides exactly and gives a decimal number, // gives only "
         "whole parts and % gives what is left. An f before the quotes puts a value into text. Run it, change the numbers and run it again."),
        code("""
            print(7 / 2)
            print(7 // 2)
            print(7 % 2)

            pul = 7 / 2
            print(pul)
            print(f"Polovina ze sedmi je {pul}.")
        """))

    py.predict("r1_e2", "teacher", ("Předpověz: dělení", "Predict: division"),
        ("Co vypíše tohle kouzlo? Napiš oba řádky výpisu přesně tak, jak se objeví.",
         "What does this spell print? Write both output lines exactly as they appear."),
        code("""
            cele = 7 // 2
            presne = 7 / 2
            print(cele)
            print(presne)
        """), "3\n3.5",
        hints=[("Dvě lomítka a jedno lomítko dávají různé výsledky.", "Two slashes and one slash give different results."),
               ("// zahodí část za desetinnou tečkou, / ji nechá.", "// drops the part after the point, / keeps it.")])

    py.modify("r1_e3", "teacher", ("Uprav: průměr", "Modify: the average"),
        ("Průměr 3 a 4 má být 3,5, ale kouzlo vrací 3. Uprav dělení, ať výsledek zachová i desetinnou část. "
         "Výsledek může být celé číslo i s .0 na konci.",
         "The average of 3 and 4 should be 3.5, but the spell returns 3. Change the division so the fraction is kept. "
         "The result may end in .0 even for whole numbers."),
        entry="prumer",
        starter=code("""
            def prumer(a, b):
                return (a + b) // 2
        """),
        solution=code("""
            def prumer(a, b):
                return (a + b) / 2
        """),
        tests=[show([3, 4], 3.5), show([2, 2], 2.0), hide([-1, 2], 0.5, "záporné číslo"), hide([0, 0], 0.0, "dvě nuly")],
        hints=[("Které z dělení z ukázky nechá desetinnou část?", "Which division from the demo keeps the fraction?"),
               ("Závorky kolem součtu nech být, měň jen znak dělení.", "Keep the parentheses around the sum and change only the division sign.")],
        similar=deleni)

    py.blanks("r1_e4", "teacher", ("Doplň: zbytky lektvarů", "Fill in: leftover potions"),
        ("Lektvary se balí po čtyřech. Kolik jich po zabalení zbude? K tomu jeden navíc dostaneš od učitele. "
         "Doplň oba operátory: první zjistí zbytek, druhý přičte jedničku k proměnné.",
         "Potions are packed in fours. How many are left after packing? The teacher gives you one more. "
         "Fill in both operators: the first finds the remainder, the second adds one to the variable."),
        entry="zbyde",
        starter=code("""
            def zbyde(kusy):
                zbytek = kusy ____ 4
                zbytek ____ 1
                return zbytek
        """),
        solution=code("""
            def zbyde(kusy):
                zbytek = kusy % 4
                zbytek += 1
                return zbytek
        """),
        tests=[show([10], 3), show([8], 1), hide([3], 4, "méně než jedna krabice"), hide([0], 1, "žádné lektvary")],
        hints=[("Zbytek po dělení má vlastní znak, dělení samo ho nedá.", "The remainder has its own sign, plain division does not give it."),
               ("Zápis x += 2 znamená x = x + 2.", "Writing x += 2 means x = x + 2.")],
        similar=zbytek)

    py.parsons("r1_e5", "teacher", ("Seřaď: účet s poplatkem", "Order: a bill with a fee"),
        ("Cena za kusy plus poplatek 2 zlaťáky. Funkce vrátí text ve tvaru Celkem 17 zl. "
         "Seřaď řádky, dva jsou falešné.",
         "The price for the items plus a fee of 2 gold. The function returns text like Celkem 17 zl. "
         "Put the lines in order, two of them are fakes."),
        entry="celkem",
        lines=["def celkem(kusy, cena):", "    suma = kusy * cena", "    suma += 2", '    return f"Celkem {suma} zl."'],
        distractors=["    suma = 2", '    return f"Celkem {kusy} zl."'],
        tests=[show([3, 5], "Celkem 17 zl."), show([0, 4], "Celkem 2 zl."), hide([10, 10], "Celkem 102 zl.", "velký nákup")],
        hints=[("Nejdřív spočítej cenu, až potom k ní přidávej poplatek.", "First work out the price, only then add the fee."),
               ("Falešné řádky ztratí cenu, nebo vypíšou počet kusů místo částky.", "The fake lines lose the price or print the number of items instead of the total.")],
        similar=stitek)

    py.write("r1_q02", "merchant", ("Poctivá cena", "A fair price"),
        ("Obchodník prodává jablka po kusech. Napiš funkci, která spočítá cenu za všechny kusy. "
         "Hodnoty, které dostaneš, jsou v závorce za jménem funkce. Výsledek pošli zpět příkazem return.",
         "The merchant sells apples by the piece. Write a function that works out the price of all of them. "
         "The values you get are in the parentheses after the function name. Send the result back with return."),
        entry="cena",
        starter=code("""
            def cena(kusy, za_kus):
                celkem = 0
                return celkem
        """),
        solution=code("""
            def cena(kusy, za_kus):
                celkem = kusy * za_kus
                return celkem
        """),
        tests=[show([3, 5], 15), show([2, 4], 8), hide([0, 9], 0, "nic nekupuje"), hide([7, 4], 28)],
        hints=[("Za tři jablka zaplatíš cenu jednoho třikrát.", "For three apples you pay the price of one three times."),
               ("Násobí se hvězdičkou. Výpočet patří místo nuly.", "Multiplication uses an asterisk. The calculation goes in place of the zero.")],
        scene=("{0} jablek na pultě: obchodník napíše na ceduli {result} zl.", "{0} apples on the stall: the merchant writes {result} gold.",
               "Obchodník napíše {result} zl. a chytá se za hlavu: „Tím bych zkrachoval!“", "The merchant writes {result} gold: “That would ruin me!”"),
        similar=zustatek)

    py.write("r1_q03", "smith", ("Dva stejné pruty", "Two equal bars"),
        ("Kovář má dva pruty železa a chce z nich ukout dva stejně dlouhé. Sečti obě délky a rozděl napůl. "
         "Měří v celých pídích, půlku navíc odsekne. Pozor, nejdřív se musí sčítat a teprve potom dělit.",
         "The smith has two iron bars and wants to forge two of equal length. Add both lengths and split in half. "
         "The smith measures in whole spans and cuts off an extra half. Mind that the adding must happen before the dividing."),
        entry="prumer",
        starter=code("""
            def prumer(a, b):
                delka = 0
                return delka
        """),
        solution=code("""
            def prumer(a, b):
                delka = (a + b) // 2
                return delka
        """),
        tests=[show([4, 8], 6), show([10, 4], 7), hide([7, 8], 7, "lichý součet"), hide([0, 0], 0, "žádné železo")],
        hints=[("Dělení má přednost před sčítáním, závorky to otočí.", "Division happens before addition, parentheses change that."),
               ("Celé díly bez zlomku vrací // .", "// returns whole parts without a fraction.")],
        scene=("Kovář přeložil pruty, oba teď mají {result} pídí.", "The smith reforged the bars, both are now {result} spans long.",
               "Kovář měří… {result} pídí? „Jeden prut je pořád kratší!“", "The smith measures… {result} spans? “One bar is still shorter!”"),
        similar=deleni)

    py.fix("r1_q04", "baker", ("Půl bochníku", "Half a loaf"),
        ("Pekař dělí těsto napůl, ale z 5 kilo mu vyjdou 2 místo 2,5. Někdo do receptu přidal int(), "
         "který ukousne všechno za desetinnou tečkou. Oprav recept.",
         "The baker splits the dough in half, but 5 kilos give 2 instead of 2.5. Someone added int() to the recipe, "
         "and it bites off everything after the decimal point. Fix the recipe."),
        entry="polovina",
        starter=code("""
            def polovina(testo):
                return int(testo / 2)
        """),
        solution=code("""
            def polovina(testo):
                return testo / 2
        """),
        tests=[show([5], 2.5), show([4], 2.0), hide([7], 3.5, "liché množství"), hide([0], 0.0, "žádné těsto")],
        hints=[("Dělení / samo vrací desetinné číslo.", "The / division already gives a decimal number."),
               ("Stačí smazat převod na celé číslo i s jeho závorkami.", "Just delete the conversion to a whole number along with its parentheses.")],
        scene=("Z {0} kilo těsta upekl pekař dva bochníky po {result} kilech.", "From {0} kilos of dough the baker bakes two loaves of {result} kilos.",
               "Bochníky mají po {result} kilech… a kus těsta upadl na zem.", "The loaves weigh {result} kilos each… and a lump of dough fell on the floor."),
        similar=deleni)

    py.predict("r1_q05", "villager", ("Vejce do košíků", "Eggs into baskets"),
        ("Vesničanka počítá vejce do košíků po třech. Co vypíše tohle kouzlo? Napiš přesně všechny řádky.",
         "The villager counts eggs into baskets of three. What does this spell print? Write all lines exactly."),
        code("""
            vejce = 14
            do_kosiku = 3
            print(vejce // do_kosiku)
            print(vejce % do_kosiku)
            print(f"zbylo {vejce % do_kosiku}")
        """), "4\n2\nzbylo 2",
        hints=[("Nejdřív spočítej, kolik košíků se naplní celých.", "First count how many baskets get filled completely."),
               ("Ve třetím řádku se text před závorkou vypíše tak, jak je.", "In the third line the text before the braces is printed as it is.")],
        similar=zbytek)

    py.puzzle("r1_q06", "well", ("Zámek studny", "The well lock"),
        ("Na roubení studny je kolo s deseti zuby číslovanými 0 až 9. Začíná na nule a po desátém kroku je zase na nule. "
         "Mříž se otevře, jen když kouzlo vrátí zub, na kterém se kolo po zadaném počtu kroků zastaví.",
         "On the well is a wheel with ten teeth numbered 0 to 9. It starts at zero and after ten steps it is back at zero. "
         "The grate opens only when the spell returns the tooth where the wheel stops after the given number of steps."),
        entry="otevri",
        starter=code("""
            def otevri(kroky):
                zuby = 10
                return kroky
        """),
        solution=code("""
            def otevri(kroky):
                zuby = 10
                return kroky % zuby
        """),
        tests=[show([13], 3), show([8], 8), hide([10], 0, "přesně jedna otáčka"), hide([0], 0, "bez pohybu"), hide([127], 7, "mnoho otáček")],
        hints=[("Po celé otáčce jsi na stejném zubu jako na začátku.", "After a full turn you are on the same tooth as at the start."),
               ("Zajímá tě, co zbude po všech celých otáčkách.", "You care about what is left after all the full turns.")],
        scene=("Kolo udělá {0} kroků, zapadne na zub {result} a mříž se otevře.", "The wheel makes {0} steps, locks on tooth {result} and the grate opens.",
               "Kolo skončí na zubu {result} a mříž se jen zachvěje.", "The wheel ends on tooth {result} and the grate only shudders."),
        similar=zbytek)

    py.hack("r1_q08", "teacher", ("Cvičný hack", "Practice hack"),
        ("Učitel na tebe sešle cvičné kouzlo s damage = 10. Uprav ho tak, aby tě nezranilo. "
         "Smíš měnit jen řádky označené [EDIT]. Bonus: zkus kouzlo odrazit zpátky na učitele!",
         "The teacher casts a practice spell with damage = 10. Change it so it does not hurt you. "
         "You may only change the lines marked [EDIT]. Bonus: try to reflect it back at the teacher!"),
        "cvicne",
        code("""
            def cvicne(t, ucitel):
                damage = 10   # [EDIT]
                target = t    # [EDIT]
                return {"hit": True, "damage": damage, "element": Element.ARCANE, "target": target}
        """),
        code("""
            def cvicne(t, ucitel):
                damage = 0    # [EDIT]
                target = t    # [EDIT]
                return {"hit": True, "damage": damage, "element": Element.ARCANE, "target": target}
        """),
        hints=[("Kouzlo ti nic neudělá, když má nulovou sílu.", "A spell with no power does nothing to you."),
               ("Na odražení by cílem musel být někdo jiný než ty.", "To reflect it, the target would have to be someone other than you.")])

    py.write("r1_q09", "guard", ("Opakování: Večer na trhu", "Review: evening market"),
        ("Před výpravou za Strážcem Typů ti strážný dá poslední zkoušku. Jablko stojí 3 zlaťáky, hruška 4. "
         "Zlato z prodeje se rozdělí rovným dílem mezi 3 kupce. Vrať, kolik zlaťáků zbude v pokladně.",
         "Before you set out for the Keeper of Types, the guard gives you a last test. An apple costs 3 gold, a pear 4. "
         "The gold from the sale is split evenly among 3 buyers. Return how many coins stay in the chest."),
        entry="pokladna",
        starter=code("""
            def pokladna(jablka, hrusky):
                trzba = 0
                return trzba
        """),
        solution=code("""
            def pokladna(jablka, hrusky):
                trzba = jablka * 3 + hrusky * 4
                return trzba % 3
        """),
        tests=[show([2, 1], 1), show([3, 3], 0), hide([5, 2], 2), hide([0, 0], 0, "nic neprodáno")],
        hints=[("Nejdřív spočítej celou tržbu z obou druhů ovoce.", "First work out the whole takings from both kinds of fruit."),
               ("Po rozdělení mezi tři tě zajímá jen to, co se rozdělit nedá.", "After splitting between three you only care about what cannot be split.")],
        scene=("Prodalo se {0} jablek. Po rozdělení cinkly do pokladny {result} zl.", "{0} apples sold. After the split {result} gold clinks into the chest.",
               "Strážný přepočítává pokladnu… {result} zl.? „Tady něco nesedí!“", "The guard recounts… {result} gold? “Something's off!”"),
        similar=zbytek)

    py.write("r1_road_lanterns", "road_mender", ("Světla na východní cestě", "Lights on the east road"),
        ("Cestářka doplňuje olej do luceren. Každá lucerna spotřebuje za noc stejnou dávku. "
         "Vrať, kolik oleje je potřeba pro všechny lucerny na daný počet nocí.",
         "The road mender fills the lanterns with oil. Every lantern burns the same amount each night. "
         "Return how much oil all the lanterns need for the given number of nights."),
        entry="olej",
        starter=code("""
            def olej(lucerny, davka, noci):
                spotreba = 0
                return spotreba
        """),
        solution=code("""
            def olej(lucerny, davka, noci):
                spotreba = lucerny * davka * noci
                return spotreba
        """),
        tests=[show([4, 3, 1], 12), show([6, 2, 3], 36), hide([0, 7, 2], 0, "žádné lucerny"), hide([5, 4, 0], 0, "žádná noc")],
        hints=[("Nejdřív si spočítej spotřebu za jednu noc.", "First work out the use for one night."),
               ("Každou další noc přibude stejné množství.", "Every further night adds the same amount.")],
        similar=zustatek)

    py.write("r1_shrine_ward", "field_keeper", ("Ochrana polní svatyně", "The field shrine ward"),
        ("Ochrana svatyně drží, pokud síla dosáhne požadovaného minima, i když je přesně stejná. "
         "Porovnání se zapisuje >= (větší nebo rovno) a samo dá True, nebo False. Ten výsledek vrať.",
         "The shrine ward holds when the power reaches the required minimum, even when it is exactly equal. "
         "A comparison is written >= (greater than or equal) and itself gives True or False. Return that result."),
        entry="drzi",
        starter=code("""
            def drzi(sila, minimum):
                return False
        """),
        solution=code("""
            def drzi(sila, minimum):
                return sila >= minimum
        """),
        tests=[show([5, 6], False), show([6, 6], True), hide([10, 4], True, "přebytek síly"), hide([0, 1], False, "bez síly")],
        hints=[("Porovnání můžeš napsat přímo za return.", "You can write the comparison right after return."),
               ("Přesná shoda stačí, proto nestačí samotné >.", "An exact match is enough, so a plain > will not do.")])

    py.parsons("r1_v1", "guard", ("Rozsypaný rozkaz", "A scattered order"),
        ("Strážnému vítr rozfoukal rozkaz: na hlídce jsou strážní a pak k nim přijdou posily. "
         "Funkce má vrátit, kolik jich bude dohromady. Seřaď řádky, dva jsou falešné.",
         "The wind scattered the guard's order: there are guards on watch and then reinforcements arrive. "
         "The function must return how many there are altogether. Put the lines in order, two are fakes."),
        entry="hlidka",
        lines=["def hlidka(strazni, posily):", "    celkem = strazni", "    celkem += posily", "    return celkem"],
        distractors=["    celkem = posily", "    return strazni"],
        tests=[show([4, 2], 6), show([1, 6], 7), hide([0, 0], 0, "prázdná hlídka"), hide([7, 0], 7, "bez posil")],
        hints=[("Proměnná se musí nejdřív založit, teprve pak se k ní dá přičítat.", "A variable must be created before anything can be added to it."),
               ("Falešné řádky by zapomněly na jednu z obou skupin.", "The fake lines would forget one of the two groups.")],
        similar=zustatek)

    py.fix("r1_v2", "guard", ("Hlídka bez čísla", "A watch without a number"),
        ("Na prázdnou hlídku mají přijít dvě skupiny vojáků, ale kouzlo se rozpadne. "
         "Proměnná vojaci nemá žádnou počáteční hodnotu, takže k ní není co přičíst. Oprav to.",
         "Two groups of soldiers are meant to join an empty watch, but the spell falls apart. "
         "The variable vojaci has no starting value, so there is nothing to add to. Fix it."),
        entry="posila",
        starter=code("""
            def posila(prvni, druha):
                vojaci += prvni
                vojaci += druha
                return vojaci
        """),
        solution=code("""
            def posila(prvni, druha):
                vojaci = 0
                vojaci += prvni
                vojaci += druha
                return vojaci
        """),
        tests=[show([3, 0], 3), show([2, 5], 7), hide([0, 0], 0, "nikdo nepřišel")],
        hints=[("Hlídka je na začátku prázdná. Kolik v ní je vojáků?", "The watch starts empty. How many soldiers are in it?"),
               ("Jméno musí dostat hodnotu dřív, než ho poprvé použiješ.", "A name needs a value before you use it for the first time.")])

    py.predict("r1_c1", "baker", ("Pekařovy cedulky", "The baker's labels"),
        ("Pekař píše na pytle písmeno a počet. Co vypíše jeho kouzlo? Opiš oba řádky přesně.",
         "The baker writes a letter and a count on sacks. What does the spell print? Copy both lines exactly."),
        code("""
            pismeno = "B"
            pocet = 3
            pocet = pocet + 1
            print(pismeno)
            print(f"{pismeno}-{pocet * 2}")
        """), "B\nB-8",
        hints=[("Nové přiřazení použije starou hodnotu a jméno dostane novou.", "A new assignment uses the old value and gives the name a new one."),
               ("Pomlčka je mimo složené závorky, vypíše se tak, jak je.", "The dash is outside the braces, so it is printed as it is.")],
        similar=stitek)

    py.concepts({
        "r1_q01": ["variables"], "r1_q02": ["variables"], "r1_q03": ["integer_division", "variables"],
        "r1_q04": ["integer_division"], "r1_q05": ["modulo", "integer_division", "py_fstrings"], "r1_q06": ["modulo"],
        "r1_q08": ["variables"], "r1_q09": ["modulo", "variables"],
        "r1_e1": ["integer_division", "modulo", "py_fstrings"], "r1_e2": ["integer_division"],
        "r1_e3": ["integer_division"], "r1_e4": ["modulo", "variables"], "r1_e5": ["py_fstrings", "variables"],
        "r1_v1": ["variables"], "r1_v2": ["variables"], "r1_c1": ["py_fstrings", "variables"],
        "r1_road_lanterns": ["variables"], "r1_shrine_ward": ["variables"],
    })

    # ---- malé úlohy polních úkolů
    py.field(1, ("Z peněz něco utratíš. Vrať, kolik zbude.", "You spend some of your money. Return what is left."),
        entry="zbyle",
        starter="def zbyle(penize, utraceno):\n    return penize + utraceno\n",
        solution="def zbyle(penize, utraceno):\n    return penize - utraceno\n",
        tests=[show([10, 3], 7), show([8, 8], 0), hide([25, 0], 25)])
    py.field(1, ("Vrať přesný průměr tří čísel.", "Return the exact average of three numbers."),
        entry="prumer_tri",
        starter="def prumer_tri(a, b, c):\n    return a + b + c / 3\n",
        solution="def prumer_tri(a, b, c):\n    return (a + b + c) / 3\n",
        tests=[show([3, 4, 5], 4.0), show([1, 1, 2], 4 / 3), hide([0, 0, 0], 0.0)])
    py.field(1, ("Do krabice se vejde šest kusů. Vrať počet plných krabic.", "A box holds six items. Return the number of full boxes."),
        entry="krabice",
        starter="def krabice(kusy):\n    return kusy / 6\n",
        solution="def krabice(kusy):\n    return kusy // 6\n",
        tests=[show([14], 2), show([18], 3), hide([5], 0), hide([0], 0)])
    py.field(1, ("Věci se balí po pěti. Vrať, kolik jich zbude mimo balíky.", "Items are packed in fives. Return how many are left over."),
        entry="navic",
        starter="def navic(kusy):\n    return kusy // 5\n",
        solution="def navic(kusy):\n    return kusy % 5\n",
        tests=[show([13], 3), show([10], 0), hide([4], 4)])
    py.field(1, ("Text má obsahovat skutečný počet, ne jméno v závorkách. Oprav ho.", "The text must contain the real count, not the name in braces. Fix it."),
        entry="hlaska",
        starter='def hlaska(pocet):\n    return "Máš {pocet} mincí."\n',
        solution='def hlaska(pocet):\n    return f"Máš {pocet} mincí."\n',
        tests=[show([5], "Máš 5 mincí."), show([12], "Máš 12 mincí."), hide([0], "Máš 0 mincí.")])
    py.field(1, ("Doplň znaménko: spočítej celkový počet minut z hodin a minut.", "Fill in the operator: total minutes from hours and minutes."),
        entry="minuty_celkem",
        starter="def minuty_celkem(hodiny, minuty):\n    return hodiny * 60 ____ minuty\n",
        solution="def minuty_celkem(hodiny, minuty):\n    return hodiny * 60 + minuty\n",
        tests=[show([1, 15], 75), show([0, 9], 9), hide([2, 0], 120)])
    py.field(1, ("Vrať poslední číslici nezáporného čísla.", "Return the last digit of a non-negative number."),
        entry="posledni",
        starter="def posledni(cislo):\n    return cislo // 10\n",
        solution="def posledni(cislo):\n    return cislo % 10\n",
        tests=[show([347], 7), show([50], 0), hide([8], 8)])
    py.field(1, ("Zisk je tržba bez nákladů. Oprav výpočet.", "Profit is the takings without the costs. Fix the calculation."),
        entry="zisk",
        starter="def zisk(trzba, naklady):\n    vysledek = naklady - trzba\n    return vysledek\n",
        solution="def zisk(trzba, naklady):\n    vysledek = trzba - naklady\n    return vysledek\n",
        tests=[show([20, 5], 15), show([3, 9], -6), hide([7, 7], 0)])
    py.field(1, ("K ceně za všechny kusy se má poplatek přičíst, ne ji nahradit.", "The fee must be added to the price of all items, not replace it."),
        entry="ucet",
        starter="def ucet(kusy, cena, poplatek):\n    celkem = kusy * cena\n    celkem = poplatek\n    return celkem\n",
        solution="def ucet(kusy, cena, poplatek):\n    celkem = kusy * cena\n    celkem += poplatek\n    return celkem\n",
        tests=[show([3, 4, 2], 14), show([1, 9, 1], 10), hide([0, 5, 3], 3)])
    py.field(1, ("Vrať čas jako text hodin a zbylých minut, třeba 2 h 5 min.", "Return the time as text in hours and leftover minutes, such as 2 h 5 min."),
        entry="cas",
        starter='def cas(minuty):\n    return f"{minuty // 60} h {minuty // 60} min"\n',
        solution='def cas(minuty):\n    return f"{minuty // 60} h {minuty % 60} min"\n',
        tests=[show([125], "2 h 5 min"), show([60], "1 h 0 min"), hide([59], "0 h 59 min")])
    py.field(1, ("Jeden kus si necháš a zbytek rozdělíš mezi tři. Vrať celé díly.", "You keep one item and split the rest between three. Return whole shares."),
        entry="podil",
        starter="def podil(kusy):\n    return kusy - 1 // 3\n",
        solution="def podil(kusy):\n    return (kusy - 1) // 3\n",
        tests=[show([10], 3), show([7], 2), hide([1], 0)])
