from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r17_q01",
        "grandmaster",
        ("Evidence Rady I: Čitelné lístky", "Council register I: Readable slips"),
        ("Rada chce mít na zimu přehled dodávek. První díl ukazuje, jak z lístku `dvur,kusy` vznikne záznam. Spusť ukázku a všimni si, že rozdělení textu, převod na číslo i kontrola počtu jsou na jednom místě. Další díly už pracují s hotovými záznamy.", "The Council wants an overview of deliveries for the winter. Part one shows how a `yard,count` slip becomes a record. Run the example and notice that splitting the text, parsing the number and checking it all live in one place. The later parts work with finished records."),
        code("void main() {\n    Dodavka dodavka = precti(\"U studny,12\");\n    IO.println(dodavka.dvur() + \":\" + dodavka.kusy());\n}\n\nDodavka precti(String listek) {\n    String[] casti = listek.split(\",\");\n    int kusy = Integer.parseInt(casti[1]);\n    if (kusy < 0) {\n        throw new IllegalArgumentException(\"kusy\");\n    }\n    return new Dodavka(casti[0], kusy);\n}\n\nrecord Dodavka(String dvur, int kusy) {}"))

    method(lang, "modify",
        "r17_q02",
        "artisan",
        ("Evidence Rady II: Součet na objednávku", "Council register II: A yard total"),
        ("Řemeslnice má ve dvou stejně dlouhých polích jména dvorů a nezáporné počty dodaných kusů. Metoda z nich sestaví záznamy dodávek a zatím sčítá celý den. Uprav ji, aby sečetla jen dodávky dvora `hledany` (jméno musí sedět přesně). O tom, co se počítá, rozhoduje rozhraní `Vyber`. Když dvůr v polích není, vrať 0.", "The artisan holds yard names and non-negative delivered counts in two equally long arrays. The method builds delivery records from them and so far totals the whole day. Change it to total only the deliveries of yard `hledany` (the name must match exactly). The `Vyber` (selection) interface decides what counts. Return 0 if the yard is not there."),
        "seznam",
        "int seznam(String[] dvory, int[] kusy, String hledany) {\n    List<Dodavka> denik = new ArrayList<>();\n    for (int i = 0; i < dvory.length; i++) {\n        denik.add(new Dodavka(dvory[i], kusy[i]));\n    }\n    Vyber vyber = d -> true;\n    return denik.stream().filter(d -> vyber.patri(d)).mapToInt(d -> d.kusy()).sum();\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        "int seznam(String[] dvory, int[] kusy, String hledany) {\n    List<Dodavka> denik = new ArrayList<>();\n    for (int i = 0; i < dvory.length; i++) {\n        denik.add(new Dodavka(dvory[i], kusy[i]));\n    }\n    Vyber vyber = d -> d.dvur().equals(hledany);\n    return denik.stream().filter(d -> vyber.patri(d)).mapToInt(d -> d.kusy()).sum();\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        [[[["A", "B", "A"], [1, 9, 3], "A"], 4], [[["A", "B"], [3, 7], "B"], 7], [[[], [], "A"], 0], [[["A"], [9], "a"], 0]],
        ("Dodávku nejprve posuď podle dvora a teprve pak přičti počet.", "Decide whether each delivery belongs to the yard before adding its count."))

    method(lang, "write",
        "r17_boss",
        "grandmaster",
        ("Evidence Rady III: Veřejný přehled", "Council register III: Public report"),
        ("Rada chce vyvěsit přehled pro dvůr `cil`. Dostaneš pole lístků `dvur,kusy`. Jméno dvora je vždy vyplněné, ale počet někdy nejde převést na číslo. Lístek s takovým nebo se záporným počtem je chybný a záznam `Dodavka` z něj nevzniká, připravená metoda `precti` u něj vyhodí výjimku. Vrať text `soucet:pocet:odmitnuto`: součet kusů a počet platných lístků dvora `cil` a počet chybných lístků ze všech dvorů. I platná dodávka s nulou kusů se počítá. Prázdné pole dá `0:0:0`.", "The Council wants to post a summary for yard `cil`. You receive an array of `yard,count` slips. The yard name is always filled in, but the count sometimes cannot be turned into a number. Such a slip, or one with a negative count, is faulty and makes no `Dodavka` (delivery) record: the ready-made `precti` method throws an exception for it. Return `total:count:rejected`: the total and number of valid slips of yard `cil`, and the number of faulty slips from all yards. A valid delivery of zero still counts. An empty array gives `0:0:0`."),
        "vyveska",
        "String vyveska(String[] listky, String cil) {\n    return \"\";\n}\n\nDodavka precti(String listek) {\n    String[] casti = listek.split(\",\");\n    int kusy = Integer.parseInt(casti[1]);\n    if (kusy < 0) {\n        throw new IllegalArgumentException(\"kusy\");\n    }\n    return new Dodavka(casti[0], kusy);\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        "String vyveska(String[] listky, String cil) {\n    List<Dodavka> denik = new ArrayList<>();\n    int spatne = 0;\n    for (String listek : listky) {\n        try {\n            denik.add(precti(listek));\n        } catch (NumberFormatException chyba) {\n            spatne++;\n        } catch (IllegalArgumentException chyba) {\n            spatne++;\n        }\n    }\n    Vyber vyber = d -> d.dvur().equals(cil);\n    List<Dodavka> den = denik.stream().filter(d -> vyber.patri(d)).toList();\n    int soucet = den.stream().mapToInt(d -> d.kusy()).sum();\n    return soucet + \":\" + den.size() + \":\" + spatne;\n}\n\nDodavka precti(String listek) {\n    String[] casti = listek.split(\",\");\n    int kusy = Integer.parseInt(casti[1]);\n    if (kusy < 0) {\n        throw new IllegalArgumentException(\"kusy\");\n    }\n    return new Dodavka(casti[0], kusy);\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        [[[["A,6", "A,4", "B,8", "A,?", "B,-4"], "A"], "10:2:2"], [[["B,0", "B,8", "A,12"], "B"], "8:2:0"], [[[], "A"], "0:0:0"], [[["B,4", "B,-1"], "A"], "0:0:1"]],
        ("Počítej chyby při čtení všech lístků. Výběr dvora patří až nad hotové záznamy.", "Count faults while reading every slip. Select the yard only after building the records."))

    field(lang, 17,
        ("Vrať název dvora z lístku `dvur,kusy`.", "Return the yard name from a `yard,count` slip."),
        "String dvur(String listek)",
        "return listek.split(\",\")[1];",
        "return listek.split(\",\")[0];",
        [[["Hrad,5"], "Hrad"], [["Dvur,0"], "Dvur"], [["A,7"], "A"]])

    field(lang, 17,
        ("Vrať počet z platného lístku `dvur,kusy`.", "Return the count on a valid `yard,count` slip."),
        "int mnozstvi(String listek)",
        "return listek.split(\",\").length;",
        "return Integer.parseInt(listek.split(\",\")[1]);",
        [[["Hrad,5"], 5], [["Dvur,0"], 0], [["A,17"], 17]])

    field(lang, 17,
        ("Spočítej pouze záznamy se shodným názvem dvora.", "Count records with the exact yard name."),
        "int shody(List<String> radky, String cil)",
        "return radky.size();",
        "return radky.stream().filter(jmeno -> jmeno.equals(cil)).toList().size();",
        [[[["A", "A", "B"], "A"], 2], [[["B"], "A"], 0], [[[], "A"], 0]])

    field(lang, 17,
        ("Vrať počet kusů v dodávce. Záporný počet je chyba v zápisu, za ten vrať 0.", "Return the number of items in a delivery. A negative count is a recording mistake, so return 0 for it."),
        "int schval(int kusy)",
        "return kusy;",
        "return Math.max(0, kusy);",
        [[[-4], 0], [[7], 7], [[0], 0]])

    field(lang, 17,
        ("Slož vývěsku `dvur:soucet:pocet` v tomto pořadí.", "Build the notice `yard:total:count` in that order."),
        "String vyves(String dvur, int soucet, int pocet)",
        "return dvur + \":\" + pocet + \":\" + soucet;",
        "return dvur + \":\" + soucet + \":\" + pocet;",
        [[["A", 5, 2], "A:5:2"], [["B", 0, 1], "B:0:1"], [["X", 0, 0], "X:0:0"]])
