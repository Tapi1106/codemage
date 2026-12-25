"""Krátké úlohy městských písařů pro metody a záznamy."""
from kit import hide, show


def fill(lang):
    lang.field(11, ("Vrať počet balíků ze záznamu Soupis. Jeho první položkou je hmotnost, druhou počet.",
                    "Return the parcel count from the record Soupis. Its first field is the weight, its second the count."),
        "Baliky", "int Baliky(int kg, int kusy) {\n    var list = new Soupis(kg, kusy);\n    return list.Kg;\n}\nrecord Soupis(int Kg, int Kusy);",
        "int Baliky(int kg, int kusy) {\n    var list = new Soupis(kg, kusy);\n    return list.Kusy;\n}\nrecord Soupis(int Kg, int Kusy);",
        [show([20, 4], 4), show([9, 2], 2), hide([5, 0], 0)])
    lang.field(11, ("Vrať cenu po přičtení cla, které spočítá metoda Clo.ZaKus.",
                    "Return price plus the duty calculated by Clo.ZaKus."),
        "Cena", "int Cena(int cena, int kusy) {\n    return cena + 2;\n}\nstatic class Clo { public static int ZaKus(int kusy) { return 2 * kusy; } }",
        "int Cena(int cena, int kusy) {\n    return cena + Clo.ZaKus(kusy);\n}\nstatic class Clo { public static int ZaKus(int kusy) { return 2 * kusy; } }",
        [show([10, 4], 18), show([5, 2], 9), hide([7, 0], 7)])
    lang.field(11, ("Vytvoř doklad s předaným číslem a částkou a vrať jeho číslo.",
                    "Create a receipt with the given number and amount, then return its number."),
        "Cislo", "int Cislo(int cislo, int castka) {\n    return new Doklad(castka, cislo).Cislo;\n}\nrecord Doklad(int Cislo, int Castka);",
        "int Cislo(int cislo, int castka) {\n    return new Doklad(cislo, castka).Cislo;\n}\nrecord Doklad(int Cislo, int Castka);",
        [show([99, 12], 99), show([5, 40], 5), hide([0, 3], 0)])
    lang.field(11, ("Vrať vzdálenost dvou rysek na měřítku, ať jsou zadané v jakémkoli pořadí.",
                    "Return the distance between two marks on a measure, whichever order they come in."),
        "Rozestup", "int Rozestup(int a, int b) {\n    return Merka.Odecti(a, b);\n}\nstatic class Merka { public static int Odecti(int a, int b) { return a - b; } }",
        "int Rozestup(int a, int b) {\n    return Math.Abs(Merka.Odecti(a, b));\n}\nstatic class Merka { public static int Odecti(int a, int b) { return a - b; } }",
        [show([2, 8], 6), show([9, 3], 6), hide([4, 4], 0)])
    lang.field(11, ("Vrať true, když mají oba doklady stejné číslo i částku.",
                    "Return true if both receipts have the same number and amount."),
        "Shoda", "bool Shoda(int a, int b, int x, int y) {\n    return new Listina(a, b).Cislo == new Listina(x, y).Cislo;\n}\nrecord Listina(int Cislo, int Castka);",
        "bool Shoda(int a, int b, int x, int y) {\n    return new Listina(a, b) == new Listina(x, y);\n}\nrecord Listina(int Cislo, int Castka);",
        [show([1, 5, 1, 6], False), show([4, 7, 4, 7], True), hide([1, 0, 2, 0], False)])
