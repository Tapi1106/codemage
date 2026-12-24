"""C: rozbité věci ve vesnici a dílna golema (entry a testy jsou v game/data/tutorial)."""
from kit import code


def fill(c):
    c.repair("uderu",
        code("""
            int uderu(int hodina) {
                int pocet = 0;
                while (1) {
                    pocet++;
                }
                return pocet;
            }
        """),
        code("""
            int uderu(int hodina) {
                int pocet = 0;
                while (pocet < hodina) {
                    pocet++;
                }
                return pocet;
            }
        """),
        ("Zvon se zasekl a bije bez konce. Jednička v podmínce while znamená pravdu. Uprav ji, aby udeřil tolikrát, kolik je hodin.",
         "The bell is stuck and rings for ever. A one in the while condition means true. Change it so it strikes as many times as the hour."))
    c.repair("prkna",
        code("""
            int prkna(int delka) {
                int polozeno = 0;
                for (int i = 1; i < delka; i++) {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        code("""
            int prkna(int delka) {
                int polozeno = 0;
                for (int i = 0; i < delka; i++) {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        ("Mostu chybí poslední prkno. Spočítej, kolikrát cyklus proběhne, a oprav meze.",
         "The bridge is one plank short. Count how many times the loop runs and fix its bounds."))
    c.repair("utocit",
        code("""
            #include <stdbool.h>

            bool utocit(bool pritel, int hp) {
                if (pritel) {
                    return true;
                }
                return false;
            }
        """),
        code("""
            #include <stdbool.h>

            bool utocit(bool pritel, int hp) {
                return !pritel && hp > 0;
            }
        """),
        ("Golem útočí na přátele a vlky nechává být. Má útočit jen na živého nepřítele se zdravím nad nulou. Na přátele a tvory se zdravím nula či méně útočit nemá.",
         "The golem attacks friends and ignores wolves. It should only attack living enemies with health above zero. Friends and creatures with zero health or less are safe."))
    c.repair("kroky",
        code("""
            int kroky(void) {
                return 3;
            }
        """),
        code("""
            int kroky(void) {
                return 10;
            }
        """),
        ("Golem má udělat 10 kroků, ale dělá jen tři. Oprav číslo, které funkce vrací.",
         "The golem should take 10 steps but takes only three. Fix the number the function returns."))
    c.repair("stit",
        code("""
            #include <stdbool.h>

            bool stit(int hp) {
                if (hp < 0) {
                    return true;
                }
                return false;
            }
        """),
        code("""
            #include <stdbool.h>

            bool stit(int hp) {
                if (hp < 30) {
                    return true;
                }
                return false;
            }
        """),
        ("Golem má zvednout štít jen se zdravím pod 30. Oprav hranici v podmínce.",
         "The golem should raise its shield only when its health is below 30. Fix the threshold in the condition."))
    c.repair("reaguj",
        code("""
            int reaguj(int hp, int mana) {
                // sem napiš pravidla golema
                return 0;
            }
        """),
        code("""
            int reaguj(int hp, int mana) {
                if (mana < 6) {
                    return 0;
                }
                if (hp < 30) {
                    return 1;
                }
                return 2;
            }
        """),
        ("Napiš pravidla golema. S manou pod 6 čeká a vrátí 0. Pokud má dost many, se zdravím pod 30 se kryje (1) a se zdravím 30 nebo vyšším střílí (2).",
         "Write the golem's rules. With mana below 6 it waits and returns 0. If it has enough mana, it shields below 30 health (1) and shoots at 30 health or above (2)."))
