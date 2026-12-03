#!/usr/bin/env python3
"""Minilekce před úkoly (D-155): krátké vysvětlení pojmu, živý příklad se změnitelným číslem a rychlá otázka.

Spuštění: python tools/data/lessons_content.py → přepíše game/data/tutorial/lessons.json.
Každá lekce: text (2–3 věty), example (kód s {v} = číslo, které hráč mění, entry, start, popis), question
(otázka, 3 možnosti, index správné, proč), tip (jedna věta – použije ji 1. nápověda a rada po neúspěchu),
mistake (nejčastější chyba).
"""
from __future__ import annotations

import json
import pathlib

GAME = pathlib.Path(__file__).resolve().parents[2] / "game"


def t(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


def L(text, code, entry, start, note, question, options, correct, why, tip, mistake):
    return {"text": text, "example": {"code": code, "entry": entry, "start": start, "note": note},
            "question": {"q": question, "options": options, "correct": correct, "why": why},
            "tip": tip, "mistake": mistake}


LESSONS = {
    "variables": L(
        t("Proměnná je krabička se jménem, do které si uložíš hodnotu. Napíšeš typ, jméno a hodnotu: int zlato = 10; "
          "Pak místo čísla můžeš všude psát jméno krabičky.",
          "A variable is a named box that stores a value: int gold = 10; Then you can use the name anywhere instead of the number."),
        "int krabicka() {\n    int zlato = {v};\n    return zlato;\n}\n", "krabicka", 10,
        t("Změň číslo v krabičce a sleduj, co funkce vrátí.", "Change the number in the box and watch what the function returns."),
        t("int mana = 5;  mana = 8;  Co je teď v krabičce mana?", "int mana = 5; mana = 8; What is in mana now?"),
        ["5", "8", "13"], 1,
        t("Přiřazení = přepíše starou hodnotu. Krabička drží vždy jen tu poslední.", "Assignment overwrites the old value. The box only keeps the latest one."),
        t("Proměnná si pamatuje hodnotu pod jménem – piš jméno tam, kde potřebuješ číslo.", "A variable remembers a value under a name – use the name where you need the number."),
        t("Použít jméno, které jsi ještě nevytvořil (chybí int před ním).", "Using a name you haven't created yet (missing int).")),
    "return": L(
        t("return ukončí funkci a pošle výsledek zpátky tomu, kdo ji zavolal. Typ před jménem funkce (int, double, bool) říká, "
          "jaký výsledek vrací.",
          "return ends the function and sends the result back. The type before the function name says what it returns."),
        "int dvakrat() {\n    int x = {v};\n    return x * 2;\n}\n", "dvakrat", 4,
        t("Funkce vrací dvojnásobek čísla.", "The function returns twice the number."),
        t("Co vrátí funkce  int f() { return 3; return 5; } ?", "What does int f() { return 3; return 5; } return?"),
        ["3", "5", "8"], 0,
        t("První return funkci ukončí – další řádky se už neprovedou.", "The first return ends the function – later lines never run."),
        t("Výsledek funkce je to, co napíšeš za return.", "The function's result is whatever you write after return."),
        t("Spočítat výsledek, ale zapomenout ho vrátit (return 0 zůstane).", "Computing the result but forgetting to return it (return 0 stays).")),
    "expressions": L(
        t("Výraz spočítá číslo z hodnot a operátorů + - * /. Jako v matematice: násobení a dělení mají přednost, "
          "závorky pořadí změní.",
          "An expression computes a number with + - * /. Like in maths: * and / go first, parentheses change the order."),
        "int vypocet() {\n    int a = {v};\n    return 2 + a * 3;\n}\n", "vypocet", 4,
        t("Nejdřív se násobí a * 3, pak se přičte 2.", "First a * 3, then + 2."),
        t("Kolik je 2 + 3 * 4?", "What is 2 + 3 * 4?"),
        ["20", "14", "24"], 1,
        t("3 * 4 = 12 se počítá dřív, pak 2 + 12 = 14.", "3 * 4 = 12 goes first, then 2 + 12 = 14."),
        t("Výsledek poskládej z proměnných a operátorů; když chceš sčítat dřív, dej to do závorek.", "Build the result from variables and operators; use parentheses to add first."),
        t("Zapomenout na přednost násobení – (a + b) / 2 není a + b / 2.", "Forgetting precedence – (a + b) / 2 is not a + b / 2.")),
    "integer_division": L(
        t("Když dělíš dvě celá čísla (int), výsledek je zase celé číslo a desetinná část se zahodí: 7 / 2 je 3. "
          "Aby vyšlo 3.5, musí být aspoň jedno číslo desetinné: 7 / 2.0.",
          "Dividing two ints gives an int, the decimals are dropped: 7 / 2 is 3. To get 3.5, one side must be a decimal: 7 / 2.0."),
        "double pulka() {\n    int x = {v};\n    return x / 2;\n}\n", "pulka", 7,
        t("Zkus liché číslo – kam zmizela polovina?", "Try an odd number – where did the half go?"),
        t("Kolik je 9 / 2 v C++, když jsou obě čísla int?", "What is 9 / 2 in C++ when both are int?"),
        ["4.5", "4", "5"], 1,
        t("int / int je int – desetinná část se useknutím zahodí.", "int / int is an int – the decimal part is cut off."),
        t("Jedno z čísel při dělení udělej desetinné (2.0), jinak se zbytek ztratí.", "Make one side of the division a decimal (2.0) or the remainder is lost."),
        t("double vysledek = x / 2; – dělí se pořád jako int.", "double r = x / 2; – it still divides as int.")),
    "modulo": L(
        t("Operátor % vrátí zbytek po dělení: 7 % 3 je 1, protože 7 = 2·3 + 1. Hodí se na sudá a lichá čísla "
          "nebo na rozdělování do skupin.",
          "% gives the remainder: 7 % 3 is 1 because 7 = 2·3 + 1. Useful for even/odd numbers and grouping."),
        "int zbytek() {\n    int vejce = {v};\n    return vejce % 3;\n}\n", "zbytek", 7,
        t("Kolik vajec zbude, když je dáváš do košíků po třech?", "How many eggs are left when packing them by three?"),
        t("Kolik je 10 % 4?", "What is 10 % 4?"),
        ["2", "2.5", "0"], 0,
        t("10 = 2·4 + 2, zbytek je 2.", "10 = 2·4 + 2, the remainder is 2."),
        t("% dává zbytek po dělení – ne procenta.", "% gives the remainder – not a percentage."),
        t("Plést si % s procenty.", "Confusing % with percent.")),
    "comparison": L(
        t("Porovnání < > <= >= == != vrátí true (platí) nebo false (neplatí). Pozor: == porovnává, jedno = přiřazuje.",
          "Comparisons < > <= >= == != give true or false. Careful: == compares, a single = assigns."),
        "bool dost() {\n    int hloubka = {v};\n    return hloubka >= 3;\n}\n", "dost", 4,
        t("Pro jakou hloubku vyjde true?", "For which depth is it true?"),
        t("Co vrátí 5 >= 5?", "What is 5 >= 5?"),
        ["true", "false", "chyba"], 0,
        t(">= znamená „větší nebo rovno“ – rovnost se počítá.", ">= means greater or equal – equality counts."),
        t("Porovnání rovnou vrať: return x >= 3; dá true nebo false.", "Return the comparison directly: return x >= 3;"),
        t("Napsat = místo ==.", "Writing = instead of ==.")),
    "bool": L(
        t("bool je true nebo false. && znamená „a zároveň“ (musí platit obojí), || znamená „nebo“, ! otočí pravdu na nepravdu.",
          "bool is true or false. && means 'and', || means 'or', ! flips true and false."),
        "bool otevri() {\n    int h = {v};\n    return h >= 3 && h <= 5;\n}\n", "otevri", 4,
        t("Mříž se otevře jen pro hloubku 3 až 5.", "The grate opens only for depth 3 to 5."),
        t("Co vrátí  true && false ?", "What is true && false?"),
        ["true", "false"], 1,
        t("&& chce, aby platilo obojí – tady neplatí druhá část.", "&& needs both to hold – the second part doesn't."),
        t("Dvě podmínky spoj && (obě musí platit) nebo || (stačí jedna).", "Join two conditions with && (both) or || (either)."),
        t("Napsat 3 <= h <= 5 jako v matematice.", "Writing 3 <= h <= 5 like in maths.")),
    "types": L(
        t("Typ říká, co v krabičce je: int celé číslo, double desetinné číslo, bool pravda/nepravda, char jeden znak.",
          "The type says what is in the box: int whole number, double decimal, bool true/false, char one character."),
        "double vaha() {\n    double kila = {v};\n    return kila / 2;\n}\n", "vaha", 5,
        t("double si pamatuje i desetinnou část.", "A double keeps the decimal part."),
        t("Co zůstane v  int x = 2.7; ?", "What stays in int x = 2.7;?"),
        ["2.7", "3", "2"], 2,
        t("int desetinnou část prostě zahodí.", "An int simply drops the decimals."),
        t("Když potřebuješ desetinné číslo, použij double.", "Use double when you need decimals."),
        t("Uložit desetinné číslo do int.", "Storing a decimal in an int.")),
    "print": L(
        t("print vypíše hodnotu do konzole kouzla. Nic nemění, jen ukáže – skvělé na zjištění, co se v kódu děje.",
          "print writes a value to the spell console. It changes nothing, it only shows."),
        "void ukaz() {\n    int a = {v};\n    print(a * 10);\n}\n", "ukaz", 3,
        t("Výstup je to, co se vypíše.", "The output is what gets printed."),
        t("Změní print(x) hodnotu x?", "Does print(x) change x?"),
        ["ano", "ne"], 1,
        t("print jen ukazuje.", "print only shows."),
        t("Výstup je přesně to, co vypíše print – projdi kód řádek po řádku.", "The output is exactly what print writes – walk the code line by line."),
        t("Čekat, že print vrátí výsledek funkce.", "Expecting print to return the result.")),
    "conditions": L(
        t("if provede příkaz jen tehdy, když platí podmínka v závorce. else je „jinak“ – provede se, když podmínka neplatí.",
          "if runs only when the condition holds. else runs otherwise."),
        "int vetsi() {\n    int a = {v};\n    int b = 5;\n    if (a > b) return a;\n    return b;\n}\n", "vetsi", 8,
        t("Funkce vrátí větší z čísel a a 5.", "Returns the larger of a and 5."),
        t("if (3 > 5) return 1; return 2;  Co se vrátí?", "if (3 > 5) return 1; return 2; What is returned?"),
        ["1", "2"], 1,
        t("3 > 5 neplatí, takže se return 1 přeskočí.", "3 > 5 is false, so return 1 is skipped."),
        t("Rozmysli všechny případy: co když platí, co když ne, co když jsou čísla stejná.", "Think through every case: true, false, and equal values."),
        t("Zapomenout na případ, kdy podmínka neplatí.", "Forgetting the case where the condition is false.")),
    "switch": L(
        t("switch vybere větev podle hodnoty: case 1: … case 2: …. Každou větev ukonči break (nebo return), jinak kód "
          "propadne do další.",
          "switch picks a branch by value. End each case with break or return, otherwise it falls through."),
        "int cena() {\n    int druh = {v};\n    switch (druh) {\n        case 1: return 2;\n        case 2: return 5;\n        default: return 0;\n    }\n}\n",
        "cena", 2, t("Zkus 1, 2 nebo cokoli jiného.", "Try 1, 2 or anything else."),
        t("Co se stane bez break?", "What happens without break?"),
        ["nic", "pokračuje se do dalšího case", "chyba překladu"], 1,
        t("Bez break kód „propadne“ do dalšího case.", "Without break it falls through to the next case."),
        t("Každý case ukonči break nebo return.", "End every case with break or return."),
        t("Zapomenutý break.", "A forgotten break.")),
    "short_circuit": L(
        t("U && se druhá část vůbec nevyhodnotí, když první je false; u || když první je true. Tak se dá bezpečně psát "
          "e != nullptr && e->hp() > 0.",
          "&& skips the second part when the first is false; || when the first is true."),
        "bool bezpecne() {\n    int x = {v};\n    return x != 0 && 10 / x > 2;\n}\n", "bezpecne", 0,
        t("Pro 0 se dělení vůbec neprovede.", "For 0 the division never runs."),
        t("Provede se v  false && f()  volání f()?", "Is f() called in false && f()?"),
        ["ano", "ne"], 1,
        t("Výsledek je jasný už z false, druhá část se přeskočí.", "The result is already false, the rest is skipped."),
        t("Nejdřív kontrolu, pak nebezpečnou část: x != 0 && …", "Check first, then the risky part: x != 0 && …"),
        t("Prohodit pořadí – nejdřív dělit, pak kontrolovat.", "Swapping the order – divide first, check later.")),
    "loops": L(
        t("Cyklus opakuje kód. for (int i = 0; i < n; i++) proběhne přesně n-krát; while (podmínka) běží, dokud podmínka platí.",
          "A loop repeats code. for (int i = 0; i < n; i++) runs exactly n times; while runs while the condition holds."),
        "int kroky() {\n    int n = {v};\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        soucet += 2;\n    }\n    return soucet;\n}\n",
        "kroky", 4, t("Každé kolo přidá 2.", "Each round adds 2."),
        t("Kolikrát proběhne  for (int i = 1; i < 5; i++) ?", "How many times does for (int i = 1; i < 5; i++) run?"),
        ["5", "4", "6"], 1,
        t("i jde 1, 2, 3, 4 – při 5 už podmínka neplatí.", "i goes 1, 2, 3, 4 – at 5 the condition fails."),
        t("Spočítej, kolikrát cyklus proběhne: odkud i začíná a kdy podmínka přestane platit.", "Count the rounds: where i starts and when the condition stops holding."),
        t("O jedno kolo víc nebo míň (< vs <=, začátek na 0 vs 1).", "One round too many or too few (< vs <=, start at 0 vs 1).")),
    "do_while": L(
        t("do { … } while (podmínka); proběhne vždy aspoň jednou – podmínka se kontroluje až na konci.",
          "do { … } while (cond); always runs at least once – the check is at the end."),
        "int pokusy() {\n    int n = {v};\n    int k = 0;\n    do { k++; } while (k < n);\n    return k;\n}\n", "pokusy", 0,
        t("I pro 0 proběhne jednou.", "Even for 0 it runs once."),
        t("Kolikrát proběhne  do { } while (false); ?", "How many times does do { } while (false); run?"),
        ["0", "1"], 1, t("Tělo proběhne, teprve pak se kontroluje.", "The body runs, then the check."),
        t("do-while použij, když se má něco stát aspoň jednou.", "Use do-while when something must happen at least once."),
        t("Čekat, že se tělo při nepravdivé podmínce neprovede.", "Expecting the body to be skipped when the condition is false.")),
    "nested_loops": L(
        t("Cyklus v cyklu: vnitřní proběhne celý pro každé kolo vnějšího. 3 × 4 kola = 12 opakování.",
          "A loop inside a loop: the inner one runs fully for each outer round. 3 × 4 = 12 repeats."),
        "int mrizka() {\n    int n = {v};\n    int c = 0;\n    for (int r = 0; r < n; r++)\n        for (int s = 0; s < 3; s++) c++;\n    return c;\n}\n", "mrizka", 2,
        t("Řádky × sloupce.", "Rows × columns."),
        t("Kolikrát proběhne vnitřní tělo pro vnější 2 a vnitřní 5 kol?", "How often does the inner body run for 2 outer and 5 inner rounds?"),
        ["7", "10", "25"], 1, t("2 · 5 = 10.", "2 · 5 = 10."),
        t("Vnitřní cyklus proběhne celý pro každé kolo vnějšího.", "The inner loop runs fully for every outer round."),
        t("Použít stejnou proměnnou i pro oba cykly.", "Using the same variable i for both loops.")),
    "functions": L(
        t("Funkce je pojmenovaný kus kódu, který můžeš volat znovu. V závorce dostane parametry (vstupy) a return vrátí výsledek.",
          "A function is named reusable code. It gets parameters and returns a result."),
        "int ctverec(int x) {\n    return x * x;\n}\nint pouzij() {\n    return ctverec({v});\n}\n", "pouzij", 3,
        t("pouzij volá funkci ctverec.", "pouzij calls ctverec."),
        t("int f(int a) { return a + 1; }  Kolik je f(f(1))?", "int f(int a) { return a + 1; } What is f(f(1))?"),
        ["2", "3", "4"], 1, t("f(1) = 2, f(2) = 3.", "f(1) = 2, f(2) = 3."),
        t("Pracuj s parametry funkce – jejich hodnoty dodá volající.", "Work with the parameters – the caller supplies the values."),
        t("Napsat konkrétní číslo místo parametru.", "Hard-coding a number instead of using the parameter.")),
    "references": L(
        t("Reference (int& x) je jiné jméno pro stejnou krabičku. Když ji ve funkci změníš, změní se i proměnná volajícího.",
          "A reference (int& x) is another name for the same box; changing it changes the caller's variable."),
        "void pridej(int& x) { x += 5; }\nint zkus() {\n    int a = {v};\n    pridej(a);\n    return a;\n}\n", "zkus", 1,
        t("Funkce změnila a přímo.", "The function changed a directly."),
        t("void f(int x) { x = 9; }  Změní f(a) proměnnou a?", "void f(int x) { x = 9; } Does f(a) change a?"),
        ["ano", "ne"], 1, t("Bez & dostane funkce kopii.", "Without & the function gets a copy."),
        t("Když má funkce změnit proměnnou volajícího, dej k typu &.", "If a function must change the caller's variable, add & to the type."),
        t("Zapomenout & a měnit jen kopii.", "Forgetting & and changing a copy.")),
    "scope": L(
        t("Proměnná žije jen uvnitř svých složených závorek { }. Za nimi už neexistuje.",
          "A variable lives only inside its braces { }."),
        "int platnost() {\n    int a = {v};\n    {\n        int a = 100;\n    }\n    return a;\n}\n", "platnost", 7,
        t("Vnitřní a je jiná krabička.", "The inner a is a different box."),
        t("Existuje proměnná z těla if i za jeho }?", "Does a variable from an if body exist after its }?"),
        ["ano", "ne"], 1, t("Končí s blokem.", "It ends with the block."),
        t("Proměnnou vytvoř tam, kde ji ještě potřebuješ.", "Declare the variable where you still need it."),
        t("Použít proměnnou mimo její blok.", "Using a variable outside its block.")),
    "recursion": L(
        t("Rekurze = funkce volá sama sebe s menším problémem. Musí mít konec (základní případ), jinak se volá donekonečna.",
          "Recursion: a function calls itself with a smaller problem. It needs a base case."),
        "int faktorial(int n) {\n    if (n <= 1) return 1;\n    return n * faktorial(n - 1);\n}\nint zkus() { return faktorial({v}); }\n", "zkus", 4,
        t("4! = 4·3·2·1.", "4! = 4·3·2·1."),
        t("Co se stane bez základního případu?", "What happens without a base case?"),
        ["nic", "volá se donekonečna", "vrátí 0"], 1, t("Nikdy neskončí.", "It never ends."),
        t("Nejdřív napiš konec (if pro nejmenší případ), pak volání s menším vstupem.", "Write the base case first, then the smaller call."),
        t("Chybějící nebo špatný základní případ.", "A missing or wrong base case.")),
    "arrays": L(
        t("Pole drží víc hodnot stejného typu pod jedním jménem. Prvky čísluješ od 0: a[0] je první.",
          "An array holds many values of one type. Indexing starts at 0."),
        "int druhy() {\n    int a[4] = {3, 8, {v}, 1};\n    return a[2];\n}\n", "druhy", 5,
        t("a[2] je TŘETÍ prvek.", "a[2] is the THIRD element."),
        t("Pole má 5 prvků. Jaký je poslední index?", "An array has 5 elements. What is the last index?"),
        ["5", "4"], 1, t("Indexy 0 až 4.", "Indices 0 to 4."),
        t("Indexy začínají od 0 a končí velikost − 1.", "Indices start at 0 and end at size − 1."),
        t("Sáhnout na a[velikost] – mimo pole.", "Accessing a[size] – out of bounds.")),
    "vector": L(
        t("vector je pole, které umí růst: push_back přidá prvek, size() řekne počet.",
          "vector is a growable array: push_back adds, size() counts."),
        "int pocet() {\n    std::vector<int> v;\n    for (int i = 0; i < {v}; i++) v.push_back(i);\n    return v.size();\n}\n", "pocet", 3,
        t("Každý push_back přidá jeden prvek.", "Each push_back adds one."),
        t("Kolik prvků má vector po 3× push_back?", "How many elements after 3 push_backs?"),
        ["2", "3", "4"], 1, t("Tři přidání = tři prvky.", "Three pushes = three elements."),
        t("Velikost zjistíš přes size(), přidáš přes push_back.", "Use size() to count and push_back to add."),
        t("Číst prvek, který ještě neexistuje.", "Reading an element that doesn't exist yet.")),
    "string": L(
        t("string je text. + spojí dva texty, size() vrátí počet znaků.",
          "string is text. + joins texts, size() returns the length."),
        "int delka() {\n    std::string s = \"mag\";\n    for (int i = 0; i < {v}; i++) s += \"!\";\n    return s.size();\n}\n", "delka", 2,
        t("Každý ! přidá znak.", "Each ! adds a character."),
        t("Kolik znaků má \"ahoj\"?", "How many characters in \"ahoj\"?"),
        ["4", "5"], 0, t("a-h-o-j = 4.", "a-h-o-j = 4."),
        t("Text skládej pomocí + a délku zjisti přes size().", "Join text with + and get length with size()."),
        t("Plést si znak 'a' a text \"a\".", "Confusing 'a' and \"a\".")),
    "pointers": L(
        t("Ukazatel (int*) drží adresu jiné proměnné. *p je hodnota, na kterou ukazuje. nullptr znamená „nikam“.",
          "A pointer holds the address of another variable. *p is the value it points to. nullptr means nowhere."),
        "int pres() {\n    int a = {v};\n    int* p = &a;\n    *p = *p + 1;\n    return a;\n}\n", "pres", 4,
        t("Přes ukazatel jsme změnili a.", "We changed a through the pointer."),
        t("Smíš použít *p, když p == nullptr?", "May you use *p when p == nullptr?"),
        ["ano", "ne"], 1, t("Nikam neukazuje – nejdřív zkontroluj.", "It points nowhere – check first."),
        t("Před použitím ukazatele zkontroluj, že není nullptr.", "Check a pointer isn't nullptr before use."),
        t("Dereferencovat nullptr.", "Dereferencing nullptr.")),
    "classes": L(
        t("Třída (class/struct) spojí data a funkce do jednoho typu – třeba Lektvar má sílu a umí se vypít.",
          "A class bundles data and functions into one type."),
        "struct Lektvar {\n    int sila;\n    int dvojity() { return sila * 2; }\n};\nint zkus() {\n    Lektvar l;\n    l.sila = {v};\n    return l.dvojity();\n}\n", "zkus", 3,
        t("Metoda pracuje s daty objektu.", "A method works with the object's data."),
        t("Jak se dostaneš k poli sila objektu l?", "How do you reach field sila of object l?"),
        ["l.sila", "sila.l", "l->sila"], 0, t("U objektu tečka, u ukazatele šipka.", "Dot for objects, arrow for pointers."),
        t("Data objektu čti přes tečku: objekt.pole.", "Read object data with a dot: object.field."),
        t("Použít -> u obyčejného objektu.", "Using -> on a plain object.")),
    "templates": L(
        t("Šablona (template) napíše funkci jednou pro libovolný typ – T se doplní při volání.",
          "A template writes a function once for any type T."),
        "template <typename T>\nT vetsi(T a, T b) { return a > b ? a : b; }\nint zkus() { return vetsi({v}, 5); }\n", "zkus", 8,
        t("Stejná funkce by fungovala i pro double.", "The same function would work for double."),
        t("Co je T ve volání vetsi(2.5, 1.0)?", "What is T in vetsi(2.5, 1.0)?"),
        ["int", "double"], 1, t("Typ se odvodí z argumentů.", "The type is deduced from the arguments."),
        t("Místo konkrétního typu piš T – kompilátor ho doplní.", "Write T instead of a concrete type."),
        t("Smíchat různé typy argumentů pro jedno T.", "Mixing argument types for one T.")),
}

# Pojmy, které mají stejné vysvětlení jako jiné, odkážou na ně.
ALIASES = {"compound_ops": "expressions", "static_cast": "integer_division", "elements": None, "spells": None, "hacking": None,
           "blocks": "functions", "algorithms_basic": "loops"}


def main() -> None:
    p = GAME / "data/tutorial/lessons.json"
    p.write_text(json.dumps({"lessons": LESSONS, "aliases": {k: v for k, v in ALIASES.items() if v}}, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8", newline="\n")
    print(len(LESSONS), "lekcí →", p)


if __name__ == "__main__":
    main()
