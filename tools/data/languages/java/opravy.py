"""Rozbité věci ve vsi a tři opravy Adina golema."""
from java._pisarna import method


def fill(lang):
    lang.repair("uderu",
                method("int uderu(int hodina)", "int pocet = 0;\nwhile (pocet <= hodina) {\n    pocet++;\n}\nreturn pocet;"),
                method("int uderu(int hodina)", "int pocet = 0;\nwhile (pocet < hodina) {\n    pocet++;\n}\nreturn pocet;"),
                ("Trhovci poznají hodinu podle počtu úderů zvonu, ale ten vždy odbije o jeden navíc. Oprav podmínku, aby po `hodina` úderech utichl. V nula hodin neudeří ani jednou.",
                 "The traders tell the hour by counting the bell, but it always strikes once too many. Fix the condition so it falls silent after `hodina` strikes. At hour zero it stays silent."))

    lang.repair("prkna",
                method("int prkna(int delka)", "int polozeno = 0;\nfor (int i = 1; i < delka; i++) {\n    polozeno++;\n}\nreturn polozeno;"),
                method("int prkna(int delka)", "int polozeno = 0;\nfor (int i = 1; i <= delka; i++) {\n    polozeno++;\n}\nreturn polozeno;"),
                ("Prkna se na most kladou po jednom od první pozice, ale na posledním místě zůstává díra. Vrať celkový počet položených prken. Musí odpovídat délce mostu, a to i pro nulovou délku.",
                 "Boards are laid on the bridge one by one from position one, but a gap is left at the last position. Return the number of boards laid. It must equal the bridge length, including zero."))

    lang.repair("utocit",
                method("boolean utocit(boolean pritel, int hp)", "return pritel && hp > 0;"),
                method("boolean utocit(boolean pritel, int hp)", "return !pritel && hp > 0;"),
                ("Strážný golem si popletl, co znamená značka přítele. Útočit smí jen na nepřítele s více než 0 HP. Vrať `false` pro přítele i pro nepřítele bez HP.",
                 "The guard golem has reversed the meaning of its friend mark. It may attack only a foe with more than 0 HP. Return `false` for a friend or a foe with no HP."))

    lang.repair("kroky",
                method("int kroky()", "int vychozi = 3;\nreturn vychozi;"),
                method("int kroky()", "int vychozi = 10;\nreturn vychozi;"),
                ("Ada měří zkušební příkop. Golem se přes něj dostane přesně deseti kroky. Uprav počáteční hodnotu, aby metoda vracela 10.",
                 "Ada measures the practice ditch. The golem crosses it in exactly ten steps. Change the initial value so the method returns 10."))

    lang.repair("stit",
                method("boolean stit(int hp)", "if (hp < 0) { return true; }\nreturn false;"),
                method("boolean stit(int hp)", "if (hp < 30) { return true; }\nreturn false;"),
                ("Ada viděla, že se golem ani při 29 HP nekryl. Uprav hranici, aby zvedl štít pod 30 HP. Od 30 HP výš má dál střílet, tedy vrátit `false`.",
                 "Ada saw the golem fail to shield at 29 HP. Set the threshold so it raises the shield below 30 HP. At 30 HP or more it keeps shooting, returning `false`."))

    lang.repair("reaguj",
                method("int reaguj(int hp, int mana)", "// Zkontroluj manu a teprve potom HP.\nreturn 0;"),
                method("int reaguj(int hp, int mana)", "if (mana < 6) { return 0; }\nif (hp < 30) { return 1; }\nreturn 2;"),
                ("Ada sepsala rozkazy pro golema. Má-li méně než 6 many, vrátí 0 a čeká. Jinak při méně než 30 HP vrátí 1 a kryje se. Od 30 HP vrátí 2 a střílí.",
                 "Ada wrote orders for the golem. Below 6 mana it returns 0 and waits. Otherwise, below 30 HP it returns 1 and shields. At 30 HP or more it returns 2 and shoots."))
