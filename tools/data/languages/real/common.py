"""Společné tvary (úloha a test), porovnání hodnot a čtení hlaviček funkcí pro C, C# a Javu.

Adaptér jazyka má run(jobs) -> (results, warnings): results[(číslo úlohy, číslo testu)] je
{"status": ok|compile|error|timeout|crash|skipped, "value", "stdout", "error"}, warnings je text ke každé úloze.
"error" znamená výjimku nebo assert, "crash" pád procesu.
"""
import math
import re
from dataclasses import dataclass, field

RUN_SECONDS = 3


class Unavailable(Exception):
    """Chybí překladač, Docker nebo obraz."""


@dataclass
class Case:
    label: str
    expect: tuple            # (druh, očekávání): value, args, stdout, stdout_trim, example, fails, ran
    args: list = field(default_factory=list)
    stdin: str = ""
    tables: dict = field(default_factory=dict)
    check: str = ""
    partial: bool = False
    ordered: bool = True


@dataclass
class Job:
    id: str
    source: str              # ze kterého souboru řešení je
    code: str
    kind: str                # call, program, compile
    entry: str = "main"
    cases: list = field(default_factory=list)


def same(expected, actual, any_order=False):
    """Stejné jako Quests.same_value: celé a desetinné číslo se rovnají, bool číslem není."""
    numbers = (int, float)
    if isinstance(expected, bool) or isinstance(actual, bool):
        return type(expected) is type(actual) and expected == actual
    if isinstance(expected, numbers) and isinstance(actual, numbers):
        return math.isclose(expected, actual, rel_tol=1e-5, abs_tol=1e-5)
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            return False
        rest = list(actual)
        for i, item in enumerate(expected):
            if not any_order:
                if not same(item, rest[i]):
                    return False
                continue
            at = next((n for n, row in enumerate(rest) if same(item, row)), None)
            if at is None:
                return False
            rest.pop(at)
        return True
    if isinstance(expected, dict):
        return isinstance(actual, dict) and expected.keys() == actual.keys() and all(same(v, actual[k]) for k, v in expected.items())
    return type(expected) is type(actual) and expected == actual


def short(value):
    text = repr(value)
    return text if len(text) <= 300 else text[:300] + "…"


def check(case, result):
    """Prázdný text = test prošel, jinak popis neshody."""
    kind, expected = case.expect
    status = result["status"]
    given = ""
    if case.tables:
        given = "tabulky %s, " % short(case.tables)
    elif case.stdin:
        given = "vstup %s, " % short(case.stdin)
    elif case.args:
        given = "vstup %s, " % short(case.args)
    if status == "compile":
        return "nejde přeložit:\n" + indent(result["error"])
    if kind == "fails" and expected:
        if status == "error":
            return ""
        return "%sčekána chyba assertu nebo výjimka, %s" % (given, "běh prošel" if status == "ok" else describe(result))
    if status != "ok":
        wanted = "" if kind in ("ran", "fails") else "čekáno %s, " % short(expected)
        return given + wanted + describe(result)
    if kind in ("ran", "fails"):
        return ""
    if kind in ("value", "args"):
        actual = result.get("value")
        if case.partial and isinstance(expected, dict) and isinstance(actual, dict):
            actual = {key: actual.get(key) for key in expected}
        passed = same(expected, actual, not case.ordered)
    elif kind == "example":
        actual = result.get("stdout", "").strip()
        if not actual and result.get("value") is not None:
            actual = str(result["value"])
        passed = actual == expected.strip()
    else:
        actual = result.get("stdout", "")
        passed = actual == expected if kind == "stdout" else actual.rstrip("\r\n") == expected.rstrip("\r\n")
    return "" if passed else "%sčekáno %s, vyšlo %s" % (given, short(expected), short(actual))


def describe(result):
    names = {"error": "chyba běhu", "timeout": "časový limit (nekonečná smyčka?)", "crash": "pád programu",
             "skipped": "přeskočeno po časovém limitu nebo pádu"}
    return names[result["status"]] + (": " + result["error"] if result.get("error") else "")


def indent(text):
    return "\n".join("    " + line for line in text.strip().split("\n")[:12])


# ---------------------------------------------------------------- hlavičky funkcí (C, C#, Java)

COMMENT_OR_TEXT = re.compile(r'''//[^\n]*|/\*[\s\S]*?\*/|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*\'''')
MODIFIERS = {"static", "public", "private", "protected", "internal", "final", "async", "virtual", "override", "unsafe",
             "inline", "extern", "sealed", "abstract", "synchronized"}
PARAMETER_MODIFIERS = re.compile(r"^(?:(?:ref|out|in|params|this|final|scoped|readonly)\s+)+")


def blank(code):
    """Komentáře a texty nahradí mezerami stejné délky, aby v nich nic nematlo hledání."""
    return COMMENT_OR_TEXT.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), code)


def split_commas(text):
    parts, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        depth += ch in "<([{"
        depth -= ch in ">)]}"
        if ch == "," and depth == 0:
            parts.append(text[start:i])
            start = i + 1
    parts.append(text[start:])
    return [p.strip() for p in parts if p.strip()]


def closing(text, start):
    """Pozice závorky, která zavírá závorku na start."""
    depth = 0
    for i in range(start, len(text)):
        depth += text[i] in "([{"
        depth -= text[i] in ")]}"
        if depth == 0:
            return i
    return len(text) - 1


def signature(code, entry):
    """(návratový typ, [(modifikátory, typ, jméno, přípona pole)]) funkce entry, nebo None."""
    text = blank(code)
    text = re.sub(r"^[ \t]*#[^\n]*", "", text, flags=re.M)
    for match in re.finditer(r"\b%s\s*(?:<[^<>()]*>)?\s*\(" % re.escape(entry), text):
        before = re.split(r"[;{}]", text[:match.start()])[-1].strip()
        words = [w for w in before.split() if w not in MODIFIERS]
        result = " ".join(words)
        if not result or re.search(r"[=().!+\-/]|\b(?:return|new|else|await|throw)\b", result):
            continue
        end = closing(text, match.end() - 1)
        if not re.match(r"\s*(?:throws[\w\s,.]+)?(?:\{|=>)", text[end + 1:]):
            continue
        params = []
        for part in split_commas(text[match.end():end]):
            if part == "void":
                continue
            part = part.split("=")[0].strip()
            modifiers = PARAMETER_MODIFIERS.match(part)
            modifiers = modifiers[0].strip() if modifiers else ""
            found = re.match(r"^(.*?)(\b\w+)\s*((?:\[[^\]]*\]\s*)*)$", part[len(modifiers):].strip(), re.S)
            params.append((modifiers, found[1].strip(), found[2], found[3].replace(" ", "")))
        return result, params
    return None
