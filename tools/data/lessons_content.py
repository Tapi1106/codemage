#!/usr/bin/env python3
"""Minilekce C++ před úkoly (D-155): krátké vysvětlení pojmu, příklad a rychlá otázka.

Spuštění: python tools/data/lessons_content.py → přepíše game/data/tutorial/lessons.json.
Lekce jsou ve třech souborech: tady základ, lessons_cpp_act1.py zbytek 1. dějství, lessons_cpp_act2.py 2. dějství.
Tvar lekce je v lessons_kit.py: text (k čemu pojem je a co se děje), example, question (otázka, možnosti, index správné, proč),
tip (jedna věta, použije ji 1. nápověda), mistake (chybný řádek a proč je špatně; ukáže ho lekce i rada po neúspěchu).
"""
from __future__ import annotations

import json
import pathlib

import lessons_cpp_act1
import lessons_cpp_act2
from lessons_kit import L, t

GAME = pathlib.Path(__file__).resolve().parents[2] / "game"


YES_NO = [t("ano", "yes"), t("ne", "no")]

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
        t("zlato = 10; bez int, když proměnná ještě neexistuje. Překladač to jméno nezná. Poprvé napiš i typ: int zlato = 10;",
          "zlato = 10; without int when the variable does not exist yet. The compiler does not know the name. The first time, write the type too: int zlato = 10;")),
    "return": L(
        t("return ukončí funkci a pošle výsledek zpátky tomu, kdo ji zavolal. Typ před jménem funkce (int, double, bool) říká, "
          "jaký výsledek vrací.",
          "return ends the function and sends the result back to whoever called it. The type before the function name (int, double, bool) says what kind of result it returns."),
        "int dvakrat() {\n    int x = {v};\n    return x * 2;\n}\n", "dvakrat", 4,
        t("Funkce vrací dvojnásobek čísla.", "The function returns twice the number."),
        t("Co vrátí funkce  int f() { return 3; return 5; } ?", "What does int f() { return 3; return 5; } return?"),
        ["3", "5", "8"], 0,
        t("První return funkci ukončí – další řádky se už neprovedou.", "The first return ends the function – later lines never run."),
        t("Výsledek funkce je to, co napíšeš za return.", "The function's result is whatever you write after return."),
        t("int vysledek = x * 2; return 0;\nVýsledek je spočítaný, ale zpátky jde nula. Vrať ho: return vysledek;",
          "int vysledek = x * 2; return 0;\nThe result is computed, but zero is sent back. Return it: return vysledek;")),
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
        t("a + b / 2 místo průměru (a + b) / 2. Dělení má přednost, takže se půlí jen b.",
          "a + b / 2 instead of the average (a + b) / 2. Division goes first, so only b is halved.")),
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
        t("double vysledek = x / 2;\nObě čísla jsou int, takže se desetiny ztratí ještě před uložením. Napiš x / 2.0.",
          "double vysledek = x / 2;\nBoth numbers are int, so the decimals are lost before the result is stored. Write x / 2.0.")),
    "modulo": L(
        t("Operátor % vrátí zbytek po dělení: 7 % 3 je 1, protože 7 = 2·3 + 1. Hodí se na sudá a lichá čísla "
          "nebo na rozdělování do skupin. U záporného čísla je záporný i zbytek: -7 % 3 je -1.",
          "% gives the remainder: 7 % 3 is 1 because 7 = 2·3 + 1. Useful for even/odd numbers and grouping. For a negative number the remainder is negative too: -7 % 3 is -1."),
        "int zbytek() {\n    int vejce = {v};\n    return vejce % 3;\n}\n", "zbytek", 7,
        t("Kolik vajec zbude, když je dáváš do košíků po třech?", "How many eggs are left when packing them by three?"),
        t("Kolik je 10 % 4?", "What is 10 % 4?"),
        ["2", "2.5", "0"], 0,
        t("10 = 2·4 + 2, zbytek je 2.", "10 = 2·4 + 2, the remainder is 2."),
        t("% dává zbytek po dělení – ne procenta.", "% gives the remainder – not a percentage."),
        t("20 % 3 čtené jako dvacet procent ze tří. V C++ je to zbytek po dělení, tedy 2.",
          "20 % 3 read as twenty percent of three. In C++ it is the remainder, so 2.")),
    "comparison": L(
        t("Porovnání < > <= >= == != vrátí true (platí) nebo false (neplatí). Pozor: == porovnává, jedno = přiřazuje.",
          "Comparisons < > <= >= == != give true or false. Careful: == compares, a single = assigns."),
        "bool dost() {\n    int hloubka = {v};\n    return hloubka >= 3;\n}\n", "dost", 4,
        t("Pro jakou hloubku vyjde true?", "For which depth is it true?"),
        t("Co vrátí 5 >= 5?", "What is 5 >= 5?"),
        ["true", "false", t("chyba překladu", "compile error")], 0,
        t(">= znamená „větší nebo rovno“ – rovnost se počítá.", ">= means greater or equal – equality counts."),
        t("Porovnání rovnou vrať: return x >= 3; dá true nebo false.", "Return the comparison directly: return x >= 3;"),
        t("return x = 3;\nJedno rovnítko do x uloží 3 a nic neporovná. Napiš return x == 3;",
          "return x = 3;\nA single equals sign stores 3 in x and compares nothing. Write return x == 3;")),
    "bool": L(
        t("bool je true nebo false. && znamená „a zároveň“ (musí platit obojí), || znamená „nebo“, ! otočí pravdu na nepravdu.",
          "bool is true or false. && means 'and', || means 'or', ! flips true and false."),
        "bool otevri() {\n    int h = {v};\n    return h >= 3 && h <= 5;\n}\n", "otevri", 4,
        t("Mříž se otevře jen pro hloubku 3 až 5.", "The grate opens only for depth 3 to 5."),
        t("Co vrátí  true && false ?", "What is true && false?"),
        ["true", "false"], 1,
        t("&& chce, aby platilo obojí – tady neplatí druhá část.", "&& needs both to hold – the second part doesn't."),
        t("Dvě podmínky spoj && (obě musí platit) nebo || (stačí jedna).", "Join two conditions with && (both) or || (either)."),
        t("return 3 <= h <= 5;\nNejdřív se porovná 3 <= h a z odpovědi je 0 nebo 1. To je vždy menší než 5, takže vyjde pokaždé true. Napiš h >= 3 && h <= 5.",
          "return 3 <= h <= 5;\nFirst 3 <= h is compared and the answer becomes 0 or 1. That is always less than 5, so you get true every time. Write h >= 3 && h <= 5.")),
    "types": L(
        t("Typ říká, co v krabičce je: int celé číslo, double desetinné číslo, bool pravda/nepravda, char jeden znak.",
          "The type says what is in the box: int whole number, double decimal, bool true/false, char one character."),
        "double vaha() {\n    double kila = {v};\n    return kila / 2;\n}\n", "vaha", 5,
        t("double si pamatuje i desetinnou část.", "A double keeps the decimal part."),
        t("Co zůstane v  int x = 2.7; ?", "What stays in int x = 2.7;?"),
        ["2.7", "3", "2"], 2,
        t("int desetinnou část prostě zahodí.", "An int simply drops the decimals."),
        t("Když potřebuješ desetinné číslo, použij double.", "Use double when you need decimals."),
        t("int kila = 2.5;\nUloží se jen 2 a půlka tiše zmizí. Na desetinná čísla použij double.",
          "int kila = 2.5;\nOnly 2 is stored and the half silently disappears. Use double for decimals.")),
    "print": L(
        t("print vypíše hodnotu do konzole kouzla. Nic nemění, jen ukáže – skvělé na zjištění, co se v kódu děje. Je to funkce hry. Program mimo hru vypisuje přes std::cout, naučíš se to ve Městě Funkcí.",
          "print writes a value to the spell console. It changes nothing, it only shows, which is great for finding out what the code does. It belongs to the game. A program outside the game prints with std::cout, which you learn in the City of Functions."),
        "void ukaz() {\n    int a = {v};\n    print(a * 10);\n}\n", "ukaz", 3,
        t("Výstup je to, co se vypíše.", "The output is what gets printed."),
        t("Změní print(x) hodnotu x?", "Does print(x) change x?"),
        YES_NO, 1,
        t("print jen ukazuje.", "print only shows."),
        t("Výstup je přesně to, co vypíše print – projdi kód řádek po řádku.", "The output is exactly what print writes – walk the code line by line."),
        t("print(a * 10); a čekat, že funkce ten výsledek vrátí. print ho jen ukáže. Zpátky ho pošle až return a * 10;",
          "print(a * 10); and expecting the function to return that result. print only shows it. return a * 10; is what sends it back.")),
    "conditions": L(
        t("if provede příkaz jen tehdy, když platí podmínka v závorce. else je „jinak“ – provede se, když podmínka neplatí.",
          "if runs its statement only when the condition in the parentheses holds. else means otherwise: it runs when the condition does not hold."),
        "int vetsi() {\n    int a = {v};\n    int b = 5;\n    if (a > b) return a;\n    return b;\n}\n", "vetsi", 8,
        t("Funkce vrátí větší z čísel a a 5.", "Returns the larger of a and 5."),
        t("if (3 > 5) return 1; return 2;  Co se vrátí?", "if (3 > 5) return 1; return 2; What is returned?"),
        ["1", "2"], 1,
        t("3 > 5 neplatí, takže se return 1 přeskočí.", "3 > 5 is false, so return 1 is skipped."),
        t("Rozmysli všechny případy: co když platí, co když ne, co když jsou čísla stejná.", "Think through every case: true, false, and equal values."),
        t("if (a > b); return a;\nStředník za závorkou podmínku ukončí, takže return a; proběhne vždy. Za závorku nepatří.",
          "if (a > b); return a;\nThe semicolon after the parentheses ends the condition, so return a; always runs. It does not belong there.")),
    "switch": L(
        t("switch vybere větev podle hodnoty: case 1: … case 2: …. Každou větev ukonči break (nebo return), jinak kód "
          "propadne do další.",
          "switch picks a branch by value: case 1: … case 2: …. End every branch with break (or return), otherwise the code falls through into the next one."),
        "int cena() {\n    int druh = {v};\n    switch (druh) {\n        case 1: return 2;\n        case 2: return 5;\n        default: return 0;\n    }\n}\n",
        "cena", 2, t("Zkus 1, 2 nebo cokoli jiného.", "Try 1, 2 or anything else."),
        t("Co se stane bez break?", "What happens without break?"),
        [t("nic", "nothing"), t("pokračuje se do dalšího case", "it runs on into the next case"), t("chyba překladu", "compile error")], 1,
        t("Bez break kód „propadne“ do dalšího case.", "Without break it falls through to the next case."),
        t("Každý case ukonči break nebo return.", "End every case with break or return."),
        t("case 1: cena = 2; case 2: cena = 5;\nZa první větví chybí break, kód propadne dál a pro druh 1 vyjde také 5.",
          "case 1: cena = 2; case 2: cena = 5;\nThe first branch lacks break, so the code falls through and kind 1 also gives 5.")),
    "short_circuit": L(
        t("U && se druhá část vůbec nevyhodnotí, když první je false; u || když první je true. Tak jde bezpečně napsat "
          "x != 0 && 10 / x > 2, i když x může být nula.",
          "&& does not evaluate the second part at all when the first is false, and || when the first is true. That makes x != 0 && 10 / x > 2 safe even when x may be zero."),
        "bool bezpecne() {\n    int x = {v};\n    return x != 0 && 10 / x > 2;\n}\n", "bezpecne", 0,
        t("Pro 0 se dělení vůbec neprovede.", "For 0 the division never runs."),
        t("Provede se v  false && f()  volání f()?", "Is f() called in false && f()?"),
        YES_NO, 1,
        t("Výsledek je jasný už z false, druhá část se přeskočí.", "The result is already false, the rest is skipped."),
        t("Nejdřív kontrolu, pak nebezpečnou část: x != 0 && …", "Check first, then the risky part: x != 0 && …"),
        t("return 10 / x > 2 && x != 0;\nDělí se dřív, než se zjistí, že x je nula. Kontrola patří doleva.",
          "return 10 / x > 2 && x != 0;\nThe division happens before you find out that x is zero. The check belongs on the left.")),
    "loops": L(
        t("Cyklus opakuje kód. for (int i = 0; i < n; i++) proběhne přesně n-krát; while (podmínka) běží, dokud podmínka platí.",
          "A loop repeats code. for (int i = 0; i < n; i++) runs exactly n times, while (condition) keeps running as long as the condition holds."),
        "int kroky() {\n    int n = {v};\n    int soucet = 0;\n    for (int i = 0; i < n; i++) {\n        soucet += 2;\n    }\n    return soucet;\n}\n",
        "kroky", 4, t("Každé kolo přidá 2.", "Each round adds 2."),
        t("Kolikrát proběhne  for (int i = 1; i < 5; i++) ?", "How many times does for (int i = 1; i < 5; i++) run?"),
        ["5", "4", "6"], 1,
        t("i jde 1, 2, 3, 4 – při 5 už podmínka neplatí.", "i goes 1, 2, 3, 4 – at 5 the condition fails."),
        t("Spočítej, kolikrát cyklus proběhne: odkud i začíná a kdy podmínka přestane platit.", "Count the rounds: where i starts and when the condition stops holding."),
        t("for (int i = 0; i <= n; i++) proběhne o jedno kolo víc, protože se počítá i nula. Pro n kol piš i < n.",
          "for (int i = 0; i <= n; i++) runs one round too many, because zero counts as well. For n rounds write i < n.")),
    "do_while": L(
        t("do { … } while (podmínka); proběhne vždy aspoň jednou – podmínka se kontroluje až na konci.",
          "do { … } while (condition); always runs at least once, because the condition is checked only at the end."),
        "int pokusy() {\n    int n = {v};\n    int k = 0;\n    do { k++; } while (k < n);\n    return k;\n}\n", "pokusy", 0,
        t("I pro 0 proběhne jednou.", "Even for 0 it runs once."),
        t("Kolikrát proběhne  do { } while (false); ?", "How many times does do { } while (false); run?"),
        ["0", "1"], 1, t("Tělo proběhne, teprve pak se kontroluje.", "The body runs, then the check."),
        t("do-while použij, když se má něco stát aspoň jednou.", "Use do-while when something must happen at least once."),
        t("do { hp--; } while (hp > 0);\nKdyž hp začne na nule, klesne na -1, protože tělo proběhne před kontrolou. Tady patří obyčejné while.",
          "do { hp--; } while (hp > 0);\nIf hp starts at zero it drops to -1, because the body runs before the check. A plain while belongs here.")),
    "nested_loops": L(
        t("Cyklus v cyklu: vnitřní proběhne celý pro každé kolo vnějšího. 3 × 4 kola = 12 opakování.",
          "A loop inside a loop: the inner one runs in full for every round of the outer one. 3 × 4 rounds = 12 repeats."),
        "int mrizka() {\n    int n = {v};\n    int c = 0;\n    for (int r = 0; r < n; r++)\n        for (int s = 0; s < 3; s++) c++;\n    return c;\n}\n", "mrizka", 2,
        t("Řádky × sloupce.", "Rows × columns."),
        t("Kolikrát proběhne vnitřní tělo pro vnější 2 a vnitřní 5 kol?", "How often does the inner body run for 2 outer and 5 inner rounds?"),
        ["7", "10", "25"], 1, t("2 · 5 = 10.", "2 · 5 = 10."),
        t("Vnitřní cyklus proběhne celý pro každé kolo vnějšího.", "The inner loop runs fully for every outer round."),
        t("for (int s = 0; s < 3; r++)\nVnitřní cyklus zvyšuje r místo s, takže s zůstane 0 a cyklus neskončí. Každý cyklus hlídá svou proměnnou.",
          "for (int s = 0; s < 3; r++)\nThe inner loop increases r instead of s, so s stays 0 and the loop never ends. Each loop looks after its own variable.")),
    "functions": L(
        t("Funkce je pojmenovaný kus kódu, který můžeš volat znovu. V závorce dostane parametry (vstupy) a return vrátí výsledek.",
          "A function is a named piece of code you can call again and again. It receives parameters (inputs) in the parentheses and return sends the result back."),
        "int ctverec(int x) {\n    return x * x;\n}\nint pouzij() {\n    return ctverec({v});\n}\n", "pouzij", 3,
        t("pouzij volá funkci ctverec.", "pouzij calls ctverec."),
        t("int f(int a) { return a + 1; }  Kolik je f(f(1))?", "int f(int a) { return a + 1; } What is f(f(1))?"),
        ["2", "3", "4"], 1, t("f(1) = 2, f(2) = 3.", "f(1) = 2, f(2) = 3."),
        t("Pracuj s parametry funkce – jejich hodnoty dodá volající.", "Work with the parameters – the caller supplies the values."),
        t("int ctverec(int x) { return 3 * 3; }\nFunkce parametr nepoužije a pro každé číslo vrátí 9. Počítej s x.",
          "int ctverec(int x) { return 3 * 3; }\nThe function ignores its parameter and returns 9 for every number. Calculate with x.")),
    "references": L(
        t("Reference (int& x) je jiné jméno pro stejnou krabičku. Když ji ve funkci změníš, změní se i proměnná volajícího. const int& čte originál bez kopírování a měnit ho nesmí, hodí se na velká data.",
          "A reference (int& x) is another name for the same box; changing it in the function changes the caller's variable. const int& reads the original without copying and may not change it, which suits large data."),
        "void pridej(int& x) { x += 5; }\nint zkus() {\n    int a = {v};\n    pridej(a);\n    return a;\n}\n", "zkus", 1,
        t("Funkce změnila a přímo.", "The function changed a directly."),
        t("void f(int x) { x = 9; }  Změní f(a) proměnnou a?", "void f(int x) { x = 9; } Does f(a) change a?"),
        YES_NO, 1, t("Bez & dostane funkce kopii.", "Without & the function gets a copy."),
        t("Když má funkce změnit proměnnou volajícího, dej k typu &.", "If a function must change the caller's variable, add & to the type."),
        t("void pridej(int x) { x += 5; }\nBez & se zvětší jen kopie a proměnná volajícího zůstane stejná.",
          "void pridej(int x) { x += 5; }\nWithout & only the copy grows and the caller's variable stays the same.")),
    "scope": L(
        t("Proměnná žije jen uvnitř svých složených závorek { }. Za nimi už neexistuje.",
          "A variable lives only inside its own braces { }. After them it no longer exists."),
        "int platnost() {\n    int a = {v};\n    {\n        int a = 100;\n    }\n    return a;\n}\n", "platnost", 7,
        t("Vnitřní a je jiná krabička.", "The inner a is a different box."),
        t("Existuje proměnná z těla if i za jeho }?", "Does a variable from an if body exist after its }?"),
        YES_NO, 1, t("Končí s blokem.", "It ends with the block."),
        t("Proměnnou vytvoř tam, kde ji ještě potřebuješ.", "Declare the variable where you still need it."),
        t("if (hp > 5) { int bonus = 3; } return bonus;\nProměnná bonus zanikla se závorkou }. Vytvoř ji už před if.",
          "if (hp > 5) { int bonus = 3; } return bonus;\nThe variable bonus ended with the }. Create it before the if.")),
    "recursion": L(
        t("Rekurze = funkce volá sama sebe s menším problémem. Musí mít konec (základní případ), jinak se volá dál a dál, až dojde paměť a program spadne.",
          "Recursion means a function calls itself with a smaller problem. It needs an end (a base case), otherwise it keeps calling until memory runs out and the program crashes."),
        "int faktorial(int n) {\n    if (n <= 1) return 1;\n    return n * faktorial(n - 1);\n}\nint zkus() { return faktorial({v}); }\n", "zkus", 4,
        t("4! = 4·3·2·1. Výsledek rychle roste, od 13 se už do int nevejde.", "4! = 4·3·2·1. The result grows fast, from 13 on it no longer fits in an int."),
        t("Co se stane bez základního případu?", "What happens without a base case?"),
        [t("nic", "nothing"), t("volá se dál, až program spadne", "it keeps calling until the program crashes"), t("vrátí 0", "it returns 0")], 1, t("Každé volání zabere kousek paměti a žádné neskončí.", "Every call takes a bit of memory and none of them ends."),
        t("Nejdřív napiš konec (if pro nejmenší případ), pak volání s menším vstupem.", "Write the base case first, then the smaller call."),
        t("return n * faktorial(n);\nČíslo se nezmenšuje, takže ke konci nikdy nedojdeš. Volej faktorial(n - 1).",
          "return n * faktorial(n);\nThe number never gets smaller, so you never reach the end. Call faktorial(n - 1).")),
    "arrays": L(
        t("Pole drží víc hodnot stejného typu pod jedním jménem. Prvky čísluješ od 0: a[0] je první.",
          "An array holds several values of the same type under one name. Elements are numbered from 0: a[0] is the first."),
        "int druhy() {\n    int a[4] = {3, 8, {v}, 1};\n    return a[2];\n}\n", "druhy", 5,
        t("a[2] je TŘETÍ prvek.", "a[2] is the THIRD element."),
        t("Pole má 5 prvků. Jaký je poslední index?", "An array has 5 elements. What is the last index?"),
        ["5", "4"], 1, t("Indexy 0 až 4.", "Indices 0 to 4."),
        t("Indexy začínají od 0 a končí velikost − 1.", "Indices start at 0 and end at size − 1."),
        t("int a[4] = {3, 8, 5, 1}; return a[4];\nČtyři prvky mají indexy 0 až 3, a[4] už leží za polem. Poslední je a[3].",
          "int a[4] = {3, 8, 5, 1}; return a[4];\nFour elements have indices 0 to 3, a[4] is already outside the array. The last one is a[3].")),
    "vector": L(
        t("vector je pole, které umí růst: push_back přidá prvek, size() řekne počet.",
          "A vector is an array that can grow: push_back adds an element, size() tells how many there are."),
        "int pocet() {\n    std::vector<int> v;\n    for (int i = 0; i < {v}; i++) v.push_back(i);\n    return v.size();\n}\n", "pocet", 3,
        t("Každý push_back přidá jeden prvek.", "Each push_back adds one."),
        t("Kolik prvků má vector po 3× push_back?", "How many elements after 3 push_backs?"),
        ["2", "3", "4"], 1, t("Tři přidání = tři prvky.", "Three pushes = three elements."),
        t("Velikost zjistíš přes size(), přidáš přes push_back.", "Use size() to count and push_back to add."),
        t("std::vector<int> v; v[0] = 5;\nPrázdný vector žádný prvek 0 nemá. Přidej ho přes v.push_back(5);",
          "std::vector<int> v; v[0] = 5;\nAn empty vector has no element 0. Add it with v.push_back(5);")),
    "string": L(
        t("string je text. + spojí dva texty, size() vrátí jeho délku. Počítá bajty: písmena bez háčků a čárek zaberou jeden, česká jako č nebo á v UTF-8 dva.",
          "A string is text. + joins two texts, size() returns the length. It counts bytes: plain English letters take one, Czech letters such as č or á take two in UTF-8."),
        "int delka() {\n    std::string s = \"mag\";\n    for (int i = 0; i < {v}; i++) s += \"!\";\n    return s.size();\n}\n", "delka", 2,
        t("Každý ! přidá znak.", "Each ! adds a character."),
        t("Kolik znaků má \"ahoj\"?", "How many characters in \"ahoj\"?"),
        ["4", "5"], 0, t("a-h-o-j = 4.", "a-h-o-j = 4."),
        t("Text skládej pomocí + a délku zjisti přes size().", "Join text with + and get length with size()."),
        t("std::string s = 'mag';\nApostrofy jsou jen pro jeden znak. Text patří do uvozovek: \"mag\".",
          "std::string s = 'mag';\nApostrophes are for a single character. Text goes in double quotes: \"mag\".")),
    "pointers": L(
        t("Ukazatel (int*) drží adresu jiné proměnné. *p je hodnota, na kterou ukazuje. nullptr znamená „nikam“.",
          "A pointer (int*) holds the address of another variable. *p is the value it points to. nullptr means it points nowhere."),
        "int pres() {\n    int a = {v};\n    int* p = &a;\n    *p = *p + 1;\n    return a;\n}\n", "pres", 4,
        t("Přes ukazatel jsme změnili a.", "We changed a through the pointer."),
        t("Smíš použít *p, když p == nullptr?", "May you use *p when p == nullptr?"),
        YES_NO, 1, t("Nikam neukazuje – nejdřív zkontroluj.", "It points nowhere – check first."),
        t("Před použitím ukazatele zkontroluj, že není nullptr.", "Check a pointer isn't nullptr before use."),
        t("int* p; *p = 5;\nUkazatel ještě nedostal adresu, takže zapisuješ na náhodné místo. Nejdřív ho někam namiř: int* p = &a;",
          "int* p; *p = 5;\nThe pointer has no address yet, so you write to a random place. Aim it first: int* p = &a;")),
    "classes": L(
        t("Třída (class/struct) spojí data a funkce do jednoho typu – třeba Lektvar má sílu a umí ji zdvojnásobit.",
          "A class (class/struct) bundles data and functions into one type. A potion (Lektvar), say, has a strength and can double it."),
        "struct Lektvar {\n    int sila;\n    int dvojity() { return sila * 2; }\n};\nint zkus() {\n    Lektvar l;\n    l.sila = {v};\n    return l.dvojity();\n}\n", "zkus", 3,
        t("Metoda pracuje s daty objektu.", "A method works with the object's data."),
        t("Jak se dostaneš k poli sila objektu l?", "How do you reach field sila of object l?"),
        ["l.sila", "sila.l", "l->sila"], 0, t("U objektu tečka, u ukazatele šipka.", "Dot for objects, arrow for pointers."),
        t("Data objektu čti přes tečku: objekt.pole.", "Read object data with a dot: object.field."),
        t("l->sila u obyčejného objektu se nepřeloží. Šipka patří ukazateli, objekt má tečku: l.sila.",
          "l->sila on a plain object does not compile. The arrow is for pointers, an object uses a dot: l.sila.")),
    "templates": L(
        t("Šablona (template) napíše funkci jednou pro libovolný typ – T doplní překladač při volání.",
          "A template writes a function once for any type. The compiler fills in T when you call it."),
        "template <typename T>\nT vetsi(T a, T b) { return a > b ? a : b; }\nint zkus() { return vetsi({v}, 5); }\n", "zkus", 8,
        t("Stejná funkce by fungovala i pro double.", "The same function would work for double."),
        t("Co je T ve volání vetsi(2.5, 1.0)?", "What is T in vetsi(2.5, 1.0)?"),
        ["int", "double"], 1, t("Typ se odvodí z argumentů.", "The type is deduced from the arguments."),
        t("Místo konkrétního typu piš T – kompilátor ho doplní.", "Write T instead of a concrete type."),
        t("vetsi(2.5, 1)\nPrvní argument je double, druhý int a jedno T nemůže být obojí. Napiš vetsi(2.5, 1.0).",
          "vetsi(2.5, 1)\nThe first argument is a double, the second an int, and one T cannot be both. Write vetsi(2.5, 1.0).")),
}

