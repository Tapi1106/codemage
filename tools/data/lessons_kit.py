"""Tvar minilekce C++ (D-155): L = živý příklad pro cpplite, P = program pro skutečný kompilátor."""
from __future__ import annotations


def t(cs: str, en: str) -> dict:
    return {"cs": cs, "en": en}


def _lesson(text, example, question, options, correct, why, tip, mistake) -> dict:
    return {"text": text, "example": example,
            "question": {"q": question, "options": options, "correct": correct, "why": why},
            "tip": tip, "mistake": mistake}


def L(text, code, entry, start, note, question, options, correct, why, tip, mistake, stdin="") -> dict:
    """{v} v kódu (nebo ve vstupu programu stdin) je číslo, které hráč mění."""
    example = {"code": code, "entry": entry, "start": start, "note": note}
    if stdin:
        example["stdin"] = stdin
    return _lesson(text, example, question, options, correct, why, tip, mistake)


def P(text, code, output, note, question, options, correct, why, tip, mistake, stdin="", bundled=()) -> dict:
    """Program 2. dějství se jen zobrazí i s výstupem. Že sedí, hlídá test_teaching.gd skutečným kompilátorem.
    Víc souborů odděluje řádek CompilerBackend.FILE_MARK, bundled jsou přibalené soubory (doctest.h)."""
    example = {"code": code, "output": output, "note": note}
    if stdin:
        example["stdin"] = stdin
    if bundled:
        example["bundled"] = list(bundled)
    return _lesson(text, example, question, options, correct, why, tip, mistake)
