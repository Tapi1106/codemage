from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r16_q01",
        "dean",
        ("Barva katedry", "The faculty colour"),
        ("Děkanka přiděluje přednáškovým sálům barvy podle výčtu `Ucebna`. V ukázce `switch` vrací hodnotu a šipka odděluje případ od výsledku.", "The dean gives lecture rooms colours by the `Ucebna` (classroom) enum. In the example `switch` returns a value and the arrow separates a case from its result."),
        code("void main() {\n    Ucebna sal = Ucebna.HVEZDY;\n    IO.println(switch (sal) {\n        case HVEZDY -> \"modra\";\n        case BYLINY -> \"zelena\";\n    });\n}\n\nenum Ucebna { HVEZDY, BYLINY }"))

    method(lang, "fix",
        "r16_q02",
        "student",
        ("Prohozené poličky", "Swapped shelves"),
        ("Studentka v knihovně řadí knihy podle čísla: 1 jsou mapy, 2 bestiáře (knihy o nestvůrách) a všechna ostatní čísla, i záporná, čekají na zařazení. Metoda štítky prohazuje. Oprav ji, aby vracela `mapa`, `bestiar` nebo `cekarna` podle čísla.", "The student sorts library books by number: 1 is maps, 2 bestiaries (books about monsters) and every other number, negative ones too, waits to be classified. The method swaps the labels. Fix it so it returns `mapa` (map), `bestiar` (bestiary) or `cekarna` (waiting shelf) by the number."),
        "police",
        "String police(int kod) {\n    return switch (kod) {\n        case 1 -> \"bestiar\";\n        case 2 -> \"mapa\";\n        default -> \"cekarna\";\n    };\n}",
        "String police(int kod) {\n    return switch (kod) {\n        case 1 -> \"mapa\";\n        case 2 -> \"bestiar\";\n        default -> \"cekarna\";\n    };\n}",
        [[[1], "mapa"], [[2], "bestiar"], [[-1], "cekarna"]],
        ("Každá větev výrazu vrací výsledek pro právě jeden případ.", "Each branch of the expression returns the result for its own case."))

    method(lang, "modify",
        "r16_q03",
        "lecturer",
        ("Živé sazenice", "Living seedlings"),
        ("Docent si v herbáři zapisuje výšky sazenic a dosud sčítal úplně všechna čísla. Nula ale znamená, že sazenice zatím nevyrostla, a záporné číslo označuje vyřazenou. Uprav proud tak, aby sčítal jen kladné hodnoty. Prázdný seznam dává nulu.", "The lecturer notes seedling heights in the herbarium and used to add up every number. But zero means a seedling has not grown yet and a negative number marks a discarded one. Change the stream to sum positive values only. An empty list gives zero."),
        "vyska",
        "int vyska(List<Integer> vysky) {\n    return vysky.stream().mapToInt(x -> x).sum();\n}",
        "int vyska(List<Integer> vysky) {\n    return vysky.stream().filter(x -> x > 0).mapToInt(x -> x).sum();\n}",
        [[[[4, -1, 7]], 11], [[[-3, 0]], 0], [[[]], 0], [[[5, 2]], 7]],
        ("Před sečtením nejprve vyber hodnoty, které do výsledku patří.", "Select the values to retain before summing."))

    method(lang, "write",
        "r16_q04",
        "examiner",
        ("Rozpis konzultací", "Consultation roster"),
        ("Zkoušející sestavuje rozpis konzultací. Dostane pole zkratek oborů, za každého přihlášeného jednu, a zkratku, která ho zajímá. Spočítej si do mapy, kolikrát se která objevuje, a vrať počet pro tu hledanou. Zkratky porovnávej přesně. Když hledaná chybí, vrať nulu.", "The examiner is drawing up a consultation roster. They receive an array of subject codes, one per applicant, and the code they are interested in. Count in a map how often each appears and return the count for the requested one. Match codes exactly. A missing code gives zero."),
        "konzultace",
        "int konzultace(String[] obory, String obor) {\n    return 0;\n}",
        "int konzultace(String[] obory, String obor) {\n    Map<String, Integer> rozpis = new HashMap<>();\n    for (String kod : obory) {\n        rozpis.merge(kod, 1, Integer::sum);\n    }\n    return rozpis.getOrDefault(obor, 0);\n}",
        [[[["M", "B", "M"], "M"], 2], [[["A", "B", "A"], "B"], 1], [[[], "A"], 0], [[["a"], "A"], 0]],
        ("V mapě je zkratka oboru klíčem a počet výskytů hodnotou.", "In the map the subject code is the key and its count is the value."))

    method(lang, "write",
        "r16_q05",
        "student",
        ("Záznam ze skleníku", "Greenhouse readings"),
        ("Studentka zapsala ve skleníku do dvou stejně dlouhých polí názvy odrůd a výšky rostlin. Vytvoř z nich záznamy `Sazeni` a sečti výšky rostlin odrůdy `hledana`. Názvy porovnávej přesně. Neznámá odrůda i prázdná pole dají 0.", "In the greenhouse the student wrote variety names and plant heights into two equally long arrays. Build `Sazeni` (planting) records from them and total the heights of plants of variety `hledana`. Match names exactly. An unknown variety or empty arrays give 0."),
        "odruda",
        "int odruda(String[] znacky, int[] vysky, String hledana) {\n    return 0;\n}\n\nrecord Sazeni(String znacka, int vyska) {}",
        "int odruda(String[] znacky, int[] vysky, String hledana) {\n    List<Sazeni> sazenice = new ArrayList<>();\n    for (int i = 0; i < znacky.length; i++) {\n        sazenice.add(new Sazeni(znacky[i], vysky[i]));\n    }\n    return sazenice.stream().filter(s -> s.znacka().equals(hledana))\n        .mapToInt(s -> s.vyska()).sum();\n}\n\nrecord Sazeni(String znacka, int vyska) {}",
        [[[["B", "A", "B"], [3, 9, 7], "B"], 10], [[["A", "B"], [8, 4], "A"], 8], [[[], [], "X"], 0], [[["B"], [5], "b"], 0]],
        ("Proud může nejprve vybrat odrůdu a pak pracovat jen s její výškou.", "A stream can select a variety before extracting the height."))

    method(lang, "write",
        "r16_q06",
        "lecturer",
        ("Rozpis světel kopule", "Dome lighting schedule"),
        ("Docent předává výšku clony v centimetrech. Do 0 včetně je tma, od 1 do 20 přítmí, nad 20 světlo. Vrať text `tma`, `pritmi` nebo `svetlo`. Použij výčet `Svetlo` (hodnoty `TMA`, `PRITMI` a `DEN`) a výraz `switch`.", "The lecturer sends the shutter height in centimetres. At 0 or below it is dark, from 1 to 20 it is dim, and above 20 it is light. Return the text `tma` (dark), `pritmi` (dim) or `svetlo` (light). Use the `Svetlo` enum (values `TMA`, `PRITMI` and `DEN`) and a switch expression."),
        "kopule",
        "String kopule(int cm) {\n    return \"\";\n}\n\nenum Svetlo { TMA, PRITMI, DEN }",
        "String kopule(int cm) {\n    Svetlo stav = cm <= 0 ? Svetlo.TMA : cm <= 20 ? Svetlo.PRITMI : Svetlo.DEN;\n    return switch (stav) {\n        case TMA -> \"tma\";\n        case PRITMI -> \"pritmi\";\n        case DEN -> \"svetlo\";\n    };\n}\n\nenum Svetlo { TMA, PRITMI, DEN }",
        [[[15], "pritmi"], [[21], "svetlo"], [[20], "pritmi"], [[0], "tma"]],
        ("Celá výška patří do jednoho ze tří stavů výčtu.", "Every height belongs to one of the three enum states."))

    method(lang, "write",
        "r16_boss",
        "dean",
        ("Granty na pozorování", "Observation grants"),
        ("Děkanka přiděluje grant na pozorování. Ve dvou stejně dlouhých polích má u každé výpravy jméno oboru a délku pozorování v minutách. Použij záznam `Pozorovani`, sečti kladné minuty pro každý obor a vrať jméno oboru s nejvyšším součtem. Při shodě vyhrává jméno, které je dřív v abecedě: `a.compareTo(b)` je záporné, když `a` patří před `b`. Když žádná výprava nemá kladné minuty, vrať prázdný text.", "The dean is awarding an observation grant. Two equally long arrays hold each expedition's subject name and its observation time in minutes. Use the `Pozorovani` (observation) record, total the positive minutes of each subject and return the subject with the greatest total. A tie goes to the name that comes first alphabetically: `a.compareTo(b)` is negative when `a` comes before `b`. If no expedition has positive minutes, return empty text."),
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
        ("Nech v seznamu jen značky dlouhé aspoň 2 znaky.", "Keep only labels at least 2 characters long."),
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
