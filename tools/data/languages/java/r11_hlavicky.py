from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r11_q01",
        "mayor",
        ("Pravidla na vrata", "Rules on the gate"),
        ("Starosta chce mít sazbu mýta na jediné ceduli. Sleduj, jak `static` dovolí zavolat metodu přes jméno třídy, aniž by vznikl objekt.", "The mayor wants a single sign for the rate. Watch how `static` lets you call a method through the class name without creating an object."),
        code("void main() {\n    IO.println(Myto.sazba(3));\n}\n\nclass Myto {\n    static int sazba(int napravy) {\n        return 2 * napravy;\n    }\n}"))

    method(lang, "write",
        "r11_q02",
        "surveyor",
        ("Záměrný bod", "Survey point"),
        ("Zeměměřič zapisuje body jako dvě nezáporné souřadnice v metrech od začátku měření. Ulož je do připraveného záznamu `Bod` (krátká třída jen na údaje) a vrať, kolik metrů by od začátku ušel po rovných ulicích na sebe kolmých, tedy součet obou souřadnic.", "The surveyor records points as two non-negative coordinates in metres from the survey origin. Store them in the ready-made `Bod` (point) record, a short class that just holds data, and return how many metres he would walk from the origin along streets at right angles, which is the sum of both coordinates."),
        "souradnice",
        "int souradnice(int x, int y) {\n    return 0;\n}\n\nrecord Bod(int x, int y) {}",
        "int souradnice(int x, int y) {\n    Bod bod = new Bod(x, y);\n    return bod.x() + bod.y();\n}\n\nrecord Bod(int x, int y) {}",
        [[[2, 7], 9], [[6, 0], 6], [[0, 0], 0]],
        ("Záznam má pro každou složku metodu stejného jména.", "A record has an accessor named after each component."))

    method(lang, "fix",
        "r11_q03",
        "bridgekeeper",
        ("Společná váha", "The shared scale"),
        ("Mostní stráž počítá zatížení mostu přes rozhraní `Vaha`. Metoda dostane hmotnost vozu v kilech a počet osob. Vrať celkovou hmotnost, na osobu připadá 70 kg. Vůz může přejet i bez lidí.", "The bridgekeeper calculates the load on the bridge through the `Vaha` (weight) interface. The method receives a cart weight in kilograms and the number of people. Return the total, allowing 70 kg per person. The cart may cross with no passengers."),
        "zatizeni",
        "int zatizeni(int vuz, int osoby) {\n    Vaha vaha = new MostniVaha();\n    return vaha.kila(osoby, vuz);\n}\n\ninterface Vaha {\n    int kila(int vuz, int osoby);\n}\n\nclass MostniVaha implements Vaha {\n    public int kila(int vuz, int osoby) {\n        return vuz + 70 * osoby;\n    }\n}",
        "int zatizeni(int vuz, int osoby) {\n    Vaha vaha = new MostniVaha();\n    return vaha.kila(vuz, osoby);\n}\n\ninterface Vaha {\n    int kila(int vuz, int osoby);\n}\n\nclass MostniVaha implements Vaha {\n    public int kila(int vuz, int osoby) {\n        return vuz + 70 * osoby;\n    }\n}",
        [[[100, 2], 240], [[50, 1], 120], [[200, 0], 200]],
        ("Porovnej pořadí parametrů v rozhraní s pořadím hodnot ve volání.", "Compare the parameter order in the interface with the order of the values in the call."))

    method(lang, "write",
        "r11_q04",
        "notary",
        ("Barvy úředních pečetí", "Colours of official seals"),
        ("Notář třídí pečeti podle čísla. Číslo 1 znamená červenou, 2 modrou a cokoli jiného bezbarvou. Vrať anglický nápis `red`, `blue` nebo `clear`. Výčet (`enum`) `Pecet` už zná všechny tři barvy: `CERVENA`, `MODRA` a `CIRA`.", "The notary sorts seals by number. Number 1 means red, 2 means blue and anything else means colourless. Return `red`, `blue` or `clear`. The `Pecet` (seal) enum already defines all three colours: `CERVENA` (red), `MODRA` (blue) and `CIRA` (clear)."),
        "barva",
        "String barva(int cislo) {\n    return \"\";\n}\n\nenum Pecet { CERVENA, MODRA, CIRA }",
        "String barva(int cislo) {\n    Pecet pecet = cislo == 1 ? Pecet.CERVENA : cislo == 2 ? Pecet.MODRA : Pecet.CIRA;\n    return switch (pecet) {\n        case CERVENA -> \"red\";\n        case MODRA -> \"blue\";\n        case CIRA -> \"clear\";\n    };\n}\n\nenum Pecet { CERVENA, MODRA, CIRA }",
        [[[1], "red"], [[2], "blue"], [[0], "clear"], [[-1], "clear"]],
        ("Z čísla nejprve urči hodnotu výčtu.", "First use the number to choose an enum value."))

    method(lang, "modify",
        "r11_q05",
        "watchman",
        ("Dvojí obchůzka", "Two patrol routes"),
        ("Hlídka si počítala časy obchůzek s rezervou 3 minuty. Uprav metodu se vzdáleností v metrech a příznakem noční služby. Základ je jedna minuta na každých započatých 100 metrů. Rezerva 3 minuty platí jen v noci. I noční obchůzka s nulovou délkou dostane rezervu.", "The watch used to allow three spare minutes on every patrol. Update the method receiving distance in metres and a night-duty flag. The base is one minute per started 100 metres. Keep the three-minute allowance only at night. Even a night patrol of zero length gets the allowance."),
        "minuty",
        "int minuty(int metry, boolean noc) {\n    return Trasa.zaklad(metry) + 3;\n}\n\nclass Trasa {\n    static int zaklad(int metry) { return (metry + 99) / 100; }\n}",
        "int minuty(int metry, boolean noc) {\n    return Trasa.zaklad(metry) + (noc ? 3 : 0);\n}\n\nclass Trasa {\n    static int zaklad(int metry) { return (metry + 99) / 100; }\n}",
        [[[101, False], 2], [[300, True], 6], [[0, True], 3], [[100, False], 1]],
        ("Výpočet zaokrouhlení už leží ve třídě Trasa.", "The Trasa class already handles rounding."))

    method(lang, "write",
        "r11_q06",
        "surveyor",
        ("Převýšení trasy", "The height span of a route"),
        ("Zeměměřič posílá neprázdné pole výšek v celých metrech, naměřených podél trasy. Vrať rozdíl nejvyšší a nejnižší hodnoty. U jednoho bodu je rozdíl nula. Použij záznam `Rozsah` jako dvojici mezí.", "The surveyor sends a nonempty array of whole-metre elevations measured along a route. Return the difference between the highest and lowest readings. A single point has a range of zero. Use the `Rozsah` record to hold the two bounds."),
        "rozdil",
        "int rozdil(int[] vysky) {\n    return 0;\n}\n\nrecord Rozsah(int nizka, int vysoka) {}",
        "int rozdil(int[] vysky) {\n    int nizka = vysky[0];\n    int vysoka = vysky[0];\n    for (int vyska : vysky) {\n        nizka = Math.min(nizka, vyska);\n        vysoka = Math.max(vysoka, vyska);\n    }\n    Rozsah mapy = new Rozsah(nizka, vysoka);\n    return mapy.vysoka() - mapy.nizka();\n}\n\nrecord Rozsah(int nizka, int vysoka) {}",
        [[[[7, 11, 3]], 8], [[[-7, -1, -5]], 6], [[[9]], 0]],
        ("Meze musí vycházet z měření, aby fungovaly i pod nulou.", "Initial bounds should come from a reading so below-zero heights work too."))

    method(lang, "write",
        "r11_q07",
        "bridgekeeper",
        ("Počitadlo před polednem", "The counter before noon"),
        ("Mostní stráž si u každého přejezdu zapíše počet náprav do neprázdného pole. Nula je záznam z odstaveného měřidla. Vrať, kolik přejezdů mělo tři nebo víc náprav. O jednom přejezdu rozhodne hotová metoda `MostniPravidla.tezkotonazni`.", "The bridgekeeper records the axle count of every crossing in a nonempty array. Zero is a reading from the idle gauge. Return how many crossings had three or more axles. The ready-made `MostniPravidla.tezkotonazni` method decides about a single crossing."),
        "tezke",
        "int tezke(int[] napravy) {\n    return 0;\n}\n\nclass MostniPravidla {\n    static boolean tezkotonazni(int napravy) { return napravy >= 3; }\n}",
        "int tezke(int[] napravy) {\n    int pocet = 0;\n    for (int naprava : napravy) {\n        if (MostniPravidla.tezkotonazni(naprava)) {\n            pocet++;\n        }\n    }\n    return pocet;\n}\n\nclass MostniPravidla {\n    static boolean tezkotonazni(int napravy) { return napravy >= 3; }\n}",
        [[[[2, 3, 7]], 2], [[[6, 0, 1]], 1], [[[0, 0]], 0]],
        ("Statická metoda už rozhoduje pro jeden přejezd.", "The static method already makes the decision for one crossing."))

    method(lang, "write",
        "r11_boss",
        "mayor",
        ("Jeden tarif pro člun i most", "One tariff for barge and bridge"),
        ("Starosta chce, aby čluny i most účtovaly přes stejné rozhraní `Tarif`. Dostaneš pole nezáporných vah zásilek v kilech a nejvyšší váhu `mez`, kterou člun ještě unese. Člun účtuje 2 mince za kilo a most 3. Zásilku, kterou člun unese, pošli člunem, ostatní přes most. Vrať celkové mýto. Prázdné pole dává nulu.", "The mayor wants barges and the bridge to charge through the same `Tarif` (tariff) interface. You receive an array of non-negative parcel weights in kilograms and `mez`, the heaviest weight a barge can still carry. The barge charges 2 coins per kilogram and the bridge 3. Send every parcel the barge can carry by barge and the rest over the bridge. Return the total toll. An empty array gives zero."),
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
        ("Vrať vyšší ze dvou naměřených hodnot.", "Return the higher of the two readings."),
        "int horni(int levy, int pravy)",
        "return Math.min(levy, pravy);",
        "return Math.max(levy, pravy);",
        [[[4, 6], 6], [[-3, -7], -3], [[8, 8], 8]])

    field(lang, 11,
        ("Zvýhodněná sazba platí od čtyř kusů. Vrať `true`, když na ni počet kusů dosáhne.", "The reduced rate starts at four pieces. Return `true` if the count qualifies."),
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
