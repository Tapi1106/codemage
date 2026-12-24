"""SQL: rozbité věci ve vesnici a dílna golema (entry jsou v game/data/tutorial).

Testy lekcí v game/data/tutorial posílají hodnoty jako argumenty a čekají holou hodnotu. SQL čte vstup z tabulky
vstup a vrací řádky, proto si každá oprava nese vlastní testy a k nim i nápovědy a název, pokud původní mluví o C++.
"""
from kit import code, pair


def fill(s):
    def repair(entry, params, cases, template, solution, story, hints, title=None):
        s.repair(entry, template, solution, story)
        tests = []
        for values, expect, visible in cases:
            tables = {"vstup": {"columns": params, "rows": [values]}} if params else {}
            tests.append({"args": values, "tables": tables, "expect": [[expect]], "visible": visible,
                          **({} if visible else {"category": "hranice"})})
        s.repairs[entry].update(tests=tests, hints=[pair(h) for h in hints], **({"title": pair(title)} if title else {}))

    repair("uderu", ["hodina"], [([3], 3, True), ([12], 12, True), ([1], 1, False)],
        code("""
            SELECT COUNT(hodina)
            FROM vstup;
        """),
        code("""
            SELECT hodina
            FROM vstup;
        """),
        ("Zvon udeří vždycky jen jednou, bez ohledu na to, kolik je hodin. V tabulce vstup je ve sloupci hodina čas. Oprav dotaz, ať vyjde počet úderů.",
         "The bell only ever strikes once, whatever the time. The column hodina of the table vstup holds the hour. Fix the query so the number of strikes comes out."),
        [("Kolik řádků má tabulka vstup?", "How many rows does the table vstup have?"),
         ("COUNT počítá řádky, ne hodnotu, která v nich je.", "COUNT counts rows, not the value inside them."),
         ("Zkus vybrat přímo sloupec hodina.", "Try selecting the column hodina directly.")],
        title=("Porouchaný zvon · Jediný úder", "Broken bell · A single strike"))

    repair("prkna", ["delka"], [([5], 5, True), ([8], 8, True), ([1], 1, False)],
        code("""
            SELECT delka - 1
            FROM vstup;
        """),
        code("""
            SELECT delka
            FROM vstup;
        """),
        ("Mostu pořád chybí poslední prkno. Sloupec delka v tabulce vstup říká, kolik prken most potřebuje. Oprav dotaz.",
         "The bridge is still one plank short. The column delka of the table vstup says how many planks the bridge needs. Fix the query."),
        [("Porovnej, co dotaz vrátí pro délku 5.", "Compare what the query returns for a length of 5."),
         ("Od správného počtu se tu zbytečně něco odečítá.", "Something is needlessly taken away from the right count."),
         ("Zkus smazat - 1.", "Try removing - 1.")],
        title=("Porouchaný most · O prkno míň", "Broken bridge · One plank short"))

    repair("utocit", ["pritel", "hp"], [([False, 10], 1, True), ([True, 10], 0, True), ([False, 0], 0, False)],
        code("""
            SELECT pritel AND hp > 0
            FROM vstup;
        """),
        code("""
            SELECT NOT pritel AND hp > 0
            FROM vstup;
        """),
        ("Golem jiskří po přátelích a vlky nechá být. Tabulka vstup má sloupce pritel (1 ano, 0 ne) a hp. Útočit má (1) jen na cíl, který není přítel a ještě žije. Jinak má vyjít 0.",
         "The golem zaps friends and leaves wolves alone. The table vstup has the columns pritel (friend, 1 yes, 0 no) and hp. It should attack (1) only a target that is not a friend and is still alive, otherwise 0."),
        [("Golem teď útočí právě na ty, na které nemá.", "Right now the golem attacks exactly the wrong targets."),
         ("Podmínku o příteli je potřeba obrátit.", "The condition about the friend needs to be turned around."),
         ("Zkus NOT pritel AND hp > 0.", "Try NOT pritel AND hp > 0.")])

    repair("kroky", [], [([], 10, True)],
        code("""
            SELECT 3;
        """),
        code("""
            SELECT 10;
        """),
        ("Adin golem má ujít 10 kroků, ale pořád udělá jen tři. Oprav číslo, které dotaz vrací.",
         "Ada's golem should take 10 steps but keeps taking three. Fix the number the query returns."),
        [("Podívej se, co stojí za SELECT.", "Look at what follows SELECT."),
         ("Golem udělá tolik kroků, kolik číslo dotaz vrátí.", "The golem takes as many steps as the number the query returns."),
         ("Řádek může vypadat takhle: SELECT 10;", "The line can look like this: SELECT 10;")])

    repair("stit", ["hp"], [([8], 1, True), ([30], 0, True), ([29], 1, False)],
        code("""
            SELECT hp < 0
            FROM vstup;
        """),
        code("""
            SELECT hp < 30
            FROM vstup;
        """),
        ("Při méně než 30 hp má golem zapnout štít (1), od 30 výš má střílet (0). Sloupec hp je v tabulce vstup. Oprav hranici.",
         "Below 30 hp the golem raises its shield (1), from 30 up it shoots (0). The column hp is in the table vstup. Fix the threshold."),
        [("Začni u porovnání hp < 0.", "Start with the comparison hp < 0."),
         ("Znak < znamená méně než, samotná hranice se nepočítá.", "The < sign means strictly below, the threshold itself is excluded."),
         ("Zkus hp < 30.", "Try hp < 30.")])

    repair("reaguj", ["hp", "mana"], [([8, 6], 1, True), ([30, 6], 2, True), ([5, 5], 0, True), ([100, 8], 2, False), ([100, 1], 0, False)],
        code("""
            SELECT 0
            FROM vstup;
        """),
        code("""
            SELECT CASE
                       WHEN mana < 6 THEN 0
                       WHEN hp < 30 THEN 1
                       ELSE 2
                   END
            FROM vstup;
        """),
        ("Napiš golemovi rozhodování. S manou pod 6 čeká (0). Jinak se při hp pod 30 kryje (1) a od 30 hp výš střílí (2). Sloupce hp a mana jsou v tabulce vstup. Mezi více možnostmi vybírá CASE WHEN podmínka THEN hodnota ELSE jiná END.",
         "Write the golem's decisions. With less than 6 mana it waits (0). Otherwise below 30 hp it takes cover (1) and from 30 it shoots (2). The columns hp and mana are in the table vstup. CASE WHEN condition THEN value ELSE other END picks among several options."),
        [("Začni pravidlem, které platí, i když má golem dost hp.", "Start with the rule that applies even when the golem has enough hp."),
         ("CASE skončí u první pravdivé větve, na pořadí proto záleží.", "CASE stops at the first true branch, so the order matters."),
         ("První větev může být WHEN mana < 6 THEN 0.", "The first branch could be WHEN mana < 6 THEN 0.")])
