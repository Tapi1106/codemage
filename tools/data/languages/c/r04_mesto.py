"""C, oblast 4: Funkcionální Město. Prototypy, předání hodnotou, static, rozsah platnosti a rekurze."""
from kit import code, hide, io, rule, show

NO_LOOPS = rule(r"\b(for|while|do|goto)\b", "Vyřeš to bez cyklu, funkce ať volá sama sebe.", "Solve it without a loop: let the function call itself.")


def fill(c):
    c.demo("r4_d1", "librarian", ("Ukázka: prototyp a kopie", "Demo: prototype and copy"),
        ("Spusť program. Řádek nad main je prototyp: slíbí, že funkce existuje, a tělo může být až dole. Sleduj taky, že funkce dostane jen kopii čísla.",
         "Run the program. The line above main is a prototype: it promises the function exists and its body may come later. Notice too that the function only gets a copy of the number."),
        code(r"""
            #include <stdio.h>

            int pridej_stranku(int stran);

            int main(void) {
                int kniha = 100;
                int nova = pridej_stranku(kniha);
                printf("puvodni %d\n", kniha);
                printf("nova %d\n", nova);
                return 0;
            }

            int pridej_stranku(int stran) {
                stran = stran + 1;
                return stran;
            }
        """))

    c.program("r4_program", None, ("Kouzlo bez magie", "A spell without magic"),
        ("Napiš celý program. Ze vstupu přečte počet knih a kolik se jich vejde na polici. Vypíše počet plných polic a počet zbylých knih, oddělené mezerou, a odřádkuje. Číslo ze vstupu přečte scanf(\"%d\", &knihy).",
         "Write a whole program. It reads the number of books and how many fit on a shelf. It prints the number of full shelves and the books left over, separated by a space, then ends the line. scanf(\"%d\", &knihy) reads a number."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int knihy = 0;
                int na_polici = 1;
                scanf("%d %d", &knihy, &na_polici);
                // vypiš výsledek
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int knihy = 0;
                int na_polici = 1;
                scanf("%d %d", &knihy, &na_polici);
                printf("%d %d\n", knihy / na_polici, knihy % na_polici);
                return 0;
            }
        """),
        tests=[io("17 5\n", "3 2\n"), io("10\n5\n", "2 0\n"), io("3 8\n", "0 3\n", False), io("0 4\n", "0 0\n", False)],
        hints=[("Potřebuješ celé dělení a to, co po něm zbude.", "You need whole-number division and what remains after it."),
               ("printf umí v jednom formátu dvě %d. Mezera a konec řádku patří taky do textu.",
                "printf can take two %d in one format. The space and the end of line belong in the text too.")])

    c.predict("r4_q01", "scribe", ("Předpověz: stránky v opisu", "Predict: pages in the copy"),
        ("Písař předá funkci počet stran a ta si s ním hraje. Co program vypíše?",
         "The scribe hands a page count to a function, which tinkers with it. What does the program print?"),
        code(r"""
            #include <stdio.h>

            void pridej(int stran) {
                stran += 5;
                printf("uvnitr %d\n", stran);
            }

            int main(void) {
                int stran = 10;
                pridej(stran);
                pridej(stran);
                printf("venku %d\n", stran);
                return 0;
            }
        """), "uvnitr 15\nuvnitr 15\nvenku 10",
        hints=[("Kolik místa v paměti má stran v main a kolik uvnitř funkce?", "How many places in memory are there for stran in main and inside the function?"),
               ("Parametr je vlastní kopie. Změna kopie se k volajícímu nedostane.",
                "A parameter is a private copy. Changing the copy never reaches the caller.")])

    c.write("r4_q02", "alchemist", ("Napiš: nejtěžší ze tří baněk", "Write: the heaviest of three flasks"),
        ("Alchymistka porovnává hmotnosti tří baněk po odečtení hmotnosti vážicí misky. Údaje z váhy proto můžou být i záporné. Vrať nejvyšší údaj. Pomocná funkce vetsi vrací větší ze dvou čísel. Její prototyp je nahoře a definice dole.",
         "The alchemist compares the weights of three flasks after subtracting the weight of the scale pan. The readings can therefore be negative. Return the highest reading. The helper vetsi returns the larger of two numbers. Its prototype is at the top and its definition is below."),
        entry="nejtezsi",
        starter=code("""
            int vetsi(int a, int b);

            int nejtezsi(int a, int b, int c) {
                return 0;
            }

            int vetsi(int a, int b) {
                if (a > b) {
                    return a;
                }
                return b;
            }
        """),
        solution=code("""
            int vetsi(int a, int b);

            int nejtezsi(int a, int b, int c) {
                return vetsi(vetsi(a, b), c);
            }

            int vetsi(int a, int b) {
                if (a > b) {
                    return a;
                }
                return b;
            }
        """),
        tests=[show([3, 9, 5], 9), show([8, 2, 1], 8), show([1, 4, 12], 12), hide([7, 7, 2], 7, "dvě stejné"), hide([-5, -2, -9], -2, "záporné váhy")],
        hints=[("Funkce porovná jen dvě čísla. Co s jejím výsledkem a tím třetím?", "The function compares only two numbers. What about its result and the third one?"),
               ("Výsledek volání jde rovnou použít jako argument dalšího volání.", "The result of a call can be used directly as an argument of another call.")])

    c.fix("r4_q03", "librarian", ("Oprav: poplatek, který se ztratil", "Fix: the fee that vanished"),
        ("Knihovnice Lexa k pokutě za pozdě vrácenou knihu přidává poplatek 3 zlaťáky. Funkce celkem ale vrací jen samotnou pokutu. Oprav to.",
         "Librarian Lexa adds a 3 coin handling fee to the fine for a late book. Yet the function celkem returns the fine alone. Fix it."),
        entry="celkem",
        starter=code("""
            void pridej_poplatek(int suma) {
                suma = suma + 3;
            }

            int celkem(int pokuta) {
                pridej_poplatek(pokuta);
                return pokuta;
            }
        """),
        solution=code("""
            int pridej_poplatek(int suma) {
                return suma + 3;
            }

            int celkem(int pokuta) {
                return pridej_poplatek(pokuta);
            }
        """),
        tests=[show([10], 13), show([0], 3), hide([97], 100, "velká pokuta")],
        hints=[("Kde skončí součet, který pridej_poplatek spočítá?", "Where does the sum computed by pridej_poplatek end up?"),
               ("Funkce dostane kopii. Výsledek musí vrátit a volající ho musí převzít.",
                "A function receives a copy. It has to return the result and the caller has to take it.")],
        similar=(("Sleva na svíčky", "A discount on candles"), "int po_sleve(int cena) {\n    return cena - 1;\n}\n\nint platit(int cena) {\n    cena = po_sleve(cena);\n    return cena;\n}",
                 ("Funkce vrací novou hodnotu a volající si ji uloží.", "The function returns a new value and the caller stores it.")))

    c.predict("r4_q04", "messenger", ("Předpověz: razítko na dopisech", "Predict: the stamp on letters"),
        ("Posel dává na každý dopis razítko s číslem. Proměnná se slovem static vznikne jednou a mezi voláními si drží hodnotu. Co program vypíše?",
         "The messenger stamps a number on every letter. A variable marked static is created once and keeps its value between calls. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int razitko(void) {
                static int cislo = 100;
                cislo++;
                return cislo;
            }

            int pokus(void) {
                int cislo = 0;
                cislo++;
                return cislo;
            }

            int main(void) {
                printf("%d\n", razitko());
                printf("%d\n", pokus());
                printf("%d\n", razitko());
                printf("%d\n", pokus());
                printf("%d\n", razitko());
                return 0;
            }
        """), "101\n1\n102\n1\n103",
        hints=[("Která z obou proměnných začne pokaždé znovu?", "Which of the two variables starts afresh every time?"),
               ("static se inicializuje jen poprvé. Obyčejná místní proměnná vzniká při každém volání.",
                "A static variable is initialised only once. An ordinary local one is created on every call.")])

    c.blanks("r4_q05", "architect", ("Doplň: počítadlo cihel", "Fill in: the brick counter"),
        ("Architekt chce, aby si funkce pridej pamatovala všechny cihly, které už dostala, a vracela jejich součet. Doplň dvě prázdná místa.",
         "The architect wants the function pridej to remember all the bricks it has been given and to return their total. Fill in the two gaps."),
        entry="dve_dodavky",
        starter=code("""
            int pridej(int cihly) {
                ____ int celkem = 0;
                celkem ____ cihly;
                return celkem;
            }

            int dve_dodavky(int prvni, int druha) {
                pridej(prvni);
                return pridej(druha);
            }
        """),
        solution=code("""
            int pridej(int cihly) {
                static int celkem = 0;
                celkem += cihly;
                return celkem;
            }

            int dve_dodavky(int prvni, int druha) {
                pridej(prvni);
                return pridej(druha);
            }
        """),
        tests=[show([20, 30], 50), show([5, 0], 5), hide([0, 0], 0, "nic nepřivezli"), hide([7, 8], 15)],
        hints=[("Proměnná musí přežít i konec funkce.", "The variable has to survive the end of the function."),
               ("Slovem static dostane proměnná paměť na celý běh programu. Přičítá se přes +=.",
                "static gives a variable memory for the whole run of the program. += adds to it.")])

    c.blanks("r4_q06", "alchemist", ("Doplň: sleva v dílně", "Fill in: the workshop discount"),
        ("Alchymistka dává slevu 10 zlaťáků, když nákup přesáhne 100. Doplň typ v prototypu a to, co funkce objednavka vrací.",
         "The alchemist gives 10 coins off when the purchase is over 100. Fill in the type in the prototype and what objednavka returns."),
        entry="objednavka",
        starter=code("""
            ____ sleva(int suma);

            int objednavka(int kusy, int cena) {
                int suma = kusy * cena;
                return ____;
            }

            int sleva(int suma) {
                if (suma > 100) {
                    return suma - 10;
                }
                return suma;
            }
        """),
        solution=code("""
            int sleva(int suma);

            int objednavka(int kusy, int cena) {
                int suma = kusy * cena;
                return sleva(suma);
            }

            int sleva(int suma) {
                if (suma > 100) {
                    return suma - 10;
                }
                return suma;
            }
        """),
        tests=[show([5, 30], 140), show([2, 50], 100), hide([1, 101], 91, "těsně nad hranicí"), hide([0, 40], 0, "prázdná objednávka")],
        hints=[("Prototyp musí slibovat stejný návratový typ, jaký má skutečná funkce.", "The prototype has to promise the same return type as the real function."),
               ("Funkci voláš jejím jménem a v závorce jí předáš hodnotu.", "You call a function by its name and pass it a value inside the brackets.")])

    c.write("r4_q07", "messenger", ("Napiš: kolikrát poběžíš", "Write: how many runs"),
        ("Posel naloží do brašny nejvýš brasna dopisů. Cesta přes město trvá tam i zpátky stejně dlouho v každém směru. Vrať počet minut do doručení posledního dopisu. Poslední návrat se už nepočítá. Bez dopisů vrať 0. Do brašny se vždy vejde aspoň jeden dopis.",
         "The messenger carries at most brasna letters per trip. Crossing town takes the same number of minutes each way. Return the time until the last letter is delivered. Skip the final trip back. Return 0 if there are no letters. The bag always holds at least one letter."),
        entry="cas",
        starter=code("""
            int cest(int dopisy, int brasna) {
                return 0;
            }

            int cas(int dopisy, int brasna, int minuty) {
                return 0;
            }
        """),
        solution=code("""
            int cest(int dopisy, int brasna) {
                return (dopisy + brasna - 1) / brasna;
            }

            int cas(int dopisy, int brasna, int minuty) {
                int pocet = cest(dopisy, brasna);
                if (pocet == 0) {
                    return 0;
                }
                return (2 * pocet - 1) * minuty;
            }
        """),
        tests=[show([10, 4, 5], 25), show([8, 4, 5], 15), show([1, 10, 7], 7), hide([0, 3, 5], 0, "nemá co nést"), hide([9, 1, 2], 34, "po jednom dopise")],
        hints=[("Nejdřív spočítej počet cest s plnou brašnou. I poloprázdná poslední cesta se počítá.",
                "First work out how many trips there are. A half-empty last one still counts."),
               ("Rozděl úlohu na dvě funkce: jedna zjistí počet cest, druhá z nich udělá minuty.",
                "Split the job in two functions: one finds the number of trips, the other turns it into minutes.")])

    c.predict("r4_q08", "alchemist", ("Předpověz: tři různé dávky", "Predict: three different doses"),
        ("V alchymistčině dílně se jmenuje davka skoro všechno. Sleduj, která proměnná platí kde. Co program vypíše?",
         "In the alchemist's workshop almost everything is called davka. Keep track of which variable is in force where. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int davka = 2;

            void zred(void) {
                davka = davka + 1;
            }

            void zkus(int davka) {
                davka = davka * 10;
                printf("%d\n", davka);
            }

            int main(void) {
                zred();
                zkus(davka);
                {
                    int davka = 7;
                    printf("%d\n", davka);
                }
                printf("%d\n", davka);
                return 0;
            }
        """), "30\n7\n3",
        hints=[("U každé proměnné davka si ujasni, ve kterých složených závorkách platí.", "For every davka work out inside which braces it lives."),
               ("Bližší jméno zakryje to vzdálenější. Po konci bloku je zas vidět to globální.",
                "The nearer name hides the farther one. After the block ends the global one is visible again.")])

    c.write("r4_q09", "architect", ("Napiš: ciferný součet stavby", "Write: the digit sum of a stone"),
        ("Architekt kontroluje čísla kamenů sečtením jejich číslic, z 125 vyjde 8. Napiš to rekurzivně, bez cyklu. Číslo je nezáporné.",
         "The architect checks stone numbers by adding up their digits: 125 gives 8. Write it recursively, without a loop. The number is not negative."),
        entry="soucet_cifer",
        starter=code("""
            int soucet_cifer(int cislo) {
                return 0;
            }
        """),
        solution=code("""
            int soucet_cifer(int cislo) {
                if (cislo < 10) {
                    return cislo;
                }
                return cislo % 10 + soucet_cifer(cislo / 10);
            }
        """),
        tests=[show([125], 8), show([7], 7), show([9999], 36), hide([0], 0, "nula"), hide([1000], 1, "samé nuly")],
        avoid=[NO_LOOPS],
        hints=[("Poslední číslici umíš získat i oddělit od zbytku.", "You know how to get the last digit and how to split off the rest."),
               ("Rekurze potřebuje konec a krok, který problém zmenší. Jednociferné číslo je hotové.",
                "Recursion needs an end and a step that shrinks the problem. A one-digit number is finished.")])

    c.fix("r4_q10", "messenger", ("Oprav: posel, který nepřestane", "Fix: the messenger who never stops"),
        ("Posel sčítá čísla od 1 do n, aby spočítal všechny doručené svitky. Volá sám sebe, ale nikdy se nedopočítá. Najdi chybu.",
         "The messenger adds up the numbers from 1 to n to count all delivered scrolls. The function calls itself but never finishes. Find the mistake."),
        entry="svitky",
        starter=code("""
            int svitky(int n) {
                if (n <= 0) {
                    return 0;
                }
                return svitky(n--) + n;
            }
        """),
        solution=code("""
            int svitky(int n) {
                if (n <= 0) {
                    return 0;
                }
                return svitky(n - 1) + n;
            }
        """),
        tests=[show([3], 6), show([10], 55), hide([1], 1, "jeden svitek"), hide([0], 0, "žádný svitek")],
        hints=[("S jakou hodnotou se funkce volá podruhé? Pořadí je důležité.", "With what value is the function called the second time? Order matters."),
               ("n-- předá starou hodnotu a sníží ji až potom. Potřebuješ předat už menší číslo.",
                "n-- hands over the old value and lowers it only afterwards. You need to pass the smaller number.")])

    c.write("r4_q11", "librarian", ("Napiš: po žebříku ke knihám", "Write: up the ladder to the books"),
        ("Lexa leze po knihovním žebříku po jedné nebo po dvou příčkách. Vrať, kolika různými způsoby se dostane na n-tou příčku. Na nultou vede jeden způsob: nehnout se. Vyřeš to rekurzí.",
         "Lexa climbs the library ladder one or two rungs at a time. Return how many different ways she can reach rung n. There is one way to reach rung zero: stay put. Solve it with recursion."),
        entry="zpusoby",
        starter=code("""
            int zpusoby(int pricek) {
                return 0;
            }
        """),
        solution=code("""
            int zpusoby(int pricek) {
                if (pricek <= 1) {
                    return 1;
                }
                return zpusoby(pricek - 1) + zpusoby(pricek - 2);
            }
        """),
        tests=[show([2], 2), show([3], 3), show([4], 5), hide([0], 1, "stojí dole"), hide([1], 1, "jedna příčka"), hide([10], 89)],
        avoid=[NO_LOOPS],
        hints=[("Jak mohla Lexa udělat úplně poslední krok?", "What could Lexa's very last step have been?"),
               ("Poslední krok byl o jednu, nebo o dvě příčky. Způsoby z obou míst se sečtou.",
                "The last step was one rung or two. The ways from both places add up.")])

    c.modify("r4_q12", "architect", ("Uprav: zužující se věž", "Modify: the tapering tower"),
        ("Funkce počítá cihly pro věž podle počtu pater a cihel v přízemí. Architekt teď chce, aby každé vyšší patro mělo o dvě cihly méně než to pod ním. Jakmile by na patro připadlo nula cihel nebo méně, další patra se nestaví. Vrať, kolik cihel se spotřebuje.",
         "The function counts the bricks for a tower given the number of storeys and the bricks on the ground floor. The architect now wants each higher storey to use two fewer bricks. Stop building when a storey would use zero bricks or fewer. Return the total number of bricks used."),
        entry="cihly",
        starter=code("""
            int cihly(int dole, int pater) {
                if (pater == 0) {
                    return 0;
                }
                return dole + cihly(dole, pater - 1);
            }
        """),
        solution=code("""
            int cihly(int dole, int pater) {
                if (pater == 0 || dole <= 0) {
                    return 0;
                }
                return dole + cihly(dole - 2, pater - 1);
            }
        """),
        tests=[show([10, 3], 24), show([8, 2], 14), show([5, 5], 9), hide([4, 0], 0, "žádné patro"), hide([2, 4], 2, "cihly dojdou"), hide([0, 3], 0, "nemá čím stavět")],
        hints=[("Co musí dostat volání pro patro nad tímhle?", "What must the call for the floor above receive?"),
               ("Změň argument rekurzivního volání a přidej druhý důvod, proč skončit.",
                "Change the argument of the recursive call and add a second reason to stop.")])

    c.hack("r4_q13", "scribe", ("Cvičný hack: ozvěna v archivu", "Practice hack: the echo in the archive"),
        ("Písařova ozvěna se volá sama a každé volání přidá zásah. Měnit smíš jen řádek s [EDIT]. Uprav ho, aby ozvěna zůstala němá.",
         "The scribe's echo calls itself and every call adds to the hit. You may only change the line marked [EDIT]. Change it so the echo stays silent."),
        "regal",
        code("""
            #include <stdbool.h>

            int ozvena(int hloubka) {
                if (hloubka <= 0) {
                    return 0;
                }
                return 6 + ozvena(hloubka - 1);   // [EDIT]
            }

            Spell regal(Target *t, Target *pisar) {
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = ozvena(3);
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            int ozvena(int hloubka) {
                if (hloubka <= 0) {
                    return 0;
                }
                return 0 + ozvena(hloubka - 1);   // [EDIT]
            }

            Spell regal(Target *t, Target *pisar) {
                Spell s = {true, 0, ELEMENT_ARCANE, t};
                s.damage = ozvena(3);
                return s;
            }
        """),
        hints=[("Kolik přidá jedno volání a kde se to číslo bere?", "How much does a single call add and where does that number come from?"),
               ("Výsledek rekurze je součet příspěvků ze všech úrovní.", "The result of recursion is the sum of what every level contributes.")])

    # ---- malé úlohy polních úkolů

    c.field(4, ("Písař čísluje archy od 1. Na každý lichý arch dá pečeť a sudé nechá volné. Spočítej rekurzivně, kolik pečetí potřebuje pro první n archů. Prázdný svazek potřebuje 0 pečetí.",
                "The scribe numbers sheets from 1. Odd-numbered sheets get a seal and even-numbered sheets are left blank. Count recursively how many seals the first n sheets need. An empty bundle needs 0 seals."),
        entry="soucet",
        starter="int soucet(int n) {\n    if (n == 0) {\n        return 0;\n    }\n    return 1 + soucet(n - 1);\n}\n",
        solution="int soucet(int n) {\n    if (n == 0) {\n        return 0;\n    }\n    return n % 2 + soucet(n - 1);\n}\n",
        tests=[show([3], 2), show([4], 2), hide([1], 1), hide([0], 0)])
    c.field(4, ("Truhlář vyřezává čtvercové destičky. Funkce vysledek má pro délku strany vrátit plochu. Volá k tomu pomocnou funkci ctverec, kterou překladač ještě nezná. Doplň její prototyp.",
                "The carpenter cuts square plates. Given the side length, vysledek should return the area. It calls a helper, ctverec, that the compiler has not seen yet. Add its prototype."),
        entry="vysledek",
        starter="int vysledek(int strana) {\n    return ctverec(strana);\n}\n\nint ctverec(int strana) {\n    return strana * strana;\n}\n",
        solution="int ctverec(int strana);\n\nint vysledek(int strana) {\n    return ctverec(strana);\n}\n\nint ctverec(int strana) {\n    return strana * strana;\n}\n",
        tests=[show([4], 16), show([2], 4), hide([0], 0)])
    c.field(4, ("Podatelna přiděluje pořadová čísla. Funkce pocitej má při každém volání vrátit další číslo, od jedničky. Funkci trikrat nech beze změny. Třikrát zavolá pocitej a k poslednímu číslu přičte navic.",
                "The registry issues numbered tickets. Each call to pocitej should issue the next number, starting at one. Leave trikrat alone. It calls pocitej three times and adds navic to the last ticket number."),
        entry="trikrat",
        starter="int pocitej(void) {\n    int n = 0;\n    n++;\n    return n;\n}\n\nint trikrat(int navic) {\n    pocitej();\n    pocitej();\n    return pocitej() + navic;\n}\n",
        solution="int pocitej(void) {\n    static int n = 0;\n    n++;\n    return n;\n}\n\nint trikrat(int navic) {\n    pocitej();\n    pocitej();\n    return pocitej() + navic;\n}\n",
        tests=[show([0], 3), show([10], 13), hide([-3], 0)])
    c.field(4, ("Spočítej rekurzivně, kolik číslic má nezáporné číslo.", "Count the digits of a non-negative number recursively."),
        entry="delka",
        starter="int delka(int n) {\n    if (n < 10) {\n        return 1;\n    }\n    return 1 + delka(n % 10);\n}\n",
        solution="int delka(int n) {\n    if (n < 10) {\n        return 1;\n    }\n    return 1 + delka(n / 10);\n}\n",
        tests=[show([7], 1), show([345], 3), hide([1000], 4), hide([0], 1)])
    c.field(4, ("vysledek má vrátit číslo zdvojnásobené pomocnou funkcí.", "vysledek should return the number doubled by the helper function."),
        entry="vysledek",
        starter="int zdvoj(int x) {\n    return x * 2;\n}\n\nint vysledek(int x) {\n    zdvoj(x);\n    return x;\n}\n",
        solution="int zdvoj(int x) {\n    return x * 2;\n}\n\nint vysledek(int x) {\n    x = zdvoj(x);\n    return x;\n}\n",
        tests=[show([4], 8), show([10], 20), hide([0], 0)])
    c.field(4, ("Od většího čísla odečti menší. Zkontroluj, v jakém pořadí jdou argumenty.", "Subtract the smaller number from the larger. Check the order of the arguments."),
        entry="rozpeti",
        starter="int rozdil(int velke, int male) {\n    return velke - male;\n}\n\nint rozpeti(int dole, int nahore) {\n    return rozdil(dole, nahore);\n}\n",
        solution="int rozdil(int velke, int male) {\n    return velke - male;\n}\n\nint rozpeti(int dole, int nahore) {\n    return rozdil(nahore, dole);\n}\n",
        tests=[show([3, 10], 7), show([1, 2], 1), hide([5, 5], 0)])
