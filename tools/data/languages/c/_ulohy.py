"""Krátké funkce a hraniční zkoušky pro druhé dějství."""
from textwrap import dedent, indent

from kit import hide, show


def funkce(podpis, telo, uvod=""):
    return uvod + podpis + " {\n" + indent(dedent(telo).strip(), "    ") + "\n}\n"


def pripady(*rows):
    return [show(*row) if i < 2 else hide(*row) for i, row in enumerate(rows)]


def pole(c, oblast, popis, podpis, chyba, oprava, tests, uvod=""):
    entry = podpis.split("(")[0].split()[-1].lstrip("*")
    c.field(oblast, popis, entry, funkce(podpis, chyba, uvod),
            funkce(podpis, oprava, uvod), tests)