LESSONS |= lessons_cpp_act1.LESSONS | lessons_cpp_act2.LESSONS

# Pojmy úkolů, které vysvětluje lekce jiného jména.
ALIASES = {"comparisons": "comparison"}

# Pojem se poprvé učí jinde, než kde stojí ve Stromu Znalostí: RAII potřebuje třídy a výjimky z 9. oblasti.
TAUGHT_IN = {"raii": 9}
# Rysy, které úkoly oblasti zapínají dřív než jejich fáze (features_required).
FEATURES = {"references": ["references"]}


def phases() -> dict[str, int]:
    """Fáze jazyka (1 až 8), ve které hráč pojem potká. Příklad v ní musí projít herním interpretem."""
    concepts = json.loads((GAME / "data/knowledge/concepts.json").read_text(encoding="utf-8"))["concepts"]
    regions = {c["id"]: TAUGHT_IN.get(c["id"], int(c["region"]) if c["region"].isdigit() else 9) for c in concepts}
    return {id: min(region, 8) for id, region in regions.items()}


def main() -> None:
    phase = phases()
    for id, lesson in LESSONS.items():
        if "entry" in lesson["example"]:
            lesson["example"]["phase"] = phase.get(id, 1)
            if id in FEATURES:
                lesson["example"]["features"] = FEATURES[id]
    p = GAME / "data/tutorial/lessons.json"
    p.write_text(json.dumps({"lessons": LESSONS, "aliases": ALIASES}, ensure_ascii=False, indent=2) + "\n",
                 encoding="utf-8", newline="\n")
    print(len(LESSONS), "lekcí →", p.relative_to(GAME.parent))


if __name__ == "__main__":
    main()
