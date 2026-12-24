from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r12_q01",
        "dispatcher",
        ("Čekárna na rampě", "The loading queue"),
        ("Výpravčí pouští povozy v pořadí příjezdu. `add` přidá vůz na konec a `poll` odebere první vůz nebo vrátí `null`, když je fronta prázdná.", "The dispatcher admits carts in arrival order. `add` joins the back and `poll` removes the first cart or returns `null` when the queue is empty."),
        code("void main() {\n    ArrayDeque<String> fronta = new ArrayDeque<>();\n    fronta.add(\"jih\");\n    fronta.add(\"sever\");\n    IO.println(fronta.poll());\n}"))

    method(lang, "fix",
        "r12_q02",
        "quartermaster",
        ("Jediný klíč od přihrádky", "One key per locker"),
        ("Skladník má pole celých čísel přidělených klíčů. Vrať počet různých čísel. Opakované číslo patří stejnému klíči a prázdné pole dává 0.", "The quartermaster has an array of issued key numbers. Return the number of distinct integers. A repeated number refers to the same key and an empty array gives 0."),
        "klice",
        "int klice(int[] cisla) {\n    Set<Integer> klice = new HashSet<>();\n    for (int cislo : cisla) {\n        klice.add(cisla[0]);\n    }\n    return klice.size();\n}",
        "int klice(int[] cisla) {\n    Set<Integer> klice = new HashSet<>();\n    for (int cislo : cisla) {\n        klice.add(cislo);\n    }\n    return klice.size();\n}",
        [[[[7, 7, 3]], 2], [[[0, -1, 2]], 3], [[[]], 0]],
        ("Množina udržuje každou hodnotu nejvýš jednou.", "A set keeps each value at most once."))

    method(lang, "write",
        "r12_q03",
        "clerk",
        ("Ztracené číslo zásilky", "The missing consignment number"),
        ("Písař dostane pole čísel zásilek a číslo, které hledá. Vrať počet výskytů a ulož četnosti do mapy. Když číslo v poli není, vrať 0.", "The clerk receives an array of consignment numbers and a number to look up. Return its count and store frequencies in a map. Return 0 when the number is absent."),
        "cetnost",
        "int cetnost(int[] zasilky, int hledana) {\n    return 0;\n}",
        "int cetnost(int[] zasilky, int hledana) {\n    Map<Integer, Integer> pocty = new HashMap<>();\n    for (int kod : zasilky) {\n        pocty.put(kod, pocty.getOrDefault(kod, 0) + 1);\n    }\n    return pocty.getOrDefault(hledana, 0);\n}",
        [[[[1, 4, 4], 4], 2], [[[1, 2, 2], 1], 1], [[[], 3], 0], [[[4, 5], 6], 0]],
        ("Mapa odděluje klíč zásilky od počtu jeho výskytů.", "The map keeps each consignment key separate from its tally."))

    method(lang, "modify",
        "r12_q04",
        "dispatcher",
        ("Odjezd posledního vozíku", "The last trolley out"),
        ("Výpravčí z příjezdů sestavil pořadník. Metoda vracela první číslo, teď má vrátit poslední. U prázdného pole vrať −1. Čísla vozíků jsou nezáporná.", "The dispatcher built a queue from the arrivals. The method used to return the first trolley number. Now return the last. Return −1 for an empty array. Trolley numbers are non-negative."),
        "posledni",
        "int posledni(int[] vozy) {\n    ArrayDeque<Integer> rada = new ArrayDeque<>();\n    for (int vuz : vozy) {\n        rada.add(vuz);\n    }\n    return rada.isEmpty() ? -1 : rada.removeFirst();\n}",
        "int posledni(int[] vozy) {\n    ArrayDeque<Integer> rada = new ArrayDeque<>();\n    for (int vuz : vozy) {\n        rada.add(vuz);\n    }\n    return rada.isEmpty() ? -1 : rada.removeLast();\n}",
        [[[[1, 9, 3]], 3], [[[7, 4]], 4], [[[]], -1], [[[0]], 0]],
        ("Deque zpřístupňuje oba konce.", "A deque gives access to both ends."))

    method(lang, "write",
        "r12_q05",
        "clerk",
        ("Vrácené bedny", "Returned crates"),
        ("Písař čte řadu čísel, kde kladné číslo znamená složení bedny na hromadu a nula odebrání vrchní bedny. Odebrání z prázdné hromady ignoruj. Vrať číslo zbývající vrchní bedny nebo −1.", "The clerk reads numbers. A positive number stacks a crate, and zero removes the top crate. Ignore removals from an empty stack. Return the remaining top crate number or −1."),
        "vrsek",
        "int vrsek(int[] pohyb) {\n    return 0;\n}",
        "int vrsek(int[] pohyb) {\n    ArrayDeque<Integer> hromada = new ArrayDeque<>();\n    for (int bedna : pohyb) {\n        if (bedna > 0) {\n            hromada.push(bedna);\n        } else if (!hromada.isEmpty()) {\n            hromada.pop();\n        }\n    }\n    return hromada.isEmpty() ? -1 : hromada.peek();\n}",
        [[[[7, 6, 0]], 7], [[[0, 4, 5]], 5], [[[5, 0, 0]], -1], [[[]], -1]],
        ("Vkládání a odebírání z vršku pracují na stejném konci.", "Pushing and popping both operate on the same end."))

    method(lang, "write",
        "r12_boss",
        "quartermaster",
        ("Rampy během přívalu", "Loading bays at rush hour"),
        ("Projdi deník příjezdů. Kladné číslo je vůz, který se zařadí na konec, pokud ještě nečeká. Nula obslouží první čekající vůz. Po obsloužení smí stejný vůz přijet znovu. Vrať součet čísel obsloužených vozů. Nula u prázdné fronty nic nemění.", "Process the arrival log. A positive number is a cart joining the back unless it is already waiting. Zero serves the first waiting cart. Once served, the same cart may arrive again. Return the sum of served cart numbers. Zero does nothing to an empty queue."),
        "nakladka",
        "int nakladka(int[] denik) {\n    return 0;\n}",
        "int nakladka(int[] denik) {\n    ArrayDeque<Integer> fronta = new ArrayDeque<>();\n    Set<Integer> cekaji = new HashSet<>();\n    int soucet = 0;\n    for (int cislo : denik) {\n        if (cislo > 0) {\n            if (cekaji.add(cislo)) {\n                fronta.add(cislo);\n            }\n        } else if (!fronta.isEmpty()) {\n            int obslouzeny = fronta.removeFirst();\n            cekaji.remove(obslouzeny);\n            soucet += obslouzeny;\n        }\n    }\n    return soucet;\n}",
        [[[[3, 3, 7, 0, 0]], 10], [[[5, 0, 5, 0, 9]], 10], [[[0, 0]], 0], [[[2, 3, 0]], 2]],
        ("Fronta drží pořadí a množina eviduje, kdo právě čeká.", "A queue tracks order and a set tracks who is still waiting."))

    field(lang, 12,
        ("Vrať počet položek po odebrání první. Prázdný vstup dává 0.", "Return the number remaining after removing the first item. Empty input gives 0."),
        "int poOdberu(int[] cisla)",
        "return cisla.length - 1;",
        "return Math.max(0, cisla.length - 1);",
        [[[[4, 7]], 1], [[[]], 0], [[[1]], 0]])

    field(lang, 12,
        ("Vrať první položku neprázdného seznamu.", "Return the first item of a nonempty list."),
        "int hlava(List<Integer> rada)",
        "return rada.get(rada.size() - 1);",
        "return rada.get(0);",
        [[[[2, 7]], 2], [[[9, 1, 5]], 9], [[[0]], 0]])

    field(lang, 12,
        ("Zjisti, jestli množina obsahuje hledaný kód.", "Check whether the set contains the requested code."),
        "boolean evidovan(Set<Integer> kody, int kod)",
        "return !kody.contains(kod);",
        "return kody.contains(kod);",
        [[[[1, 4], 4], True], [[[1, 4], 8], False], [[[], 0], False]])

    field(lang, 12,
        ("Chybějící položka mapy má mít počet 0.", "A missing map entry should give a count of 0."),
        "int kusy(Map<String, Integer> sklad, String kod)",
        "return sklad.get(kod);",
        "return sklad.getOrDefault(kod, 0);",
        [[[{"A":7}, "B"], 0], [[{"A":7}, "A"], 7], [[{}, "A"], 0]])

    field(lang, 12,
        ("Zkopíruj seznam, přidej do kopie hodnotu a vrať její novou délku.", "Copy the list, add the value to the copy and return its new size."),
        "int prirustek(List<Integer> sklad, int kod)",
        "return sklad.size();",
        "List<Integer> kopie = new ArrayList<>(sklad); kopie.add(kod); return kopie.size();",
        [[[[1, 2], 3], 3], [[[], 4], 1], [[[7], 7], 2]])
