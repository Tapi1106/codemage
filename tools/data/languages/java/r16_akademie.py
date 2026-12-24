from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r16_q01",
        "dean",
        ("Barva katedry", "The faculty colour"),
        ("Děkan označuje přednáškové sály podle výčtu. V ukázce `switch` vrací hodnotu, šipka odděluje případ od výsledku.", "The dean marks lecture rooms using an enum. In the example `switch` returns a value; the arrow separates a case from its result."),
        code("void main() {\n    Ucebna sal = Ucebna.HVEZDY;\n    IO.println(switch (sal) {\n        case HVEZDY -> \"modra\";\n        case BYLINY -> \"zelena\";\n    });\n}\n\nenum Ucebna { HVEZDY, BYLINY }"))

    method(lang, "fix",
        "r16_q02",
        "student",
        ("Prohozené poličky", "Swapped shelves"),
        ("Student má kódy knih 1 pro mapy, 2 pro bestiáře. Ostatní čísla značí nezařazenou knihu. Oprav štítek `mapa`, `bestiar` nebo `cekarna` podle kódu. Záporný kód patří do čekárny.", "The student uses catalogue code 1 for maps and 2 for bestiaries. All other numbers mark unclassified books. Correct the `mapa`, `bestiar` or `cekarna` label. A negative code belongs in `cekarna`."),
        "police",
        "String police(int kod) {\n    return switch (kod) {\n        case 1 -> \"bestiar\";\n        case 2 -> \"mapa\";\n        default -> \"cekarna\";\n    };\n}",
        "String police(int kod) {\n    return switch (kod) {\n        case 1 -> \"mapa\";\n        case 2 -> \"bestiar\";\n        default -> \"cekarna\";\n    };\n}",
        [[[1], "mapa"], [[2], "bestiar"], [[-1], "cekarna"]],
        ("Každá větev výrazu vrací výsledek pro právě jeden případ.", "Each branch of the expression returns the result for its own case."))

    method(lang, "modify",
        "r16_q03",
        "lecturer",
        ("Živé sazenice", "Living seedlings"),
        ("Přednášející v herbáři dřív sčítal všechny výšky. Uprav proud tak, aby sčítal jen kladné hodnoty. Nula je klid, záporná hodnota označuje vyřazenou sazenici. Prázdný seznam dává nulu.", "The herbarium lecturer used to total all heights. Change the stream to sum positive values only. Zero denotes dormancy and a negative value means a discarded seedling. An empty list gives zero."),
        "vyska",
        "int vyska(List<Integer> vysky) {\n    return vysky.stream().mapToInt(x -> x).sum();\n}",
        "int vyska(List<Integer> vysky) {\n    return vysky.stream().filter(x -> x > 0).mapToInt(x -> x).sum();\n}",
        [[[[4, -1, 7]], 11], [[[-3, 0]], 0], [[[]], 0], [[[5, 2]], 7]],
        ("Před sečtením nejprve vyber hodnoty, které do výsledku patří.", "Select the values to retain before summing."))

    method(lang, "write",
        "r16_q04",
        "examiner",
        ("Rozpis konzultací", "Consultation roster"),
        ("Zkoušející dostane seznam značek oborů a značku, kterou má vyhledat. Spočítej výskyty po skupinách podle shodného textu a vrať počet pro hledaný obor. Chybějící obor má výsledek nula.", "The examiner receives a list of subject codes and a code to look up. Tally occurrences by exact text and return the count for the requested subject. A missing subject yields zero."),
        "konzultace",
        "int konzultace(String[] obory, String obor) {\n    return 0;\n}",
        "int konzultace(String[] obory, String obor) {\n    Map<String, Integer> rozpis = new HashMap<>();\n    for (String kod : obory) {\n        rozpis.merge(kod, 1, Integer::sum);\n    }\n    return rozpis.getOrDefault(obor, 0);\n}",
        [[[["M", "B", "M"], "M"], 2], [[["A", "B", "A"], "B"], 1], [[[], "A"], 0], [[["a"], "A"], 0]],
        ("Počty oborů jsou hodnoty mapy; značky jsou klíče.", "Subject counts are map values; subject codes are keys."))

    method(lang, "write",
        "r16_q05",
        "student",
        ("Záznam ze skleníku", "Greenhouse readings"),
        ("Student má stejně dlouhá pole označení a výšek. Vytvoř z nich záznamy `Sazeni`, pak sečti výšku rostlin s požadovaným označením. Označení porovnej přesně. Neznámá odrůda a prázdné pole dají 0.", "The student has corresponding arrays of labels and heights. Build `Sazeni` records and total the heights of plants with the requested label. Match labels exactly. An unknown variety or empty input yields 0."),
        "odruda",
        "int odruda(String[] znacky, int[] vysky, String hledana) {\n    return 0;\n}\n\nrecord Sazeni(String znacka, int vyska) {}",
        "int odruda(String[] znacky, int[] vysky, String hledana) {\n    List<Sazeni> sazenice = new ArrayList<>();\n    for (int i = 0; i < znacky.length; i++) {\n        sazenice.add(new Sazeni(znacky[i], vysky[i]));\n    }\n    return sazenice.stream().filter(s -> s.znacka().equals(hledana))\n        .mapToInt(s -> s.vyska()).sum();\n}\n\nrecord Sazeni(String znacka, int vyska) {}",
        [[[["B", "A", "B"], [3, 9, 7], "B"], 10], [[["A", "B"], [8, 4], "A"], 8], [[[], [], "X"], 0], [[["B"], [5], "b"], 0]],
        ("Proud může nejprve vybrat odrůdu a pak pracovat jen s její výškou.", "A stream can select a variety before extracting the height."))

    method(lang, "write",
        "r16_q06",
        "lecturer",
        ("Rozpis světel kopule", "Dome lighting schedule"),
        ("Přednášející předává výšku clony v centimetrech. Do 0 včetně je tma, od 1 do 20 přítmí, nad 20 světlo. Vrať `tma`, `pritmi` či `svetlo` použitím výčtu `Svetlo` a výrazu `switch`.", "The lecturer sends the shutter height in centimetres. At 0 or below it is dark, from 1 to 20 it is dim, and above 20 it is light. Return `tma`, `pritmi` or `svetlo` using the `Svetlo` enum and a switch expression."),
        "kopule",
        "String kopule(int cm) {\n    return \"\";\n}\n\nenum Svetlo { TMA, PRITMI, DEN }",
        "String kopule(int cm) {\n    Svetlo stav = cm <= 0 ? Svetlo.TMA : cm <= 20 ? Svetlo.PRITMI : Svetlo.DEN;\n    return switch (stav) {\n        case TMA -> \"tma\";\n        case PRITMI -> \"pritmi\";\n        case DEN -> \"svetlo\";\n    };\n}\n\nenum Svetlo { TMA, PRITMI, DEN }",
        [[[15], "pritmi"], [[21], "svetlo"], [[20], "pritmi"], [[0], "tma"]],
        ("Celá výška patří do jednoho ze tří stavů výčtu.", "Every height belongs to one of the three enum states."))

    method(lang, "write",
        "r16_boss",
        "dean",
        ("Granty na pozorování", "Observation grants"),
        ("Děkan porovnává výpravy. Stejně dlouhá pole nesou jméno oboru a délku pozorování v minutách. Použij záznam `Pozorovani`. Sečti kladné minuty podle oboru a vrať jméno s nejvyšším součtem. Při shodě vyhrává abecedně dřívější jméno podle `String.compareTo`. Pokud žádná výprava nepřispěla, vrať prázdný text.", "The dean compares expeditions. Corresponding arrays carry subject names and observation times in minutes. Use the `Pozorovani` record. Total positive minutes by subject and return the name with the greatest total. Break ties by choosing the earlier name according to `String.compareTo`. Return empty text if no expedition contributed."),
        "grant",
        "String grant(String[] obory, int[] minuty) {\n    return \"\";\n}\n\nrecord Pozorovani(String obor, int minuty) {}",
        "String grant(String[] obory, int[] minuty) {\n    List<Pozorovani> cesty = new ArrayList<>();\n    for (int i = 0; i < obory.length; i++) {\n        cesty.add(new Pozorovani(obory[i], minuty[i]));\n    }\n    Map<String, Integer> soucty = new HashMap<>();\n    for (Pozorovani cesta : cesty.stream().filter(p -> p.minuty() > 0).toList()) {\n        soucty.merge(cesta.obor(), cesta.minuty(), Integer::sum);\n    }\n    String vitez = \"\";\n    int nejvic = 0;\n    for (var radek : soucty.entrySet()) {\n        String obor = radek.getKey();\n        int doba = radek.getValue();\n        if (doba > nejvic || (doba == nejvic && obor.compareTo(vitez) < 0)) {\n            vitez = obor;\n            nejvic = doba;\n        }\n    }\n    return vitez;\n}\n\nrecord Pozorovani(String obor, int minuty) {}",
        [[[["B", "A", "B"], [8, 10, 7]], "B"], [[["Z", "A"], [6, 6]], "A"], [[["X"], [-3]], ""], [[[], []], ""]],
        ("Seskup nejprve všechny platné časy, pak porovnej výsledné skupiny.", "Group the valid times before comparing the resulting groups."))

    field(lang, 16,
        ("Sečti pouze kladné časy v seznamu.", "Sum just the positive times in the list."),
        "int kladne(List<Integer> casy)",
        "return casy.stream().mapToInt(x -> x).sum();",
        "return casy.stream().filter(x -> x > 0).mapToInt(x -> x).sum();",
        [[[[4, -7, 8]], 12], [[[-8]], 0], [[[]], 0]])

    field(lang, 16,
        ("Výsledný seznam má obsahovat pouze značky délky alespoň 2.", "Keep only labels at least 2 characters long."),
        "List<String> znacky(List<String> vstup)",
        "return vstup.stream().filter(s -> s.length() > 2).toList();",
        "return vstup.stream().filter(s -> s.length() >= 2).toList();",
        [[[["A", "AB", "ABC"]], ["AB", "ABC"]], [[["QQ", "R"]], ["QQ"]], [[[]], []]])

    field(lang, 16,
        ("Vrať celkový počet znaků ve všech štítcích.", "Return the total character count of all labels."),
        "int znaky(List<String> stitky)",
        "return stitky.size();",
        "return stitky.stream().mapToInt(String::length).sum();",
        [[[["A", "BBB"]], 4], [[[""]], 0], [[[]], 0]])

    field(lang, 16,
        ("Vrať text `rud` pro 1, `led` pro 2 a `bez` jinak.", "Return `rud` for 1, `led` for 2 and `bez` otherwise."),
        "String prvek(int kod)",
        "return switch (kod) { case 1 -> \"rud\"; case 2 -> \"led\"; default -> \"rud\"; };",
        "return switch (kod) { case 1 -> \"rud\"; case 2 -> \"led\"; default -> \"bez\"; };",
        [[[2], "led"], [[9], "bez"], [[1], "rud"]])

    field(lang, 16,
        ("Vytvoř seznam délek řádků v původním pořadí.", "Build a list of line lengths in the original order."),
        "List<Integer> delky(List<String> radky)",
        "return radky.stream().map(s -> 0).toList();",
        "return radky.stream().map(String::length).toList();",
        [[[["abc", "x"]], [3, 1]], [[["", "jj"]], [0, 2]], [[[]], []]])
