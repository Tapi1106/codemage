from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r11_q01",
        "mayor",
        ("Pravidla na vrata", "Rules on the gate"),
        ("Starosta chce mít sazbu na jedné ceduli. Sleduj, jak `static` dovolí zavolat metodu přes jméno třídy bez vytváření objektu.", "The mayor wants a single sign for the rate. Watch `static` let a caller use a class name without creating an object."),
        code("void main() {\n    IO.println(Myto.sazba(3));\n}\n\nclass Myto {\n    static int sazba(int napravy) {\n        return 2 * napravy;\n    }\n}"))

    method(lang, "write",
        "r11_q02",
        "surveyor",
        ("Záměrný bod", "Survey point"),
        ("Zeměměřič dostane dvě nezáporné souřadnice v metrech. Ulož je do `Bod` a vrať součet souřadnic. Nula v obou osách značí začátek měření.", "The surveyor receives two non-negative coordinates in metres. Store them in `Bod` and return their sum. Zero on both axes marks the survey origin."),
        "souradnice",
        "int souradnice(int x, int y) {\n    return 0;\n}\n\nrecord Bod(int x, int y) {}",
        "int souradnice(int x, int y) {\n    Bod bod = new Bod(x, y);\n    return bod.x() + bod.y();\n}\n\nrecord Bod(int x, int y) {}",
        [[[2, 7], 9], [[6, 0], 6], [[0, 0], 0]],
        ("Záznam má pro každou složku metodu stejného jména.", "A record has an accessor named after each component."))

    method(lang, "fix",
        "r11_q03",
        "bridgekeeper",
        ("Společná váha", "The shared scale"),
        ("Mostní stráž má dohodu `Vaha` pro výpočet zatížení. Metoda dostane hmotnost vozu v kilech a počet osob. Vrať celkovou hmotnost, na osobu připadá 70 kg. Doplněný vůz může projet i bez osob.", "The bridgekeeper has a `Vaha` contract for calculating load. The method receives a cart weight in kilograms and the number of people. Return the total, allowing 70 kg per person. The cart may cross with no passengers."),
        "zatizeni",
        "int zatizeni(int vuz, int osoby) {\n    Vaha vaha = new MostniVaha();\n    return vaha.kila(osoby, vuz);\n}\n\ninterface Vaha {\n    int kila(int vuz, int osoby);\n}\n\nclass MostniVaha implements Vaha {\n    public int kila(int vuz, int osoby) {\n        return vuz + 70 * osoby;\n    }\n}",
        "int zatizeni(int vuz, int osoby) {\n    Vaha vaha = new MostniVaha();\n    return vaha.kila(vuz, osoby);\n}\n\ninterface Vaha {\n    int kila(int vuz, int osoby);\n}\n\nclass MostniVaha implements Vaha {\n    public int kila(int vuz, int osoby) {\n        return vuz + 70 * osoby;\n    }\n}",
        [[[100, 2], 240], [[50, 1], 120], [[200, 0], 200]],
        ("Rozhraní určuje metodu, na kterou se výpočet může spolehnout.", "The interface defines the method the caller can rely on."))

    method(lang, "write",
        "r11_q04",
        "notary",
        ("Barvy úředních pečetí", "Colours of official seals"),
        ("Notář čte čísla pečetí. Kód 1 znamená červenou, 2 modrou, cokoli jiného bezbarvou. Vrať příslušný anglický nápis `red`, `blue` nebo `clear`. Výčet už zná všechny tři hodnoty.", "The notary reads seal numbers. Code 1 means red, 2 means blue and anything else means colourless. Return `red`, `blue` or `clear`. The enum already defines all three values."),
        "barva",
        "String barva(int cislo) {\n    return \"\";\n}\n\nenum Pecet { CERVENA, MODRA, CIRA }",
        "String barva(int cislo) {\n    Pecet pecet = cislo == 1 ? Pecet.CERVENA : cislo == 2 ? Pecet.MODRA : Pecet.CIRA;\n    return switch (pecet) {\n        case CERVENA -> \"red\";\n        case MODRA -> \"blue\";\n        case CIRA -> \"clear\";\n    };\n}\n\nenum Pecet { CERVENA, MODRA, CIRA }",
        [[[1], "red"], [[2], "blue"], [[0], "clear"], [[-1], "clear"]],
        ("Z čísla nejprve urči hodnotu výčtu.", "First use the number to choose an enum value."))

    method(lang, "modify",
        "r11_q05",
        "watchman",
        ("Dvojí obchůzka", "Two patrol routes"),
        ("Hlídka si počítala časy obchůzek s rezervou 3 minuty. Uprav metodu se vzdáleností v metrech a příznakem noční služby. Základ je jedna minuta na každých započatých 100 metrů. Rezerva 3 minuty platí jen v noci. Noc s nulovou trasou má stále rezervu.", "The watch used to allow three spare minutes on every patrol. Update the method receiving distance in metres and a night-duty flag. The base is one minute per started 100 metres. Keep the three-minute allowance only at night. A zero-distance night patrol still gets the allowance."),
        "minuty",
        "int minuty(int metry, boolean noc) {\n    return Trasa.zaklad(metry) + 3;\n}\n\nclass Trasa {\n    static int zaklad(int metry) { return (metry + 99) / 100; }\n}",
        "int minuty(int metry, boolean noc) {\n    return Trasa.zaklad(metry) + (noc ? 3 : 0);\n}\n\nclass Trasa {\n    static int zaklad(int metry) { return (metry + 99) / 100; }\n}",
        [[[101, False], 2], [[300, True], 6], [[0, True], 3], [[100, False], 1]],
        ("Výpočet zaokrouhlení už leží ve třídě Trasa.", "The Trasa class already handles rounding."))

    method(lang, "write",
        "r11_q06",
        "surveyor",
        ("Tři přeměřené body", "Three resurveyed points"),
        ("Zeměměřič posílá neprázdné pole celých výšek v metrech. Vrať rozdíl nejvyšší a nejnižší hodnoty. U jednoho bodu je rozdíl nula. Použij záznam `Rozsah` jako dvojici mezí.", "The surveyor sends a nonempty array of integer elevations in metres. Return the difference between the highest and lowest readings. A single point has a range of zero. Use the `Rozsah` record to hold the two bounds."),
        "rozdil",
        "int rozdil(int[] vysky) {\n    return 0;\n}\n\nrecord Rozsah(int nizka, int vysoka) {}",
        "int rozdil(int[] vysky) {\n    int nizka = vysky[0];\n    int vysoka = vysky[0];\n    for (int vyska : vysky) {\n        nizka = Math.min(nizka, vyska);\n        vysoka = Math.max(vysoka, vyska);\n    }\n    Rozsah mapy = new Rozsah(nizka, vysoka);\n    return mapy.vysoka() - mapy.nizka();\n}\n\nrecord Rozsah(int nizka, int vysoka) {}",
        [[[[7, 11, 3]], 8], [[[-7, -1, -5]], 6], [[[9]], 0]],
        ("Meze musí vycházet z měření, aby fungovaly i pod nulou.", "Initial bounds should come from a reading so below-zero heights work too."))

    method(lang, "write",
        "r11_q07",
        "bridgekeeper",
        ("Počitadlo před polednem", "The counter before noon"),
        ("U každého přejezdu se ukládá počet náprav. Metoda načte neprázdné pole, přeskočí nulové záznamy z odstaveného měřidla a vrátí počet přejezdů se třemi a více nápravami. Samé nuly dají nulu.", "Each crossing records an axle count. The method reads a nonempty array, ignores zero readings from the idle gauge and returns the number of crossings with at least three axles. All-zero readings give zero."),
        "tezke",
        "int tezke(int[] napravy) {\n    return 0;\n}\n\nclass MostniPravidla {\n    static boolean tezkotonazni(int napravy) { return napravy >= 3; }\n}",
        "int tezke(int[] napravy) {\n    int pocet = 0;\n    for (int naprava : napravy) {\n        if (MostniPravidla.tezkotonazni(naprava)) {\n            pocet++;\n        }\n    }\n    return pocet;\n}\n\nclass MostniPravidla {\n    static boolean tezkotonazni(int napravy) { return napravy >= 3; }\n}",
        [[[[2, 3, 7]], 2], [[[6, 0, 1]], 1], [[[0, 0]], 0]],
        ("Statická metoda už rozhoduje pro jeden přejezd.", "The static method already makes the decision for one crossing."))

    method(lang, "write",
        "r11_boss",
        "mayor",
        ("Dohoda pro dvě přepravny", "A contract for two carriers"),
        ("Starosta vyhlašuje stejnou smlouvu `Tarif` pro čluny i most. Dostaneš nezáporné váhy zásilek, mez pro člun včetně a sazby 2 za kilogram na člunu a 3 na mostě. Pro součet mýta každou zásilku pošli na člun, pokud jeho mez dovolí, jinak přes most. Prázdný seznam dává nulu.", "The mayor sets the same `Tarif` contract for barges and the bridge. You receive non-negative parcel weights and the inclusive barge limit. The rates are 2 per kilogram by barge and 3 by bridge. Total the fees, using the barge whenever its limit allows and the bridge otherwise. An empty list gives zero."),
        "myto",
        "int myto(int[] vahy, int mez) {\n    return 0;\n}\n\ninterface Tarif { int cena(int kila); }\n\nclass Clun implements Tarif {\n    public int cena(int kila) { return 2 * kila; }\n}\n\nclass Most implements Tarif {\n    public int cena(int kila) { return 3 * kila; }\n}",
        "int myto(int[] vahy, int mez) {\n    Tarif clun = new Clun();\n    Tarif most = new Most();\n    int soucet = 0;\n    for (int vaha : vahy) {\n        Tarif trasa = vaha <= mez ? clun : most;\n        soucet += trasa.cena(vaha);\n    }\n    return soucet;\n}\n\ninterface Tarif { int cena(int kila); }\n\nclass Clun implements Tarif {\n    public int cena(int kila) { return 2 * kila; }\n}\n\nclass Most implements Tarif {\n    public int cena(int kila) { return 3 * kila; }\n}",
        [[[[2, 5, 8], 5], 38], [[[6, 7], 3], 39], [[[], 5], 0], [[[0, 1], 0], 3]],
        ("Vyber nositele tarifu pro každou zásilku zvlášť.", "Choose which tariff applies to each parcel separately."))

    field(lang, 11,
        ("Přičti k měření základ 20.", "Add a baseline of 20 to the reading."),
        "int nadmorska(int vyska)",
        "return vyska - 20;",
        "return vyska + 20;",
        [[[4], 24], [[-7], 13], [[0], 20]])

    field(lang, 11,
        ("Vrať horní z obou odečtů.", "Return the higher of the two readings."),
        "int horni(int levy, int pravy)",
        "return Math.min(levy, pravy);",
        "return Math.max(levy, pravy);",
        [[[4, 6], 6], [[-3, -7], -3], [[8, 8], 8]])

    field(lang, 11,
        ("Uznej sazbu od čtyř kusů včetně.", "Accept the rate from four pieces inclusive."),
        "boolean sazba(int kusy)",
        "return kusy > 4;",
        "return kusy >= 4;",
        [[[4], True], [[6], True], [[3], False]])

    field(lang, 11,
        ("Přepočti centimetry na celé započaté metry. Vstup je nezáporný.", "Convert centimetres to started whole metres. The input is non-negative."),
        "int metry(int cm)",
        "return cm / 100;",
        "return (cm + 99) / 100;",
        [[[101], 2], [[200], 2], [[0], 0]])

    field(lang, 11,
        ("Vrať evidenční kód bez krajních mezer.", "Return the register code without surrounding spaces."),
        "String kod(String stitek)",
        "return stitek;",
        "return stitek.trim();",
        [[[" A1 "], "A1"], [["B2 "], "B2"], [[""], ""]])
