"""C#: rozbité věci ve vesnici a dílna golema. Testy a nápovědy zůstávají z původních zadání."""
from kit import code


def fill(cs):
    cs.repair("uderu",
        code("""
            int Uderu(int hodina)
            {
                int pocet = 0;
                while (true)
                {
                    pocet++;
                }
                return pocet;
            }
        """),
        code("""
            int Uderu(int hodina)
            {
                int pocet = 0;
                while (pocet < hodina)
                {
                    pocet++;
                }
                return pocet;
            }
        """),
        ("Zvon na tržišti bije bez konce. Oprav podmínku cyklu while, ať udeří právě tolikrát, kolik je hodin, a vrátí počet úderů.",
         "The market bell rings without end. Fix the while condition so it strikes exactly as many times as the hour and returns the number of strikes."))

    cs.repair("prkna",
        code("""
            int Prkna(int delka)
            {
                int polozeno = 0;
                for (int i = 1; i < delka; i++)
                {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        code("""
            int Prkna(int delka)
            {
                int polozeno = 0;
                for (int i = 1; i <= delka; i++)
                {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        ("Kouzelný most pokládá prkna cyklem for, ale poslední pořád chybí. Funkce má vrátit tolik prken, kolik je délka.",
         "The magic bridge lays planks with a for loop, but the last one is always missing. The function should return as many planks as the length."))

    cs.repair("utocit",
        code("""
            bool Utocit(bool pritel, int hp)
            {
                return pritel;
            }
        """),
        code("""
            bool Utocit(bool pritel, int hp)
            {
                return !pritel && hp > 0;
            }
        """),
        ("Golem si plete přátele s nepřáteli. Ať útočí jen na cíl, který není přítel a má hp větší než nula.",
         "The golem mixes up friends and foes. It should attack only a target that is not a friend and has hp above zero."))

    cs.repair("kroky",
        code("""
            int Kroky()
            {
                return 3;
            }
        """),
        code("""
            int Kroky()
            {
                return 10;
            }
        """),
        ("Adin golem má ujít 10 kroků, ale ujde jen tři. Oprav číslo, které metoda vrací.",
         "Ada's golem should take 10 steps but only takes three. Fix the number the method returns."))

    cs.repair("stit",
        code("""
            bool Stit(int hp)
            {
                if (hp < 0)
                {
                    return true;
                }
                return false;
            }
        """),
        code("""
            bool Stit(int hp)
            {
                if (hp < 30)
                {
                    return true;
                }
                return false;
            }
        """),
        ("Při méně než 30 HP má golem zvednout štít, jinak střílí. Oprav hranici v podmínce.",
         "Below 30 HP the golem must raise its shield, otherwise it shoots. Fix the limit in the condition."))

    cs.repair("reaguj",
        code("""
            int Reaguj(int hp, int mana)
            {
                // sem napiš pravidla golema
                return 0;
            }
        """),
        code("""
            int Reaguj(int hp, int mana)
            {
                if (mana < 6)
                {
                    return 0;
                }
                if (hp < 30)
                {
                    return 1;
                }
                return 2;
            }
        """),
        ("Napiš metodu Reaguj. Když má golem méně než 6 many, čeká a metoda vrátí 0. Jinak se při HP pod 30 kryje (vrať 1) a od 30 HP střílí (vrať 2).",
         "Write the Reaguj method. With less than 6 mana the golem waits and returns 0. Otherwise it shields below 30 HP (return 1) and shoots from 30 HP up (return 2)."))
