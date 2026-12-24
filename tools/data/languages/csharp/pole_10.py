"""Krátké úlohy brány pro práci se vstupem."""
from kit import hide, show


def fill(lang):
    lang.field(10, ("Z řádku ve tvaru jméno:počet vrať počet jako celé číslo.",
                    "Return the count as an integer from a line in name:count format."),
        "Pocet", "int Pocet(string radek) {\n    return int.Parse(radek.Split(':')[0]);\n}",
        "int Pocet(string radek) {\n    return int.Parse(radek.Split(':')[1]);\n}",
        [show(["jantar:12"], 12), show(["sul:4"], 4), hide(["med:0"], 0)])
    lang.field(10, ("Vrať počet čárek v záznamu. Prázdný řádek nemá žádnou.",
                    "Count the commas in the entry. An empty line has none."),
        "Carky", "int Carky(string radek) {\n    return radek.Split(',').Length;\n}",
        "int Carky(string radek) {\n    return radek.Split(',').Length - 1;\n}",
        [show(["a,b,c"], 2), show(["a,b"], 1), hide([""], 0)])
    lang.field(10, ("Z dvojice celých čísel oddělených lomítkem vrať první minus druhé.",
                    "Subtract the second integer from the first. A slash separates them."),
        "Rozdil", "int Rozdil(string radek) {\n    var cisla = radek.Split('/');\n    return int.Parse(cisla[1]) - int.Parse(cisla[0]);\n}",
        "int Rozdil(string radek) {\n    var cisla = radek.Split('/');\n    return int.Parse(cisla[0]) - int.Parse(cisla[1]);\n}",
        [show(["8/3"], 5), show(["2/9"], -7), hide(["0/0"], 0)])
    lang.field(10, ("Zbav štítek mezer na okrajích a vrať počet zbývajících znaků.",
                    "Trim the spaces from the ends of the label and return its remaining length."),
        "Delka", "int Delka(string stitek) {\n    return stitek.Length;\n}",
        "int Delka(string stitek) {\n    return stitek.Trim().Length;\n}",
        [show(["  A7 "], 2), show([" B X"], 3), hide(["   "], 0)])
    lang.field(10, ("Přečti celé číslo z textu a vrať štítek ve tvaru #7. Úvodní nuly vynech.",
                    "Read the integer from the text and return a label like #7. Drop leading zeroes."),
        "Stitek", 'string Stitek(string text) {\n    return $"#{text}";\n}',
        'string Stitek(string text) {\n    return $"#{int.Parse(text)}";\n}',
        [show(["007"], "#7"), show(["12"], "#12"), hide(["000"], "#0")])
