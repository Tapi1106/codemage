"""C kouzla bossů se zachováním výchozího průběhu souboje."""
from c._ulohy import funkce
from kit import code


def kouzlo(c, id, element, telo, hint, *, entry=None, uvod="", odraz=False,
           hit="1", damage="sila", target="t"):
    entry = entry or id.split("_", 1)[1]
    parametry = "Target *t, Target *strazce" if odraz else "Target *t"
    if odraz:
        telo = code(telo).replace(
            "Target *cil = t; // [EDIT]",
            f"Spell s = {{{hit}, {damage}, ELEMENT_{element}, t, 0, 0}};\n"
            "s.target = t; // [EDIT]",
        ).replace("cil = t;", "s.target = t;")
        telo = "(void)strazce;\n" + telo
        cast = "return s;"
    else:
        cast = f"return (Spell){{{hit}, {damage}, ELEMENT_{element}, {target}, 0, 0}};"
    c.boss_spell(id, entry, funkce(f"Spell {entry}({parametry})", code(telo) + "\n" + cast, uvod), hint)


def fill(c):
    kouzlo(c, "p_ada_cvicne", "ARCANE", "int sila = 10; // [EDIT]",
           ("Zkus zmenšit sílu cvičné střely na nulu.", "Try reducing the practice bolt's power to zero."), entry="cvicne")
    kouzlo(c, "r1_tlak", "EARTH", """
        int stit = 3; // [EDIT]
        int sila = 100 / stit; // [EDIT]
        Target *cil = t; // [EDIT]
        """, ("Podíl dvou int zůstane celý. Zvětši štít nebo zvol jiný cíl.",
              "Dividing two ints gives a whole number. Enlarge the shield or choose another target."),
        odraz=True, target="cil")
    kouzlo(c, "r1_naboj", "FIRE", """
        int levy = 10; // [EDIT]
        int pravy = 12; // [EDIT]
        if (levy < 1) levy = 1;
        if (pravy < 1) pravy = 1;
        int sila = 240 / levy + 240 / pravy;
        Target *cil = t; // [EDIT]
        if (sila > 40) cil = t;
        """, ("Náboj nad 40 se odrazit nedá. Oba dělitele můžeš zvětšit.",
              "The charge cannot reflect above 40. Try increasing both divisors."),
        odraz=True, target="cil")
    kouzlo(c, "r1_presnost", "LIGHTNING", """
        double vzdalenost = 3.5;
        int zasah = vzdalenost < 5; // [EDIT]
        Target *cil = t; // [EDIT]
        """, ("Kouzlo trefí jen cíl uvnitř dosahu.", "The spell only hits a target within range."),
        odraz=True, hit="zasah", damage="18", target="cil")
    kouzlo(c, "r1_obr", "FIRE", """
        const int obr = 2147483600;
        int rana = 25; // [EDIT]
        int sila = obr + rana - 2147483600;
        Target *cil = t; // [EDIT]
        """, ("Obr je blízko horní meze int. Bezpečné oslabení ránu zmenší.",
              "The giant is near the upper limit of int. Reduce the blow to weaken it safely."),
        odraz=True, target="cil")

    kouzlo(c, "r2_kousnuti", "EARTH", """
        double vzdalenost = 6.0;
        int zivoty = 40;
        int zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
        """, ("Podívej se, která část podmínky vlkovi právě dovoluje kousnout.",
              "Find which part of the condition currently lets the wolf bite."),
        hit="zasah", damage="20")
    kouzlo(c, "r2_obe_hlavy", "LIGHTNING", """
        int stit = 0;
        int blizko = 1;
        int zasah = !(stit && blizko); // [EDIT]
        """, ("Nula v podmínce znamená nepravdu.", "Zero is false in a condition."),
        entry="skok", hit="zasah", damage="25")
    kouzlo(c, "r2_vyti", "ICE", """
        int sila = 0;
        int mesic = 2;
        switch (mesic) {
            case 0: sila = 5; break;
            case 1: sila = 10; break;
            case 2: sila = 30; // [EDIT]
                /* fall through */
            default: sila += 5;
        }
        """, ("Bez break proběhne i následující větev. Na kterém řádku můžeš průchod zastavit?",
              "Without break the following branch also runs. Which line can stop it?"))

    kouzlo(c, "r3_lavina", "EARTH", """
        int sila = 0;
        for (int i = 0; i <= 4; i++) { // [EDIT]
            sila += 6;
        }
        """, ("Zkrať počet průchodů. Počítá se i nula.", "Reduce the number of iterations. Zero counts too."))
    kouzlo(c, "r3_otresy", "LIGHTNING", """
        int sila = 0;
        for (int r = 0; r < 3; r++) {
            for (int k = 0; k < 3; k++) { // [EDIT]
                sila += 3;
            }
        }
        """, ("Změna vnitřního cyklu se projeví v každém průchodu vnějšího.",
              "Changing the inner loop affects every pass through the outer loop."))
    kouzlo(c, "r3_valouny", "EARTH", """
        int sila = 0;
        int vyska = 10;
        while (vyska > 0) {
            sila += 4;
            vyska -= 2; // [EDIT]
        }
        """, ("Jak může výška klesnout na nulu nebo níž za méně průchodů?",
              "How can the height reach zero or below in fewer iterations?"))

    kouzlo(c, "r4_katalog", "ARCANE", "int sila = svazky(6); // [EDIT]",
        ("Nula polic je základní případ rekurze.", "Zero shelves is the recursion's base case."),
        uvod=funkce("static int svazky(int police)", "if (police == 0) return 0;\nreturn 4 + svazky(police - 1);"))
    kouzlo(c, "r4_odkaz", "FIRE", """
        int sila = 24;
        oslab(sila); // [EDIT]
        """, ("C předává číslo hodnotou. Pomůže přenést zpět výsledek oslabení.",
              "C passes the number by value. Use the weakened result returned by the function."),
        uvod=funkce("static int oslab(int sila)", "sila = 0;\nreturn sila;"))
    kouzlo(c, "r4_pretizeni", "LIGHTNING", "int sila = uder(10); // [EDIT]",
        ("Předané číslo pomocná funkce ztrojnásobí.", "The helper triples the number passed to it."),
        uvod=funkce("static int uder(int sila)", "return sila * 3;"))

    kouzlo(c, "r5_hlavy", "ICE", """
        int rany[3] = {6, 8, 10};
        int sila = 0;
        for (int i = 0; i < 3; i++) { // [EDIT]
            sila += rany[i];
        }
        """, ("Do rány se přičtou jen prvky, na které se cyklus dostane.",
              "Only the elements visited by the loop contribute to the blow."))
    kouzlo(c, "r5_jed", "EARTH", """
        char dech[] = "sssss"; // [EDIT]
        int sila = strlen(dech) * 5;
        """, ("strlen počítá bajty před koncovou nulou. Každé s tu zabere jeden bajt.",
              "strlen counts bytes before the terminating zero. Each s here takes up one byte."),
        uvod="#include <string.h>\n")
    kouzlo(c, "r5_utoky", "LIGHTNING", """
        int udery[2] = {7, 9}; // [EDIT]
        int sila = udery[0] + udery[1];
        """, ("Druhý úder je prvek s indexem 1.", "The second blow is the element at index 1."))

    kouzlo(c, "r6_halda", "FIRE", """
        int rany[3] = {5, 7, 9}; // [EDIT]
        const int *p = rany;
        int sila = 0;
        for (int i = 0; i < 3; i++) sila += *(p + i);
        """, ("Posun ukazatele o jeden přejde na další int.", "Moving the pointer by one advances it to the next int."))
    kouzlo(c, "r6_presun", "LIGHTNING", """
        int hodnoty[2] = {25, 0};
        int *p = hodnoty; // [EDIT]
        int sila = *p;
        """, ("Na kterou ze dvou hodnot má ukazatel mířit?", "Which of the two values should the pointer address?"))
    kouzlo(c, "r6_stin", "ARCANE", """
        int rana = 18;
        int slaba = 0;
        (void)slaba;
        int *p = &rana; // [EDIT]
        int sila = *p;
        """, ("Pomocí & získáš adresu proměnné a pomocí * na ní přečteš uloženou hodnotu.",
              "Use & to obtain a variable's address and * to read the value stored there."))

    kouzlo(c, "r7_dedictvi", "FIRE", """
        Znak predek = {6};
        Znak rytir = {predek.sila * 3}; // [EDIT]
        int sila = rytir.sila;
        """, ("Síla rytíře se z původního znaku počítá až při sestavení nového.",
              "The knight's strength is calculated from the original crest when the new one is built."),
        uvod="typedef struct { int sila; } Znak;\n")
    kouzlo(c, "r7_pancir", "EARTH", """
        Pancir p = {9}; // [EDIT]
        int sila = p.platy * 2;
        """, ("Každý plát přidá dva body síly.", "Each plate adds two points of power."),
        uvod="typedef struct { int platy; } Pancir;\n")
    kouzlo(c, "r7_uder", "LIGHTNING", """
        Utok moznosti[2] = {{20}, {0}};
        Utok *u = &moznosti[0]; // [EDIT]
        int sila = u->sila;
        """, ("Šipka čte pole té struktury, na kterou u míří.", "The arrow reads a member of the struct that u points to."),
        uvod="typedef struct { int sila; } Utok;\n")

    kouzlo(c, "r8_lambda", "LIGHTNING", """
        int (*vypocet)(int) = zesil; // [EDIT]
        int sila = vypocet(4);
        """, ("Ukazatel můžeš přepnout na jinou funkci se stejnou hlavičkou.",
              "You can point to another function with the same signature."),
        uvod=funkce("int zesil(int n)", "return 5 * n;") + funkce("int potlac(int n)", "return n / 2;"))
    kouzlo(c, "r8_mapa", "FIRE", """
        int runy[3] = {12, 9, 0};
        int sila = runy[0] + runy[1]; // [EDIT]
        """, ("Poslední záznam je prázdná runa.", "The final entry is an empty rune."))
    kouzlo(c, "r8_sablona", "ARCANE", """
        int (*vypocet)(int) = zdvoj;
        int sila = vypocet(9) + 1; // [EDIT]
        """, ("Zjisti, jak pomocná funkce změní vstup, než přičteš poslední bod.",
              "Work out how the helper changes the input before the final point is added."),
        uvod=funkce("static int zdvoj(int n)", "return n * 2;"))

    kouzlo(c, "r9_nahoda", "ARCANE", """
        int sila = 14; // [EDIT]
        int zasah = sila >= 0;
        if (zasah) sila *= 2;
        """, ("Záporný vstup značí odmítnutí rány.", "A negative input signals a rejected blow."),
        hit="zasah")
    kouzlo(c, "r9_preteceni", "LIGHTNING", """
        int rany[3] = {5, 6, 7};
        int vybrana = 2; // [EDIT]
        int sila = 0;
        int zasah = vybrana >= 0 && vybrana < 3;
        if (zasah) sila = rany[vybrana] * 3;
        """, ("Když kontrola mezí index odmítne, k poli se vůbec nesáhne.",
              "If the bounds check rejects the index, the array is never read."), hit="zasah")
    kouzlo(c, "r9_vyjimka", "FIRE", """
        int sila = 0;
        int stav = utok(9, &sila); // [EDIT]
        if (stav != 0) sila = 0;
        """, ("Které vstupy pomocná funkce přijímá a jak hlásí chybu?",
              "Which inputs does the helper accept, and how does it signal failure?"),
        uvod=funkce("static int utok(int x, int *sila)", "if (x > 10 || x < 0) return -1;\n*sila = x * 3;\nreturn 0;"))
