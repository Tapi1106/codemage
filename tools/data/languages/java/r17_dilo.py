from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r17_q01",
        "grandmaster",
        ("Evidence Rady I: Čitelné lístky", "Council register I: Readable slips"),
        ("Rada chce evidenci dodávek na zimu. První část převádí lístek `dvur,kusy` na záznam. Spusť ukázku a sleduj, jak rozdělení textu, převod a kontrola počtu patří na jedno místo. Další část dostane už hotové záznamy.", "The Council needs a register of winter deliveries. Part one turns a `yard,count` slip into a record. Run the example and watch how splitting, parsing and validation share one place. The next part receives completed records."),
        code("void main() {\n    Dodavka dodavka = precti(\"U studny,12\");\n    IO.println(dodavka.dvur() + \":\" + dodavka.kusy());\n}\n\nDodavka precti(String listek) {\n    String[] casti = listek.split(\",\");\n    int kusy = Integer.parseInt(casti[1]);\n    if (kusy < 0) {\n        throw new IllegalArgumentException(\"kusy\");\n    }\n    return new Dodavka(casti[0], kusy);\n}\n\nrecord Dodavka(String dvur, int kusy) {}"))

    method(lang, "modify",
        "r17_q02",
        "artisan",
        ("Evidence Rady II: Součet na objednávku", "Council register II: A yard total"),
        ("Řemeslnice má dvě stejně dlouhá pole, dvory a nezáporné počty kusů. Metoda sestavuje záznamy dodávek a dosud sčítala celý den. Uprav ji, aby přes rozhraní `Vyber` sčítala jen dvůr `hledany`, se shodou přesného textu. Pokud ho pole neobsahují, vrať 0.", "The artisan has two corresponding arrays of yard names and non-negative counts. The method builds delivery records and used to total the entire day. Change it so the `Vyber` interface selects only the exact yard name `hledany`. Return 0 if the arrays contain no such yard."),
        "seznam",
        "int seznam(String[] dvory, int[] kusy, String hledany) {\n    List<Dodavka> denik = new ArrayList<>();\n    for (int i = 0; i < dvory.length; i++) {\n        denik.add(new Dodavka(dvory[i], kusy[i]));\n    }\n    Vyber vyber = d -> true;\n    return denik.stream().filter(d -> vyber.patri(d)).mapToInt(d -> d.kusy()).sum();\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        "int seznam(String[] dvory, int[] kusy, String hledany) {\n    List<Dodavka> denik = new ArrayList<>();\n    for (int i = 0; i < dvory.length; i++) {\n        denik.add(new Dodavka(dvory[i], kusy[i]));\n    }\n    Vyber vyber = d -> d.dvur().equals(hledany);\n    return denik.stream().filter(d -> vyber.patri(d)).mapToInt(d -> d.kusy()).sum();\n}\n\nrecord Dodavka(String dvur, int kusy) {}\n\ninterface Vyber {\n    boolean patri(Dodavka d);\n}",
        [[[["A", "B", "A"], [1, 9, 3], "A"], 4], [[["A", "B"], [3, 7], "B"], 7], [[[], [], "A"], 0], [[["A"], [9], "a"], 0]],
        ("Dodávku nejprve posuď podle dvora a teprve pak přičti počet.", "Decide whether each delivery belongs to the yard before adding its count."))

    method(lang, "write",
        "r17_boss",
        "grandmaster",
        ("Evidence Rady III: Veřejný přehled", "Council register III: Public report"),
        ("Připrav vývěsku pro jeden zadaný dvůr. Dostaneš pole lístků `dvur,kusy` s neprázdným jménem a celým počtem kusů, případně nepřevoditelným počtem. Lístek je chybný, pokud počet není převoditelný nebo je záporný. Vytvoř `Dodavka` jen pro platné lístky. Vypiš jako návratový text `soucet:pocet:odmitnuto`: součet a počet platných lístků cílového dvora a počet chybných lístků ze všech dvorů. Platná dodávka o nule zvyšuje počet. Prázdné pole dává `0:0:0`.", "Prepare a notice for one requested yard. You receive an array of `yard,count` slips with nonempty names and integer counts or unreadable count text. A slip is invalid if its count cannot be parsed or is negative. Create `Dodavka` records only for valid slips. Return `total:count:rejected`: the total and count of valid slips for the target yard, and the number of rejected slips across all yards. A valid delivery of zero still counts. Empty input gives `0:0:0`."),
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
        ("Povol dodávku s nezáporným počtem kusů. Pokud je počet záporný, vrať 0.", "Accept a delivery with a non-negative count. Return 0 if its count is negative."),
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
