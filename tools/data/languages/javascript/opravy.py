"""JavaScript: rozbité věci ve vesnici a dílna golema. Vstupy a testy jsou v game/data/tutorial."""
from kit import code


def fill(js):
    js.repair("uderu",
        code("""
            function uderu(hodina) {
                let pocet = 0;
                while (true) {
                    pocet++;
                }
                return pocet;
            }
        """),
        code("""
            function uderu(hodina) {
                let pocet = 0;
                while (pocet < hodina) {
                    pocet++;
                }
                return pocet;
            }
        """),
        ("Zvon bije bez konce, protože podmínka while (true) nikdy neselže. Uprav ji, ať udeří tolikrát, kolik je hodin.",
         "The bell rings without end because while (true) never fails. Change the condition so it strikes as many times as the hour."))

    js.repair("prkna",
        code("""
            function prkna(delka) {
                let polozeno = 0;
                for (let i = 1; i < delka; i++) {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        code("""
            function prkna(delka) {
                let polozeno = 0;
                for (let i = 1; i <= delka; i++) {
                    polozeno++;
                }
                return polozeno;
            }
        """),
        ("Mostu pořád chybí poslední prkno. Oprav podmínku cyklu, ať položí přesně delka prken.",
         "The bridge always misses its last plank. Fix the loop condition so it lays exactly delka planks."))

    js.repair("utocit",
        code("""
            function utocit(pritel, hp) {
                return pritel;
            }
        """),
        code("""
            function utocit(pritel, hp) {
                return !pritel && hp > 0;
            }
        """),
        ("Golem má útočit jen na toho, kdo není přítel a ještě žije. Teď útočí na přátele a zdraví vůbec nekontroluje.",
         "The golem must attack only someone who is not a friend and is still alive. At present it attacks friends and never checks their health."))

    js.repair("kroky",
        code("""
            function kroky() {
                return 3;
            }
        """),
        code("""
            function kroky() {
                return 10;
            }
        """),
        ("Golem má vykročit o 10 kroků, ale funkce vrací 3. Oprav číslo za return.",
         "The golem should take 10 steps, but the function returns 3. Fix the number after return."))

    js.repair("stit",
        code("""
            function stit(hp) {
                return hp < 0;
            }
        """),
        code("""
            function stit(hp) {
                return hp < 30;
            }
        """),
        ("Štít se má zapnout, když zdraví klesne pod 30. Teď se nezapne, dokud golem žije.",
         "The shield should switch on when health drops below 30. At the moment it never does while the golem is alive."))

    js.repair("reaguj",
        code("""
            function reaguj(hp, mana) {
                // napiš pravidla
                return 0;
            }
        """),
        code("""
            function reaguj(hp, mana) {
                if (mana < 6) {
                    return 0;
                }
                if (hp < 30) {
                    return 1;
                }
                return 2;
            }
        """),
        ("Napiš golemovi pravidla. Pod 6 many čeká (0). S dostatkem many se při zdraví pod 30 kryje (1) a od 30 výš střílí (2).",
         "Write the golem its rules. Below 6 mana it waits (0). With enough mana, it shields below 30 health (1) and shoots at 30 health or more (2)."))
