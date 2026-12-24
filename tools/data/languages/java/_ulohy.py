"""Společný zápis zkoušek metod a krátkých polních úloh druhého dějství."""
from kit import code, hide, show


def cases(examples):
    return [show(args, result) if i < 2 else hide(args, result)
            for i, (args, result) in enumerate(examples)]


def method(lang, kind, quest_id, giver, title, story, entry, starter, solution, examples, hint):
    getattr(lang, kind)(quest_id, giver, title, story, entry, code(starter), code(solution),
                        cases(examples), hints=[hint])


def field(lang, region, text, signature, wrong, fixed, examples):
    entry = signature.split("(", 1)[0].split()[-1]
    starter = f"{signature} {{\n    {wrong}\n}}\n"
    solution = f"{signature} {{\n    {fixed}\n}}\n"
    lang.field(region, text, entry, starter, solution, cases(examples))
