"""Generate the Python lessons of the field quests in field_quests.json."""
import ast
import json
import re
from collections import defaultdict
from pathlib import Path

from field_bank import bank_lesson

DATA = Path(__file__).resolve().parents[2] / "game" / "data"
COUNTING_LOOP = re.compile(r"for \(int i = (\w+); i (<|<=) (\w+); i(?:\+\+| \+= (\w+))\)")


def convert(source):
    # These exercises share a restricted grammar. Split statements outside parentheses.
    source = source.replace("if (druh == 1) return 1;", "if (druh == 1) { return 1; }")
    source = source.replace("for (int i = 2; i * i <= n; i++)", "for (int i = 2; i < n; i++)")
    source = source.replace("i++) soucet += i;", "i++) { soucet += i; }")
    lines = []
    level = 0
    depth = 0
    start = 0
    for end, char in enumerate(source):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif depth == 0 and char in "{};":
            statement = source[start:end].strip()
            start = end + 1
            if char == "}":
                level -= 1
                continue
            if char == "{":
                if statement.startswith("int "):
                    statement = "def " + statement[4:].replace("int ", "")
                elif statement.startswith("for "):
                    begin, operator, stop, step = COUNTING_LOOP.fullmatch(statement).groups()
                    upper = stop + " + 1" if operator == "<=" else stop
                    args = f"{begin}, {upper}" + (f", {step}" if step else "")
                    statement = f"for i in range({args})"
                elif statement != "else":
                    keyword, expression = statement.split(" (", 1)
                    statement = keyword + " " + expression[:-1]
                statement += ":"
            else:
                statement = statement.removeprefix("int ")
                statement = re.sub(r"(\w+) /= ", r"\1 = \1 / ", statement)
                statement = statement.replace(" / ", " // ")
                if statement.endswith("++"):
                    statement = statement[:-2] + " += 1"
            lines.append("    " * level + statement)
            if char == "{":
                level += 1
    assert level == depth == 0 and not source[start:].strip()
    converted = "\n".join(lines) + "\n"
    ast.parse(converted)
    return converted


def main():
    quests = json.loads((DATA / "field_quests.json").read_text(encoding="utf-8"))
    variants = {}
    used = defaultdict(set)
    for quest in quests:
        lesson = quest.get("lesson")
        if not lesson:
            continue
        # Úlohy C++ patří k látce oblasti a Python je zatím neumí převzít, proto zůstává u cvičení z banky.
        # Zkoušky (trial) jsou v obou jazycích stejné.
        if quest["action"] != "trial":
            region, contact, step = (int(part) for part in quest["id"].split("_")[1:])
            lesson = bank_lesson(region, contact - 1, step - 1, used[region])
        concepts = quest["concepts"]
        if quest["action"] != "trial":
            concepts = ["expressions", "return"] + {1: [], 2: ["conditions"], 3: ["conditions", "loops"]}[lesson["phase"]]
        variants[quest["id"]] = {
            "concepts": concepts,
            "code_language": "python",
            "entry": lesson["entry"],
            "phase": lesson["phase"],
            "desc_cs": lesson["desc_cs"],
            "desc_en": lesson["desc_en"],
            "template": convert(lesson["template"]),
            "solution": convert(lesson["solution"]),
            "tests": lesson["tests"],
        }
    (DATA / "python_field_lessons.json").write_text(
        json.dumps(variants, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
