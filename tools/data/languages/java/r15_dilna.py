from kit import check_code, code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r15_q01",
        "toolmaster",
        ("Zkušební závaží", "The test weight"),
        ("Mistr upne zkušební závaží 4 a ověří dvojitou kladku. Test se ozve jen při nesouladu. Sleduj rozdíl mezi výsledkem kladky a očekáváním.", "The toolmaster mounts a test weight of 4 and checks a double pulley. The test only complains when there is a mismatch. Look at the difference between the result and the expectation."),
        code("void main() {\n    int zaber = 4 * 2;\n    if (zaber != 8) {\n        throw new IllegalStateException(\"kladka\");\n    }\n    IO.println(zaber);\n}"))

    method(lang, "fix",
        "r15_q02",
        "inspector",
        ("Chybějící poslední nýtek", "The missing last rivet"),
        ("Inspektor hledá prasklé nýty v poli měření. Záporné číslo označuje prasklý nýt. Oprav metodu tak, aby spočítala celý vzorek, včetně posledního kusu. Bez měření vrať 0.", "The inspector looks for cracked rivets in an array of readings. A negative reading marks a cracked rivet. Fix the method to count the entire sample, including the last rivet. Return 0 for no readings."),
        "praskle",
        "int praskle(int[] mereni) {\n    int pocet = 0;\n    for (int i = 0; i < mereni.length - 1; i++) {\n        if (mereni[i] < 0) {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        "int praskle(int[] mereni) {\n    int pocet = 0;\n    for (int i = 0; i < mereni.length; i++) {\n        if (mereni[i] < 0) {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        [[[[-3, 5, -2]], 2], [[[1, -1]], 1], [[[]], 0], [[[0]], 0]],
        ("Zkus si projít pole s jediným záporným měřením.", "Trace an array with just one negative reading."))

    method(lang, "modify",
        "r15_q03",
        "mechanic",
        ("Dubová zarážka", "The oak stop"),
        ("Mechanikova zarážka omezuje otevření shora hodnotou `maximum`. Uprav metodu se dvěma celými čísly tak, aby výsledek ležel mezi nulou a nezáporným maximem včetně. Záporný požadavek dá nulu.", "The mechanic's stop limits opening to `maximum`. Change the method with two integer inputs so the result lies between zero and the non-negative maximum, inclusive. Negative requests give zero."),
        "skvirka",
        "int skvirka(int pozadavek, int maximum) {\n    return Math.min(pozadavek, maximum);\n}",
        "int skvirka(int pozadavek, int maximum) {\n    return Math.max(0, Math.min(pozadavek, maximum));\n}",
        [[[-4, 9], 0], [[13, 9], 9], [[5, 9], 5], [[3, 0], 0]],
        ("Potřebuješ ohlídat spodní i horní mez.", "You need both a lower and an upper bound."))

    method(lang, "write",
        "r15_q04",
        "tester",
        ("Čára na měrce", "Line on the gauge"),
        ("Zkoušečka potřebuje najít první index, kde hodnota dosahuje meze včetně. Projdi pole celých čísel v původním pořadí a vrať −1, když mez nesplní žádná hodnota.", "The tester needs the first index where a reading reaches an inclusive limit. Scan the integer array in its original order and return −1 if no reading reaches the limit."),
        "prvni",
        "int prvni(int[] mereni, int mez) {\n    return 0;\n}",
        "int prvni(int[] mereni, int mez) {\n    for (int i = 0; i < mereni.length; i++) {\n        if (mereni[i] >= mez) {\n            return i;\n        }\n    }\n    return -1;\n}",
        [[[[2, 6, 9], 6], 1], [[[8, 5], 4], 0], [[[], 1], -1], [[[3], 4], -1]],
        ("Okamžitý návrat zachová první nalezený index.", "Returning immediately preserves the first match."))

    method(lang, "fix",
        "r15_q05",
        "inspector",
        ("Pruhy na protokolu", "Stripes on the inspection sheet"),
        ("Inspektor čte text z měřidla. Každé `X` označuje závadu, ostatní znaky jsou bez závady. Oprav metodu, která zaměňuje písmeno `x` bez závady za `X`. Prázdný text má výsledek 0.", "The inspector reads a gauge report. Each `X` marks a fault; all other characters are clear. Fix the method that treats a lowercase `x` as faulty instead of `X`. Empty text gives 0."),
        "zavady",
        "int zavady(String protokol) {\n    int pocet = 0;\n    for (int i = 0; i < protokol.length(); i++) {\n        if (protokol.charAt(i) == 'x') {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        "int zavady(String protokol) {\n    int pocet = 0;\n    for (int i = 0; i < protokol.length(); i++) {\n        if (protokol.charAt(i) == 'X') {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        [[["X-x-X"], 2], [["xx"], 0], [[""], 0]],
        ("Zaměř se na velikost písmene v porovnání.", "Check the letter case in the comparison."))

    kontrola(lang, "r15_q06", "mechanic", ("Zkouška tlaku", "Pressure check"),
        ("Pružina smí pracovat od tlaku 3 do 8 včetně. Napiš testy metody `snese(int tlak)`. "
         "Volej ji s tlaky na mezích i mimo ně a při nesouladu vyvolej `IllegalStateException`.",
         "The spring works from pressure 3 through 8 inclusive. Write tests for `snese(int tlak)`. "
         "Call it at and outside the bounds and throw `IllegalStateException` on a mismatch."),
        ["!snese(3)", "!snese(8)", "snese(2)", "snese(9)"],
        "boolean snese(int tlak) { return tlak >= 3 && tlak <= 8; }",
        ["boolean snese(int tlak) { return tlak > 3 && tlak <= 8; }",
         "boolean snese(int tlak) { return tlak >= 3 && tlak < 8; }",
         "boolean snese(int tlak) { return tlak >= 3; }"])

    kontrola(lang, "r15_q07", "inspector", ("Stopy po měrce", "Gauge marks"),
        ("Napiš zkoušky metody `mezera(String otisk)`. Má spočítat obyčejné mezery v celém nápisu, "
         "včetně začátku a konce. Prázdný nápis dává nulu.",
         "Write tests for `mezera(String otisk)`. It should count ordinary spaces throughout the text, "
         "including the start and end. Empty text gives zero."),
        ['mezera(" A ") != 2', 'mezera("x  y") != 2', 'mezera("") != 0'],
        mezery("otisk", "0", "otisk.length()"),
        [mezery("otisk.trim()", "0", "otisk.length()"),
         mezery("otisk", "0", "otisk.length()", "return Math.min(pocet, 1);"),
         mezery("otisk", "0", "otisk.length()", "return pocet + 1;")])

    kontrola(lang, "r15_boss", "toolmaster", ("Přejímka nového posuvu", "Accepting the new feed"),
        ("Mistr potřebuje prověřit `posuv(int[] kroky, int doraz)`. Doraz je nezáporný. "
         "Začni na nule a po každém podepsaném kroku omez polohu na interval od nuly po doraz včetně. "
         "Vrať konečnou polohu. Hlídej prázdný plán, jednotlivé meze i jízdu, která se vrací od dorazu.",
         "The toolmaster needs tests for `posuv(int[] kroky, int doraz)`. The upper stop is non-negative. "
         "Start at zero and clamp the position after each signed step to the inclusive interval from zero to the stop. "
         "Return the final position. Check an empty plan, both bounds and a run that backs away from the stop."),
        ["posuv(new int[]{10, -2}, 6) != 4", "posuv(new int[]{-5, 2}, 6) != 2",
         "posuv(new int[]{}, 3) != 0", "posuv(new int[]{2}, 0) != 0"],
        posuv("Math.max(0, Math.min(doraz, poloha + krok))"),
        [posuv("poloha + krok", "Math.max(0, Math.min(doraz, poloha))"),
         posuv("Math.min(doraz, poloha + krok)"),
         posuv("Math.max(0, Math.min(doraz, poloha + krok))", "kroky.length == 0 ? 1 : poloha")])

    field(lang, 15,
        ("Oprav kontrolu: mez 5 platí včetně.", "Fix the check: the limit of 5 is inclusive."),
        "boolean projde(int vaha)",
        "return vaha < 5;",
        "return vaha <= 5;",
        [[[5], True], [[6], False], [[0], True]])

    field(lang, 15,
        ("Vrať pouze poslední číslo neprázdného pole.", "Return just the final number of a nonempty array."),
        "int konec(int[] mereni)",
        "return mereni[mereni.length];",
        "return mereni[mereni.length - 1];",
        [[[[4, 8]], 8], [[[3]], 3], [[[9, 7, 0]], 0]])

    field(lang, 15,
        ("Ujisti se, že nulu počítáš jako sudé číslo.", "Make sure zero counts as even."),
        "boolean sude(int cislo)",
        "return cislo != 0 && cislo % 2 == 0;",
        "return cislo % 2 == 0;",
        [[[0], True], [[7], False], [[-2], True]])

    field(lang, 15,
        ("Vrať vyčištěný nápis bez krajních mezer.", "Return the sign text without surrounding spaces."),
        "String cisty(String zapis)",
        "zapis.trim(); return zapis;",
        "return zapis.trim();",
        [[[" A "], "A"], [["B "], "B"], [[""], ""]])

    field(lang, 15,
        ("Vrať kladnou velikost opotřebení včetně nulového měření.", "Return the absolute amount of wear, including a zero reading."),
        "int opotrebeni(int mereni)",
        "return mereni;",
        "return Math.abs(mereni);",
        [[[-4], 4], [[7], 7], [[0], 0]])



def kontrola(lang, quest_id, giver, title, story, podminky, spravne, chybne):
    solution = "void zkus() {\n" + "".join(
        f'    if ({podminka}) {{\n        throw new IllegalStateException("nesouhlas");\n    }}\n'
        for podminka in podminky
    ) + "}\n"
    # Samostatná kontrola ve hře vyžaduje známou metodu ještě před připojením přípravku.
    declaration = spravne.strip().split("{", 1)[0].strip()
    params = ", ".join(f"Object arg{i}" for i in range(declaration.count(",") + 1))
    fallback = declaration.split("(", 1)[0] + f"({params})"
    fallback += ' { throw new IllegalStateException("chybí zkoušená verze"); }\n'
    solution += "\n" + fallback
    tests = [check_code(spravne, False, "správná verze")]
    tests.extend(check_code(chyba, True, "porušené pravidlo", i == 0)
                 for i, chyba in enumerate(chybne))
    lang.write(quest_id, giver, title, story, "zkus", "void zkus() {\n}\n\n" + fallback, solution, tests,
               hints=[("Zkoušej vstupy, u kterých se správné a chybné chování liší.",
                       "Use inputs for which the correct and faulty behaviour differs.")])


def mezery(priprava, zacatek, konec, vysledek="return pocet;"):
    return code(f"""
        int mezera(String otisk) {{
            otisk = {priprava};
            int pocet = 0;
            for (int i = {zacatek}; i < {konec}; i++) {{
                if (otisk.charAt(i) == ' ') {{
                    pocet++;
                }}
            }}
            {vysledek}
        }}
    """)


def posuv(krok, vysledek="poloha"):
    return code(f"""
        int posuv(int[] kroky, int doraz) {{
            int poloha = 0;
            for (int krok : kroky) {{
                poloha = {krok};
            }}
            return {vysledek};
        }}
    """)
