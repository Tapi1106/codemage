"""Zápis krátkých metod, společný pro úkoly prvního dějství."""
from re import search

from kit import hide, show


def method(signature, body):
    indented = "\n".join("    " + line if line else "" for line in body.splitlines())
    return f"{signature} {{\n{indented}\n}}\n"


def entry_of(signature):
    return search(r"(\w+)\(", signature)[1]


def cases(visible, hidden):
    return [show(*case) for case in visible] + [hide(*case) for case in hidden]


def exercise(add, quest, giver, title, story, signature, starter, solution, visible, hidden,
             hint, *, prefix="", **details):
    add(quest, giver, title, story, entry=entry_of(signature),
        starter=prefix + method(signature, starter), solution=prefix + method(signature, solution),
        tests=cases(visible, hidden), hints=[hint], **details)


def field(lang, region, text, signature, starter, solution, visible, hidden, *, prefix=""):
    lang.field(region, text, entry=entry_of(signature), starter=prefix + method(signature, starter),
               solution=prefix + method(signature, solution), tests=cases(visible, hidden))


def demo(lang, quest, giver, title, story, body, output, *, prefix=""):
    lang.demo(quest, giver, title, story, prefix + method("void main()", body), expected_output=output)


def predict(lang, quest, giver, title, story, body, output, hint, *, prefix=""):
    lang.predict(quest, giver, title, story, prefix + method("void main()", body), output, hints=[hint])


def hack(lang, quest, giver, title, story, entry, starter, old, new, hint):
    assert starter.count(old + " // [EDIT]") == 1
    lang.hack(quest, giver, title, story, entry, starter,
              starter.replace(old + " // [EDIT]", new + " // [EDIT]"), hints=[hint])
