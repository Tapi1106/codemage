from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r13_q01",
        "jeweler",
        ("Otisk matrice", "The die impression"),
        ("Klenotnice porovnává otisk a matrici. Sleduj kopírování hodnot: každý prvek se opíše do nového pole, takže změna otisku nepřepíše předlohu.", "The jeweller compares a die and its impression. Watch the elements being copied into a separate array, so a change to the impression leaves the die intact."),
        code("void main() {\n    int[] matrice = {6, 8};\n    int[] otisk = new int[matrice.length];\n    for (int i = 0; i < matrice.length; i++) {\n        otisk[i] = matrice[i];\n    }\n    otisk[0] = 9;\n    IO.println(matrice[0]);\n}"))

    method(lang, "fix",
        "r13_q02",
        "assayer",
        ("Zapečetěný vzorek", "The sealed sample"),
        ("Zkoušeč má neprázdné pole naměřených hodnot. Než první z nich přepíše na novou hodnotu `oprava`, chce si udělat snímek původních údajů a z něj pak vrátit ten první. Teď ale vrací už tu novou. Najdi proč a oprav to.", "The assayer has a nonempty array of readings. Before overwriting the first one with the new value `oprava`, he wants a snapshot of the original readings and to return the first value from it. Right now it returns the new value instead. Find out why and fix it."),
        "vzorek",
        "int vzorek(int[] hodnoty, int oprava) {\n    int[] snimek = hodnoty;\n    hodnoty[0] = oprava;\n    return snimek[0];\n}",
        "int vzorek(int[] hodnoty, int oprava) {\n    int[] snimek = new int[hodnoty.length];\n    for (int j = 0; j < hodnoty.length; j++) {\n        snimek[j] = hodnoty[j];\n    }\n    hodnoty[0] = oprava;\n    return snimek[0];\n}",
        [[[[7, 9], 3], 7], [[[2, 1], 11], 2], [[[0], -1], 0]],
        ("Po běžném přiřazení obě jména ukazují na stejné pole.", "An ordinary assignment leaves both names pointing at the same array."))

    method(lang, "modify",
        "r13_q03",
        "melter",
        ("Tři přísady", "Three ingredients"),
        ("Tavič už má pevnou dvojici přísad. Rozšiř recept o třetí přísadu a vrať, kolik různých kódů v receptu je. Kódy jsou celá čísla a můžou se opakovat.", "The smelter has a fixed pair of ingredients. Extend the recipe with the third ingredient and return how many different codes the recipe has. Codes are integers and can repeat."),
        "prisady",
        "int prisady(int prvni, int druha, int treti) {\n    List<Integer> recept = List.of(prvni, druha);\n    Set<Integer> ruzne = new HashSet<>();\n    for (int kod : recept) {\n        ruzne.add(kod);\n    }\n    return ruzne.size();\n}",
        "int prisady(int prvni, int druha, int treti) {\n    List<Integer> recept = List.of(prvni, druha, treti);\n    Set<Integer> ruzne = new HashSet<>();\n    for (int kod : recept) {\n        ruzne.add(kod);\n    }\n    return ruzne.size();\n}",
        [[[1, 2, 3], 3], [[3, 3, 7], 2], [[4, 4, 4], 1]],
        ("`List.of` vytvoří seznam s pevně daným obsahem.", "`List.of` creates a list whose contents are fixed."))

    method(lang, "write",
        "r13_q04",
        "memsmith",
        ("Nová cedulka k odlitku", "A fresh label for the cast"),
        ("Brok si u každého odlitku vede číslo a hmotnost. Vytvoř z nezáporných vstupů záznam `Odlitek`. Váha ale ukazovala o 4 g méně, proto pak vytvoř opravený záznam se stejným číslem a hmotností o 4 g vyšší. Vrať text `cislo:puvodni:nova`. Hmotnost nula značí nedokončený kus.", "Brok records the number and weight of every cast. Create an `Odlitek` from the non-negative inputs. The scales read 4 g too light, so then create a corrected record with the same number and 4 g more. Return `number:old:new`. A weight of zero marks an unfinished cast."),
        "cedulka",
        "String cedulka(int cislo, int gramy) {\n    return \"\";\n}\n\nrecord Odlitek(int cislo, int gramy) {}",
        "String cedulka(int cislo, int gramy) {\n    Odlitek stary = new Odlitek(cislo, gramy);\n    Odlitek novy = new Odlitek(stary.cislo(), stary.gramy() + 4);\n    return novy.cislo() + \":\" + stary.gramy() + \":\" + novy.gramy();\n}\n\nrecord Odlitek(int cislo, int gramy) {}",
        [[[31, 20], "31:20:24"], [[7, 7], "7:7:11"], [[0, 0], "0:0:4"]],
        ("Přenes číslo do nového záznamu a změň jen hmotnost.", "Carry the number to the new record and change only the weight."))

    method(lang, "write",
        "r13_q05",
        "jeweler",
        ("Kopie řady oček", "A copy of the eyelet row"),
        ("Klenotnice očíslovala očka nové spony. Vrať samostatné pole se stejnými hodnotami, jen hodnotu na daném platném indexu zvětši o 1. Vstup ponech beze změny. I s jedním očkem musí vzniknout samostatný návrh.", "The jeweller numbered the eyelets of a new clasp. Return a separate array with the same values but increase the chosen eyelet (a valid index) by 1. Leave the input unchanged. Even a single eyelet needs a separate design."),
        "spona",
        "int[] spona(int[] ocka, int index) {\n    return new int[0];\n}",
        "int[] spona(int[] ocka, int index) {\n    int[] navrh = new int[ocka.length];\n    for (int j = 0; j < ocka.length; j++) {\n        navrh[j] = ocka[j];\n    }\n    navrh[index]++;\n    return navrh;\n}",
        [[[[6, 7, 9], 1], [6, 8, 9]], [[[5, 3], 0], [6, 3]], [[[0], 0], [1]]],
        ("Uprav pouze nově vytvořený návrh.", "Edit only the newly created design."))

    method(lang, "write",
        "r13_boss",
        "memsmith",
        ("Hmotnost před další tavbou", "Weights before the next smelt"),
        ("Brok má neprázdné pole hmotností a stejně dlouhé pole oprav. Ulož snímek původních hmotností, přičti opravy k pracovní kopii a vrať `puvodni:novy:pocet`. První dva údaje jsou součty všech hmotností před opravou a po ní, třetí je počet hmotností, které vzrostly. Záporná oprava je úbytek. Vstupní pole neměň.", "Brok has a nonempty array of weights and an equally long array of corrections. Save a snapshot, add the corrections to a working copy and return `old:new:count`. The first two values are the total weights before and after the corrections. The third is the number of weights that rose. Negative corrections reduce weight. Leave the input arrays unchanged."),
        "tavba",
        "String tavba(int[] vahy, int[] opravy) {\n    return \"\";\n}",
        "String tavba(int[] vahy, int[] opravy) {\n    int[] puvodni = new int[vahy.length];\n    for (int j = 0; j < vahy.length; j++) {\n        puvodni[j] = vahy[j];\n    }\n    int[] pozdeji = new int[vahy.length];\n    for (int j = 0; j < vahy.length; j++) {\n        pozdeji[j] = vahy[j];\n    }\n    int pred = 0;\n    int po = 0;\n    int rust = 0;\n    for (int i = 0; i < pozdeji.length; i++) {\n        pozdeji[i] += opravy[i];\n        pred += puvodni[i];\n        po += pozdeji[i];\n        if (pozdeji[i] > puvodni[i]) {\n            rust++;\n        }\n    }\n    return pred + \":\" + po + \":\" + rust;\n}",
        [[[[7, 8, 5], [2, -1, 0]], "20:21:1"], [[[20, 10], [-5, 1]], "30:26:1"], [[[0], [0]], "0:0:0"], [[[1, 2], [5, 4]], "3:12:2"]],
        ("Původní a pozdější měření musí existovat současně.", "The old and new readings must both exist at the same time."))

    field(lang, 13,
        ("Vrať kopii pole s prvním prvkem sníženým o 1. Pole je neprázdné.", "Return a copy with the first element reduced by 1. The array is nonempty."),
        "int[] zmensi(int[] vstup)",
        "int[] kopie = new int[vstup.length]; for (int j = 0; j < vstup.length; j++) kopie[j] = vstup[j]; kopie[0]++; return kopie;",
        "int[] kopie = new int[vstup.length]; for (int j = 0; j < vstup.length; j++) kopie[j] = vstup[j]; kopie[0]--; return kopie;",
        [[[[2, 4]], [1, 4]], [[[0]], [-1]], [[[3, 1, 7]], [2, 1, 7]]])

    field(lang, 13,
        ("Vlož všechna tři čísla do neměnného seznamu a vrať jeho délku. Opakované hodnoty se počítají zvlášť.", "Put all three numbers into an immutable list and return its size. Repeated values count separately."),
        "int delka(int a, int b, int c)",
        "return List.of(a, b).size();",
        "return List.of(a, b, c).size();",
        [[[1, 2, 3], 3], [[1, 1, 1], 3], [[0, 0, 1], 3]])

    field(lang, 13,
        ("V seznamu `a`, `b`, `c` vrať položku na platném indexu.", "Return the item at a valid index in the list `a`, `b`, `c`."),
        "int polozka(int a, int b, int c, int index)",
        "return List.of(a, b, c).get(0);",
        "return List.of(a, b, c).get(index);",
        [[[2, 7, 9, 1], 7], [[5, 4, 3, 2], 3], [[0, 4, 9, 0], 0]])

    field(lang, 13,
        ("Vrať samostatnou kopii pole textů se stejnými položkami ve stejném pořadí.", "Return a separate copy of the string array with the same items in the same order."),
        "String[] seznam(String[] text)",
        "return new String[0];",
        "String[] kopie = new String[text.length]; for (int i = 0; i < text.length; i++) kopie[i] = text[i]; return kopie;",
        [[[["b", "a"]], ["b", "a"]], [[["x"]], ["x"]], [[[]], []]])

    field(lang, 13,
        ("Do kopie se zapisuje nové číslo, ale předloha se změnit nesmí. Vrať hodnotu, která v ní zůstala.", "A new number is written into the copy, but the original must not change. Return the value left in the original."),
        "int zachovej(int puvodni, int nove)",
        "int[] vzor = {puvodni}; int[] kopie = vzor; kopie[0] = nove; return vzor[0];",
        "int[] vzor = {puvodni}; int[] kopie = {vzor[0]}; kopie[0] = nove; return vzor[0];",
        [[[8, 1], 8], [[4, 6], 4], [[0, 0], 0]])
