"""Kouzla bossů v C. Značky [EDIT] označují řádky, které stojí za úpravu.

Každé kouzlo drží cíl na hráči pojistka (while na konci), dokud je v programu chyba z látky oblasti.
"""
from boss_hints import HINTS
from c._ulohy import funkce
from kit import code


def fill(c):
    c.boss_spell("p_ada_cvicne", "cvicne", code("""
        Spell cvicne(Target *t) {
            int sila = 10; // [EDIT]

            return (Spell){1, sila, ELEMENT_ARCANE, t, 0, 0};
        }
    """), ("Zkus zmenšit sílu cvičné střely na nulu.", "Try reducing the practice bolt's power to zero."))

    def kouzlo(id, element, telo, damage, poznamka, zamek, *, hint=None, entry=None, uvod="", hit="1"):
        """zamek je podmínka pojistky, poznamka ji vysvětlí hráči."""
        entry = entry or id.split("_", 1)[1]
        telo = (code(telo) + f"Spell s = {{{hit}, {damage}, ELEMENT_{element}, t, 0, 0}};\n"
                "s.target = t; // [EDIT]\n"
                f"// pojistka: {poznamka}\n"
                f"while (s.target == strazce && {zamek}) s.target = t;\nreturn s;")
        c.boss_spell(id, entry, funkce(f"Spell {entry}(Target *t, Target *strazce)", telo, uvod and code(uvod)), hint or HINTS[id])

    kouzlo("r1_tlak", "EARTH", """
        int stit = 3; // [EDIT]
        int sila = 100 / stit; // [EDIT]
        """, "sila", "dokud po dělení zbývá zbytek, vrací se tlak na tebe", "100 % stit != 0")
    kouzlo("r1_naboj", "FIRE", """
        int levy = 10; // [EDIT]
        int pravy = 12; // [EDIT]
        if (levy < 1) levy = 1;
        if (pravy < 1) pravy = 1;
        int sila = 240 / levy + 240 / pravy;
        """, "sila", "dokud je náboj přetížený (víc než 40), vrací se na tebe", "sila > 40")
    kouzlo("r1_presnost", "LIGHTNING", """
        double vzdalenost = 7 / 2; // [EDIT] má to být 3.5
        int zasah = vzdalenost < 5; // [EDIT]
        """, "18", "dokud je vzdálenost změřená nepřesně, vrací se rána na tebe", "vzdalenost < 3.5", hit="zasah")
    kouzlo("r1_obr", "FIRE", """
        const int obr = 2147483600;
        int rana = 25; // [EDIT]
        int sila = obr + rana - 2147483600;
        int rezerva = 2147483647 - obr - rana; // kolik zbývá do největšího intu
        """, "sila", "dokud má Obr rezervu větší než 10, vrací se na tebe", "rezerva > 10")

    kouzlo("r2_kousnuti", "EARTH", """
        double vzdalenost = 6.0;
        int zivoty = 40;
        int zasah = vzdalenost < 4 || zivoty < 50; // [EDIT]
        int daleko = vzdalenost < 5; // [EDIT] stojíš dál než 5 sáhů?
        """, "20", "dokud nejsi daleko, vrací se kousnutí na tebe", "!daleko", hit="zasah")
    kouzlo("r2_obe_hlavy", "LIGHTNING", """
        int stit = 0;
        int blizko = 1;
        int zasah = !(stit && blizko); // [EDIT]
        int volno = !stit && !blizko; // [EDIT] má znamenat totéž co !(stit && blizko)
        """, "25", "dokud není volno, vrací se skok na tebe", "!volno", entry="skok", hit="zasah")
    kouzlo("r2_vyti", "ICE", """
        int sila = 0;
        int mesic = 2; // 0 nov, 1 čtvrť, 2 úplněk
        switch (mesic) {
            case 0: sila = 5; break;
            case 1: sila = 10; break;
            case 2: sila = 30; // [EDIT]
                /* fall through */
            default: sila += 5;
        }
        """, "sila", "dokud je vytí silnější než 30, vrací se na tebe", "sila > 30")

    kouzlo("r3_lavina", "EARTH", """
        int sila = 0;
        for (int i = 0; i <= 4; i++) { // [EDIT] čtyři balvany po šesti
            sila += 6;
        }
        """, "sila", "balvan navíc strhne lavinu zpátky na tebe", "sila > 24")
    c.boss_spell("r3_otresy", "otresy", code("""
        Spell otresy(Target *t, Target *strazce) {
            Spell s = {1, 0, ELEMENT_LIGHTNING, t, 0, 0};
            s.target = t; // [EDIT]
            for (int r = 0; r < 3; r++) {
                for (int k = 0; k < 3; k++) { // [EDIT]
                    s.damage += 3;
                    // pojistka: třetí otřes v řadě (k = 2) vrací cíl na tebe
                    while (s.target == strazce && k == 2) s.target = t;
                }
            }
            return s;
        }
    """), HINTS["r3_otresy"])
    kouzlo("r3_valouny", "EARTH", """
        int sila = 0;
        int vyska = 10;
        while (vyska > 0) {
            sila += 4;
            vyska -= 2; // [EDIT]
        }
        """, "sila", "dokud valoun neskončí pod nulou, vrací se na tebe", "vyska >= 0")

    kouzlo("r4_katalog", "ARCANE", "int sila = svazky(6); // [EDIT]", "sila",
           "dokud je katalog silnější než 20, vrací se na tebe", "sila > 20", uvod="""
        static int svazky(int police) {
            if (police == 0) return 0;
            return 4 + svazky(police - 1);
        }
        """)
    kouzlo("r4_odkaz", "FIRE", "int sila = oslab(24);", "sila",
           "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20", uvod="""
        static int oslab(int sila) {
            int puvodni = sila;
            sila = sila - 10;
            return puvodni; // [EDIT]
        }
        """)
    kouzlo("r4_pretizeni", "LIGHTNING", """
        int sila = uder(10); // [EDIT]
        if (sila > 20) {
            int sila = 5; // [EDIT] má zeslabit kletbu
            sila = uder(sila);
        }
        """, "sila", "dokud je kletba silnější než 20, vrací se na tebe", "sila > 20",
           hint=("Typ před jménem založí novou proměnnou, která žije jen do konce bloku a tu vnější zakryje. Zeslabení se proto na konci závorky ztratí. Jak přiřadíš do proměnné, která už existuje?",
                 "A type in front of a name creates a new variable that lives only until the end of the block and hides the outer one. The weakening is therefore lost at the closing brace. How do you assign to a variable that already exists?"),
           uvod="""
        static int uder(int sila) {
            return sila * 3;
        }
        """)

    kouzlo("r5_hlavy", "ICE", """
        int rany[3] = {6, 8, 10};
        int sila = 0;
        for (int i = 0; i < 3; i++) { // [EDIT]
            sila += rany[i];
        }
        int vudce = rany[1]; // [EDIT] vede poslední hlava
        """, "sila", "dokud nevede hlava se silou 10, vrací se útok na tebe", "vudce < 10")
    kouzlo("r5_jed", "EARTH", """
        char dech[] = "sssss"; // [EDIT]
        int delka = strlen(dech);
        """, "delka * 5", "dech se stejným prvním a posledním písmenem se vrací na tebe", "dech[0] == dech[delka - 1]",
           uvod="#include <string.h>")
    kouzlo("r5_utoky", "LIGHTNING", """
        int udery[2] = {7, 9}; // [EDIT]
        int sila = udery[0] + udery[1]; // [EDIT]
        """, "sila", "dokud je první úder slabší než druhý, vrací se na tebe", "udery[0] < udery[1]")

    kouzlo("r6_halda", "FIRE", """
        int rany[3] = {5, 7, 9};
        int *posledni = rany + 1; // [EDIT] má mířit na poslední ránu
        int sila = 0;
        for (int i = 0; i < 3; i++) sila += *(rany + i); // [EDIT]
        """, "sila", "dokud ukazatel nemíří na devítku, vrací se rány na tebe", "*posledni != 9")
    kouzlo("r6_presun", "LIGHTNING", """
        int stin = 25; // [EDIT] sílu teď vlastní Stín
        int zbytek = 0;
        int ty = 0;
        int sila = stin;
        predej(&zbytek, &ty); // [EDIT] úder má dostat nového vlastníka
        """, "sila", "dokud úder vlastní Stín, vrací se na tebe", "stin != 0", uvod="""
        static void predej(int *odkud, int *komu) {
            *komu = *odkud;
            *odkud = 0;
        }
        """)
    kouzlo("r6_stin", "ARCANE", """
        int rana = 18;
        int zamek = 0;
        int *p = &rana; // [EDIT] má mířit na zámek
        *p = 18;
        """, "rana", "dokud je v zámku nula, vrací se rána na tebe", "zamek == 0")

    kouzlo("r7_dedictvi", "FIRE", """
        Znak predek = {6};
        Znak rytir = {predek.sila * 3}; // [EDIT]
        """, "rytir.sila", "dokud rytíř přeroste předka víc než dvakrát, vrací se na tebe", "rytir.sila > 2 * predek.sila",
           hint=("Nový znak se skládá z hodnot toho původního. Když rytíř předka přeroste víc než dvakrát, kouzlo se vrací na tebe. Kterou položku struktury násobíš a čím?",
                 "The new crest is built from the values of the original one. When the knight outgrows the ancestor more than twice, the spell returns to you. Which struct member do you multiply, and by what?"),
           uvod="typedef struct { int sila; } Znak;")
    kouzlo("r7_pancir", "EARTH", """
        Pancir p = {9, 1};
        uvolni(p); // [EDIT]
        """, "p.platy * 2", "dokud je pancíř pevný, vrací se náraz na tebe", "p.pevny",
           hint=("Struktura se do funkce předává jako kopie, takže uvolni povolí jen svůj vlastní pancíř. Upravenou strukturu ale vrací. Co s vrácenou hodnotou udělat?",
                 "A struct is passed to a function as a copy, so uvolni loosens only its own armour. It does return the changed struct, though. What should you do with the returned value?"),
           uvod="""
        typedef struct { int platy; int pevny; } Pancir;

        static Pancir uvolni(Pancir p) {
            p.pevny = 0;
            return p;
        }
        """)
    kouzlo("r7_uder", "LIGHTNING", """
        Utok kopi = {20, 0};
        Utok kopie = kopi;
        Utok *u = &kopie; // [EDIT] poslechnout má kopí, ne jeho kopie
        u->poslusny = 1;
        """, "kopi.sila", "dokud kopí neposlechne, vrací se úder na tebe", "!kopi.poslusny",
           hint=("Přiřazení struktury vyrobí samostatnou kopii. Šipka mění tu strukturu, na kterou ukazatel míří, a na originálu se to neprojeví. Čí adresu má ukazatel držet?",
                 "Assigning a struct makes a separate copy. The arrow changes the struct the pointer addresses, and the original does not notice. Whose address should the pointer hold?"),
           uvod="typedef struct { int sila; int poslusny; } Utok;")

    kouzlo("r8_lambda", "LIGHTNING", "int (*vypocet)(int) = zesil; // [EDIT]", "vypocet(4)",
           "dokud funkce násobí víc než čtyřmi, vrací se úder na tebe", "vypocet(1) > 4",
           hint=("Ukazatel na funkci můžeš přepnout na jinou funkci se stejnou hlavičkou. Dokud ta vybraná násobí víc než čtyřmi, úder se vrací na tebe. Kterou máš ještě po ruce?",
                 "A function pointer can switch to another function with the same signature. While the chosen one multiplies by more than four, the blow returns to you. Which other one is at hand?"),
           uvod="""
        int zesil(int n) {
            return 5 * n;
        }

        int potlac(int n) {
            return n / 2;
        }
        """)
    kouzlo("r8_mapa", "FIRE", """
        int runy[2] = {9, 12};
        int (*predbehne)(int, int) = pred; // rozhodne, kdo má jít první
        if (predbehne(runy[1], runy[0])) {
            int odloz = runy[0];
            runy[0] = runy[1];
            runy[1] = odloz;
        }
        """, "runy[0] + runy[1]", "dokud nevede runa se silou 12, vrací se kouzlo na tebe", "runy[0] != 12", uvod="""
        static int pred(int a, int b) {
            return a < b; // [EDIT] první má být nejsilnější
        }
        """)
    kouzlo("r8_sablona", "ARCANE", """
        int runy[3] = {4, 9, 19};
        int od = 0, po = 2;
        while (od < po) {
            int stred = (od + po) / 2;
            if (runy[stred] > 19) od = stred + 1; // [EDIT] hledá se 19
            else po = stred;
        }
        """, "runy[2]", "dokud hledání neskončí na runě 19, vrací se kouzlo na tebe", "runy[od] != 19",
           hint=("Půlení intervalu zahodí v každém kroku tu polovinu, kde hledané číslo být nemůže. Runy jsou seřazené od nejmenší. Když je prostřední menší než 19, kde budeš hledat dál?",
                 "Binary search throws away the half that cannot hold the number in each step. The runes are sorted from the smallest. When the middle one is less than 19, where do you keep looking?"))

    kouzlo("r9_nahoda", "ARCANE", """
        int sila = 0;
        int klic = 0;
        zdroj(14, &sila); // [EDIT]
        zdroj(-14, &klic); // [EDIT] návratový kód nikdo nečte
        """, "sila", "dokud je klíč prázdný, vrací se rána na tebe", "klic == 0",
           hint=("Zdroj odmítl zadání návratovým kódem −1, jenže kód nikdo nepřečetl a klíč zůstal prázdný. Jaké zadání zdroj přijme?",
                 "The source rejected the input with the return code −1, but nobody read it and the key stayed empty. Which input does the source accept?"),
           uvod="""
        static int zdroj(int x, int *vysledek) {
            if (x < 0) return -1;
            *vysledek = x * 2;
            return 0;
        }
        """)
    kouzlo("r9_preteceni", "LIGHTNING", """
        int rany[3] = {5, 6, 7};
        int nejvic = 0;
        for (int i = 0; i < 2; i++) { // [EDIT] má projít všechny rány
            if (rany[i] > nejvic) nejvic = rany[i];
        }
        """, "rany[2] * 3", "dokud se nenašla nejsilnější rána, vrací se na tebe", "nejvic < 7")
    kouzlo("r9_vyjimka", "FIRE", """
        int sila = 0;
        int zkouska = 0;
        utok(9, &sila); // [EDIT]
        int stav = utok(9, &zkouska); // [EDIT] pokusný útok má selhat
        """, "sila", "dokud pokusný útok hlásí úspěch (0), vrací se útok na tebe", "stav == 0",
           hint=("Funkce hlásí úspěch nulou a chybu číslem −1. Pojistka povolí, teprve když pokusný útok ohlásí chybu. Které vstupy funkce odmítne?",
                 "The function reports success with zero and failure with −1. The safeguard lets go only when the trial attack reports a failure. Which inputs does the function reject?"),
           uvod="""
        static int utok(int x, int *sila) {
            if (x > 10) return -1;
            *sila = x * 3;
            return 0;
        }
        """)
