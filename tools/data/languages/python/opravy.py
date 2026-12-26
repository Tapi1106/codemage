"""Python: rozbité věci ve vesnici a dílna golema. Vstupy a testy jsou v game/data/tutorial."""
from kit import code


def fill(p):
    p.repair("uderu", code("""
        def uderu(hodina):
            pocet = 0
            while True:
                pocet += 1
            return pocet
    """), code("""
        def uderu(hodina):
            pocet = 0
            while pocet < hodina:
                pocet += 1
            return pocet
    """),
        ("Zvon se zasekl. Oprav while, aby počet úderů odpovídal hodině.",
         "The bell is stuck. Fix while so the number of rings matches the hour."))

    p.repair("prkna", code("""
        def prkna(delka):
            polozeno = 0
            for i in range(1, delka):
                polozeno += 1
            return polozeno
    """), code("""
        def prkna(delka):
            polozeno = 0
            for i in range(1, delka + 1):
                polozeno += 1
            return polozeno
    """),
        ("Mostu chybí poslední prkno. Oprav horní mez range.",
         "The last plank is missing. Fix the upper bound of range."))

    p.repair("utocit", code("""
        def utocit(pritel, hp):
            return pritel
    """), code("""
        def utocit(pritel, hp):
            return not pritel and hp > 0
    """),
        ("Golem má útočit na ne-přítele, který má kladné zdraví. Použij and a not.",
         "The golem should attack a non-friend with positive health. Use and and not."))

    p.repair("kroky", code("""
        def kroky():
            return 3
    """), code("""
        def kroky():
            return 10
    """),
        ("Nastav počet kroků na 10.",
         "Set the step count to 10."))

    p.repair("stit", code("""
        def stit(hp):
            return hp < 0
    """), code("""
        def stit(hp):
            return hp < 30
    """),
        ("Zapni štít, pokud zdraví klesne pod 30.",
         "Enable the shield when health falls below 30."))

    p.repair("reaguj", code("""
        def reaguj(hp, mana):
            return 0
    """), code("""
        def reaguj(hp, mana):
            if mana < 6:
                return 0
            if hp < 30:
                return 1
            return 2
    """),
        ("Při maně pod 6 vrať 0. Jinak při zdraví pod 30 vrať 1, při vyšším zdraví 2.",
         "Return 0 below 6 mana. Otherwise return 1 below 30 health, or 2 at higher health."))
