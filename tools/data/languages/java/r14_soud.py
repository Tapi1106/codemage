from kit import code
from java._ulohy import field, method


def fill(lang):
    lang.demo("r14_q01",
        "judge",
        ("Poslední tah brkem", "The last stroke of the quill"),
        ("Soudkyně dává zapisovateli desky na jeden zápis. `try` se zdrojem na konci bloku sám zavolá `close()`, a to i když uvnitř vyletí výjimka. Sleduj, kdy se vypíše `zavreno`.", "The judge lends the recorder a folder for one entry. A try-with-resources statement calls `close()` by itself at the end of the block, even if an exception is thrown inside. Watch when `zavreno` (closed) appears."),
        code("void main() {\n    try (var desky = new Desky()) {\n        IO.println(\"zapis\");\n    }\n}\n\nclass Desky implements AutoCloseable {\n    public void close() {\n        IO.println(\"zavreno\");\n    }\n}"))

    method(lang, "fix",
        "r14_q02",
        "recorder",
        ("Nepřítomný svědek", "The missing witness"),
        ("Zapisovatel dostane jméno svědka nebo `null`. Vrať jméno pomocí `Optional.ofNullable` a `orElse`. Chybějící jméno nahraď slovem `chybi`. Prázdný text je platný, tak se zapisuje anonymní svědek.", "The recorder receives the witness name or `null`. Return it using `Optional.ofNullable` and `orElse`. Use `chybi` (missing) when the name is absent. An empty string is valid and marks an anonymous witness."),
        "svedek",
        "String svedek(String jmeno) {\n    return Optional.of(jmeno).orElse(\"chybi\");\n}",
        "String svedek(String jmeno) {\n    return Optional.ofNullable(jmeno).orElse(\"chybi\");\n}",
        [[["Tera"], "Tera"], [[None], "chybi"], [[""], ""]],
        ("`Optional.of` počítá s tím, že hodnota existuje. Pro hodnotu, která může chybět, má `Optional` jinou metodu.", "`Optional.of` expects the value to be there. `Optional` has another method for a value that may be missing."))

    method(lang, "modify",
        "r14_q03",
        "bailiff",
        ("Druhá police", "The second shelf"),
        ("Soudní sluha dostane pole čísel spisů a index. Uprav metodu, aby při indexu mimo pole zachytila výjimku v `catch` a vrátila -1. Platný index přečte hodnotu beze změny. Čísla spisů jsou kladná.", "The bailiff receives an array of case numbers and an index. Change the method so it catches the exception in `catch` and returns -1 when the index is outside the array. A valid index returns the unchanged value. Case numbers are positive."),
        "spis",
        "int spis(int[] spisy, int index) {\n    return spisy[index];\n}",
        "int spis(int[] spisy, int index) {\n    try {\n        return spisy[index];\n    } catch (ArrayIndexOutOfBoundsException chyba) {\n        return -1;\n    }\n}",
        [[[[9, 7], 1], 7], [[[4], 1], -1], [[[], -1], -1], [[[5], 0], 5]],
        ("Zachyť chybu, kterou skutečně vyvolá přístup mimo pole.", "Catch the exception that an out-of-bounds array access actually throws."))

    method(lang, "write",
        "r14_q04",
        "advocate",
        ("Výměra náhrady", "The compensation assessment"),
        ("Advokát dostane v textu částku požadované náhrady. Pro nezáporné celé číslo vrať `platne:` a to číslo. Pro záporné vyhoď připravenou vlastní výjimku `ZapornyNarok`, zachyť ji a vrať `sporne:` a to číslo. Když text číslem není, vrať `necitelne`.", "The advocate receives the claimed compensation as text. For a non-negative integer return `platne:` (valid) and the number. For a negative one throw the ready-made custom `ZapornyNarok` (negative claim) exception, catch it and return `sporne:` (disputed) and the number. If the text is not a number, return `necitelne` (unreadable)."),
        "narok",
        "String narok(String text) {\n    return \"\";\n}\n\nclass ZapornyNarok extends RuntimeException {\n    ZapornyNarok(int castka) {\n        super(String.valueOf(castka));\n    }\n}",
        "String narok(String text) {\n    try {\n        int castka = Integer.parseInt(text);\n        if (castka < 0) {\n            throw new ZapornyNarok(castka);\n        }\n        return \"platne:\" + castka;\n    } catch (ZapornyNarok chyba) {\n        return \"sporne:\" + chyba.getMessage();\n    } catch (NumberFormatException chyba) {\n        return \"necitelne\";\n    }\n}\n\nclass ZapornyNarok extends RuntimeException {\n    ZapornyNarok(int castka) {\n        super(String.valueOf(castka));\n    }\n}",
        [[["12"], "platne:12"], [["-4"], "sporne:-4"], [["?"], "necitelne"], [["0"], "platne:0"]],
        ("Vlastní výjimka si nese spornou částku. Text, který číslem není, vyvolá jinou výjimku.", "The custom exception carries the disputed figure. Text that is not a number raises a different one."))

    method(lang, "write",
        "r14_q05",
        "recorder",
        ("Vrácené desky", "The returned folder"),
        ("Zapisovatel si půjčí desky a číslo v nich smí přečíst až po jejich vrácení. V bloku `try` se zdrojem ulož `cislo` do desek. Metoda `close` ho při vracení zvětší o 1 jako záznam o odevzdání. Vrať číslo z desek po zavření, i když začínáš nulou.", "The recorder borrows a folder and may read its number only after handing it back. In a try-with-resources block, store `cislo` in the folder. When it is returned, `close` increases the number by 1 to record the return. Return the number from the folder after closing, even when you start with zero."),
        "odevzdej",
        "int odevzdej(int cislo) {\n    return 0;\n}\n\nclass Desky implements AutoCloseable {\n    int cislo;\n\n    public void close() {\n        cislo++;\n    }\n}",
        "int odevzdej(int cislo) {\n    Desky desky = new Desky();\n    try (Desky pujcene = desky) {\n        pujcene.cislo = cislo;\n    }\n    return desky.cislo;\n}\n\nclass Desky implements AutoCloseable {\n    int cislo;\n\n    public void close() {\n        cislo++;\n    }\n}",
        [[[6], 7], [[10], 11], [[0], 1]],
        ("Hodnotu přečti, až `close()` dostane příležitost ji změnit.", "Read the value after `close()` has had a chance to change it."))

    method(lang, "write",
        "r14_boss",
        "judge",
        ("Důkazy pod zámkem", "Evidence under lock"),
        ("Soudkyně dostane pole lístků s hmotnostmi. V bloku `try` se zdrojem přičítej nezáporná čísla do váhy truhly. Lístek, který se na číslo převést nedá, jen započítej jako zamítnutý a pokračuj. Při prvním záporném čísle vyhoď `ZapornyDukaz`, započítej jedno zamítnutí a další lístky už nečti. Metoda `close` truhlu zapečetí. Po zavření vrať text `soucet:odmitnuto:zapecetena`, například `8:1:true`, i pro prázdné pole.", "The judge receives an array of weight slips. In try-with-resources, add the non-negative numbers to the chest's weight. Count a slip that cannot be turned into a number as rejected and carry on. At the first negative number throw `ZapornyDukaz` (negative evidence), count one rejection and stop reading. `close` seals the chest. After closing, return `total:rejected:sealed`, for example `8:1:true`, even for an empty array."),
        "dukazy",
        "String dukazy(String[] listky) {\n    return \"\";\n}\n\nclass ZapornyDukaz extends RuntimeException {}\n\nclass Truhla implements AutoCloseable {\n    int vaha;\n    boolean zapecetena;\n\n    public void close() {\n        zapecetena = true;\n    }\n}",
        "String dukazy(String[] listky) {\n    Truhla truhla = new Truhla();\n    int odmitnuto = 0;\n    try (Truhla zapujcena = truhla) {\n        for (String listek : listky) {\n            try {\n                int vaha = Integer.parseInt(listek);\n                if (vaha < 0) {\n                    throw new ZapornyDukaz();\n                }\n                zapujcena.vaha += vaha;\n            } catch (NumberFormatException chyba) {\n                odmitnuto++;\n            }\n        }\n    } catch (ZapornyDukaz chyba) {\n        odmitnuto++;\n    }\n    return truhla.vaha + \":\" + odmitnuto + \":\" + truhla.zapecetena;\n}\n\nclass ZapornyDukaz extends RuntimeException {}\n\nclass Truhla implements AutoCloseable {\n    int vaha;\n    boolean zapecetena;\n\n    public void close() {\n        zapecetena = true;\n    }\n}",
        [[[["5", "?", "3"]], "8:1:true"], [[["2", "-4", "7"]], "2:1:true"], [[[]], "0:0:true"], [[["?", "-1", "9"]], "0:2:true"]],
        ("Umístění obou `catch` bloků určí, jestli čtení pokračuje.", "The location of each `catch` block determines whether reading continues."))

    field(lang, 14,
        ("Chybějící jméno nahraď textem `neznamy`.", "Replace a missing name with `neznamy`."),
        "String jmeno(String text)",
        "return Optional.of(text).orElse(\"neznamy\");",
        "return Optional.ofNullable(text).orElse(\"neznamy\");",
        [[[None], "neznamy"], [["Anna"], "Anna"], [[""], ""]])

    field(lang, 14,
        ("Při dělení nulou vrať -1.", "Return -1 when dividing by zero."),
        "int podil(int a, int b)",
        "return a / b;",
        "try { return a / b; } catch (ArithmeticException chyba) { return -1; }",
        [[[8, 0], -1], [[8, 2], 4], [[0, 3], 0]])

    field(lang, 14,
        ("Je-li text číslo, vrať jeho hodnotu. Nečitelný text dává 0.", "Return the number in the text, or 0 for unreadable text."),
        "int cislo(String text)",
        "return Integer.parseInt(text);",
        "try { return Integer.parseInt(text); } catch (NumberFormatException chyba) { return 0; }",
        [[["?"], 0], [["8"], 8], [["-2"], -2]])

    field(lang, 14,
        ("Vrať délku textu. Když text chybí, vrať 0.", "Return the length of the text. Return 0 if the text is missing."),
        "int delka(String text)",
        "return text.length();",
        "return Optional.ofNullable(text).orElse(\"\").length();",
        [[[None], 0], [["soud"], 4], [[""], 0]])

    field(lang, 14,
        ("Vrať `true`, když jméno existuje (není `null`). I prázdný text existuje.", "Return `true` if the name exists (is not `null`). Empty text exists too."),
        "boolean pritomen(String jmeno)",
        "return Optional.ofNullable(jmeno).isEmpty();",
        "return Optional.ofNullable(jmeno).isPresent();",
        [[["Bela"], True], [[None], False], [[""], True]])
