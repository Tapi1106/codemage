from kit import check_code, code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r15_q01",
        "toolmaster",
        ("Zkušební závaží", "The test weight"),
        ("Mistryně zavěsí na dvojitou kladku zkušební závaží 4 a zkontroluje, co kladka udělá. Kontrola se ozve výjimkou jen tehdy, když výsledek nesedí. Sleduj, jak se výsledek porovnává s očekáváním.", "The toolmaster hangs a test weight of 4 on a double pulley and checks what it does. The check complains with an exception only when the result is wrong. Watch how the result is compared with what was expected."),
        code("void main() {\n    int zaber = 4 * 2;\n    if (zaber != 8) {\n        throw new IllegalStateException(\"kladka\");\n    }\n    IO.println(zaber);\n}"))

    method(lang, "fix",
        "r15_q02",
        "inspector",
        ("Chybějící poslední nýtek", "The missing last rivet"),
        ("Kontrolor hledá prasklé nýty v poli měření. Záporné číslo označuje prasklý nýt. Oprav metodu tak, aby spočítala celý vzorek, včetně posledního kusu. Bez měření vrať 0.", "The inspector looks for cracked rivets in an array of readings. A negative reading marks a cracked rivet. Fix the method to count the entire sample, including the last rivet. Return 0 for no readings."),
        "praskle",
        "int praskle(int[] mereni) {\n    int pocet = 0;\n    for (int i = 0; i < mereni.length - 1; i++) {\n        if (mereni[i] < 0) {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        "int praskle(int[] mereni) {\n    int pocet = 0;\n    for (int i = 0; i < mereni.length; i++) {\n        if (mereni[i] < 0) {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        [[[[-3, 5, -2]], 2], [[[1, -1]], 1], [[[]], 0], [[[0]], 0]],
        ("Zkus si projít pole s jediným záporným měřením.", "Trace an array with just one negative reading."))

    method(lang, "modify",
        "r15_q03",
        "mechanic",
        ("Dubová zarážka", "The oak stop"),
        ("Zarážka v mechanikově dílně zatím hlídá jen to, aby se klapka neotevřela víc než na `maximum`. Uprav metodu tak, aby výsledek nebyl ani pod nulou, ani nad nezáporným `maximum`. Záporný požadavek dá nulu.", "The stop in the mechanic's workshop only keeps the flap from opening more than `maximum`. Change the method so the result is neither below zero nor above the non-negative `maximum`. A negative request gives zero."),
        "skvirka",
        "int skvirka(int pozadavek, int maximum) {\n    return Math.min(pozadavek, maximum);\n}",
        "int skvirka(int pozadavek, int maximum) {\n    return Math.max(0, Math.min(pozadavek, maximum));\n}",
        [[[-4, 9], 0], [[13, 9], 9], [[5, 9], 5], [[3, 0], 0]],
        ("Potřebuješ ohlídat spodní i horní mez.", "You need both a lower and an upper bound."))

    method(lang, "write",
        "r15_q04",
        "tester",
        ("Čára na měrce", "Line on the gauge"),
        ("Zkoušečka potřebuje v poli měření najít první místo, kde je hodnota aspoň `mez`. Vrať jeho index. Když na mez nedosáhne žádná hodnota, vrať -1.", "The tester needs the first place in an array of readings where the value is at least `mez`. Return its index. If no value reaches the limit, return -1."),
        "prvni",
        "int prvni(int[] mereni, int mez) {\n    return 0;\n}",
        "int prvni(int[] mereni, int mez) {\n    for (int i = 0; i < mereni.length; i++) {\n        if (mereni[i] >= mez) {\n            return i;\n        }\n    }\n    return -1;\n}",
        [[[[2, 6, 9], 6], 1], [[[8, 5], 4], 0], [[[], 1], -1], [[[3], 4], -1]],
        ("Okamžitý návrat zachová první nalezený index.", "Returning immediately preserves the first match."))

    method(lang, "fix",
        "r15_q05",
        "inspector",
        ("Pruhy na protokolu", "Stripes on the inspection sheet"),
        ("Kontrolor čte zápis z měřidla. Závadu značí jen velké `X`, všechny ostatní znaky, i malé `x`, jsou v pořádku. Metoda teď počítá špatné písmeno. Oprav ji. Prázdný zápis dá 0.", "The inspector reads a gauge record. Only a capital `X` marks a fault, while every other character, including a lowercase `x`, is fine. The method counts the wrong letter. Fix it. An empty record gives 0."),
        "zavady",
        "int zavady(String protokol) {\n    int pocet = 0;\n    for (int i = 0; i < protokol.length(); i++) {\n        if (protokol.charAt(i) == 'x') {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        "int zavady(String protokol) {\n    int pocet = 0;\n    for (int i = 0; i < protokol.length(); i++) {\n        if (protokol.charAt(i) == 'X') {\n            pocet++;\n        }\n    }\n    return pocet;\n}",
        [[["X-x-X"], 2], [["xx"], 0], [[""], 0]],
        ("Zaměř se na velikost písmene v porovnání.", "Check the letter case in the comparison."))

    kontrola(lang, "r15_q06", "mechanic", ("Zkouška tlaku", "Pressure check"),
        ("Pružina smí pracovat od tlaku 3 do 8 včetně a má to hlídat metoda `snese(int tlak)`. Napiš do `zkus` kontroly: "
         "zavolej ji s tlaky na mezích i těsně za nimi a při špatné odpovědi vyhoď `IllegalStateException`. "
         "Kontrola musí správnou verzi nechat projít a chybnou odhalit. Metodu pod `zkus` neupravuj, zkouška ji nahradí.",
         "The spring works from pressure 3 through 8 inclusive and the method `snese(int tlak)` should watch over that. Write checks in `zkus`: "
         "call it at the bounds and just beyond them and throw `IllegalStateException` on a wrong answer. "
         "Your checks must let the correct version pass and catch a faulty one. Leave the method below `zkus` alone, the test replaces it."),
        ["!snese(3)", "!snese(8)", "snese(2)", "snese(9)"],
        "boolean snese(int tlak) { return tlak >= 3 && tlak <= 8; }",
        ["boolean snese(int tlak) { return tlak > 3 && tlak <= 8; }",
         "boolean snese(int tlak) { return tlak >= 3 && tlak < 8; }",
         "boolean snese(int tlak) { return tlak >= 3; }"])

    kontrola(lang, "r15_q07", "inspector", ("Stopy po měrce", "Gauge marks"),
        ("Metoda `mezera(String otisk)` má spočítat obyčejné mezery v celém nápisu, i na začátku a na konci. "
         "Prázdný nápis dává nulu. Napiš do `zkus` kontroly, které při špatném výsledku vyhodí `IllegalStateException`. "
         "Metodu pod `zkus` neupravuj, zkouška ji nahradí.",
         "The method `mezera(String otisk)` should count the ordinary spaces in the whole text, including the start and end. "
         "Empty text gives zero. Write checks in `zkus` that throw `IllegalStateException` on a wrong result. "
         "Leave the method below `zkus` alone, the test replaces it."),
        ['mezera(" A ") != 2', 'mezera("x  y") != 2', 'mezera("") != 0'],
        mezery("otisk", "0", "otisk.length()"),
        [mezery("otisk.trim()", "0", "otisk.length()"),
         mezery("otisk", "0", "otisk.length()", "return Math.min(pocet, 1);"),
         mezery("otisk", "0", "otisk.length()", "return pocet + 1;")])

    kontrola(lang, "r15_boss", "toolmaster", ("Přejímka nového posuvu", "Accepting the new feed"),
        ("Mistryně chce prověřit nový posuv, metodu `posuv(int[] kroky, int doraz)`. Jezdec začíná na nule, "
         "každé číslo v `kroky` ho posune dopředu nebo, když je záporné, zpátky a po každém kroku ho zarážky udrží mezi nulou a `doraz` včetně. "
         "Metoda vrací konečnou polohu. Napiš do `zkus` kontroly s `IllegalStateException`: prázdný plán, obě meze i jízdu zpátky od dorazu. "
         "Metodu pod `zkus` neupravuj, zkouška ji nahradí.",
         "The toolmaster wants the new feed checked, the method `posuv(int[] kroky, int doraz)`. The slider starts at zero, "
         "each number in `kroky` moves it forward, or back when negative, and after every step the stops keep it between zero and `doraz` inclusive. "
         "The method returns the final position. Write checks in `zkus` with `IllegalStateException`: an empty plan, both bounds and a run backing away from the stop. "
         "Leave the method below `zkus` alone, the test replaces it."),
        ["posuv(new int[]{10, -2}, 6) != 4", "posuv(new int[]{-5, 2}, 6) != 2",
         "posuv(new int[]{}, 3) != 0", "posuv(new int[]{2}, 0) != 0"],
        posuv("Math.max(0, Math.min(doraz, poloha + krok))"),
        [posuv("poloha + krok", "Math.max(0, Math.min(doraz, poloha))"),
         posuv("Math.min(doraz, poloha + krok)"),
         posuv("Math.max(0, Math.min(doraz, poloha + krok))", "kroky.length == 0 ? 1 : poloha")])

    field(lang, 15,
        ("Oprav kontrolu: projít má i váha přesně 5.", "Fix the check: a weight of exactly 5 must pass too."),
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
        ("Vrať `true` pro sudé číslo. Nula je také sudá.", "Return `true` for an even number. Zero is even too."),
        "boolean sude(int cislo)",
        "return cislo != 0 && cislo % 2 == 0;",
        "return cislo % 2 == 0;",
        [[[0], True], [[7], False], [[-2], True]])

    field(lang, 15,
        ("Vrať nápis bez mezer na začátku a na konci.", "Return the sign text without surrounding spaces."),
        "String cisty(String zapis)",
        "zapis.trim(); return zapis;",
        "return zapis.trim();",
        [[[" A "], "A"], [["B "], "B"], [[""], ""]])

    field(lang, 15,
        ("Vrať velikost opotřebení bez znaménka, tedy absolutní hodnotu měření.", "Return the amount of wear without its sign, that is, the absolute value of the reading."),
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
               hints=[("Chyba se nejčastěji schová na samých mezích. Spočítej, co má pro takový vstup vyjít, a porovnej to s tím, co metoda vrátí.",
                       "Bugs most often hide right at the bounds. Work out what such an input should give and compare it with what the method returns.")])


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
