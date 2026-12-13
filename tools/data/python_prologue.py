"""Build the Python onboarding variant from the shared physical tutorial."""
import copy
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2] / "game/data/tutorial"
HEADER = "def cast(me, world):"


def cast(source):
    source = source.replace("void cast(Mage& me, World& world) {", HEADER)
    source = re.sub(r"^}\s*$", "", source, flags=re.MULTILINE)
    source = re.sub(r"\bint (?=\w+\s*=)", "", source)
    source = re.sub(r"Element::(\[\[)?([A-Za-z]+)", lambda match: "Element." + (match[1] or "") + match[2].upper(), source)
    return source.replace(";", "")


def pair(cs, en):
    return {"cs": cs, "en": en}


def main():
    data = json.loads((ROOT / "prologue.json").read_text(encoding="utf-8"))
    data = copy.deepcopy(data)
    data["final_spell"]["code"] = cast(data["final_spell"]["code"])
    for s in data["steps"]:
        if "spell" in s:
            s["spell"]["code"] = cast(s["spell"]["code"])
        if "template" in s:
            s["template"] = cast(s["template"])
        if "show" in s:
            s["show"] = {lang: cast(text) for lang, text in s["show"].items()}
        match s["id"]:
            case "element":
                s["ada"] = pair("Změň FIRE na ICE a ulož kouzlo.", "Change FIRE to ICE and save the spell.")
                s["goal"] = pair("Sešli ledovou střelu (Element.ICE).", "Cast an ice bolt (Element.ICE).")
                s["help"] = s["ada"]
                s["solution"]["holes"] = ["ICE"]
            case "first_error":
                s["template"] = HEADER + "\n    me.shoot(Element.ICE, me.facing(), 10[[)]]\n"
                s["trigger"]["code"] = "python"
                s["ada"] = pair("Smaž poslední závorku a podívej se, co ti editor řekne.", "Remove the final parenthesis and read what the editor says.")
                s["goal"] = pair("Smaž závorku a pak ji vrať.", "Remove the parenthesis, then add it back.")
                s["help"] = s["goal"]
                s["on_error"] = pair("Python čeká na uzavření volání. Doplň ) za poslední argument.", "Python expects the call to close. Add ) after the last argument.")
                s["solution"]["holes_sequence"] = [[""], [")"]]
            case "predict":
                for option in s["predict"]["options"]:
                    option["code"] = cast(option["code"])
            case "boxes":
                s["ada"] = pair("Přiřazení sila = 5 uloží číslo pod jménem sila. Použij to jméno místo čísla 10 ve výstřelu.", "The assignment sila = 5 binds the number to sila. Use that name instead of 10 in the shot.")
                s["help"] = s["ada"]
                s["trigger"]["code_regex"] = r"shoot\([^\n]*\bsila\b"
            case "own_line":
                s["ada"] = pair("Napiš do těla cast výstřel pomocí me.shoot a dodrž odsazení.", "Write an indented me.shoot call inside cast.")
                s["goal"] = pair("Napiš výstřel bez středníku.", "Write a shot without a semicolon.")
                s["help"] = s["ada"]
                s["trigger"]["code_regex"] = r"me\.shoot\(.+\)"
                s["solution"]["holes"] = ["me.shoot(Element.FIRE, me.facing(), 8)"]
            case "parsons":
                s["parsons"]["lines"] = [HEADER, "    sila = 6", "    me.shoot(Element.ICE, me.facing(), sila)"]
                s["parsons"]["distractors"] = ["sila = 6", "    me.shoot(Element.ICE, me.facing(), )"]
                s["show"] = pair("Nejdřív hlavička def, pak odsazené přiřazení a výstřel.", "Start with def, then the indented assignment and shot.")
                s["help"] = s["show"]
                s["done"] = pair("Svitek je celý. Odsazené příkazy patří do těla funkce.", "The scroll is complete. Indented statements are the function body.")
                s["solution"]["order"] = [0, 1, 2]
            case "build":
                s["ada"] = pair("Funkce build() vrací slovník: u každé vlastnosti je její počet bodů.", "The build() function returns a dictionary mapping each stat to its points.")
                s["help"] = s["ada"]
            case "hack":
                s["help"] = pair("Na řádku damage nastav poškození na nulu.", "Set the damage line to zero.")
                s["show"] = pair("Změň damage = 10 na damage = 0.", "Change damage = 10 to damage = 0.")
                s["solution"]["hack_replace"] = ["damage = 10", "damage = 0"]
    data["skip_test"] = [
        {"q": pair("Kolik vrátí 7 // 2?", "What does 7 // 2 return?"), "options": ["3", "3.5", "4"], "correct": 0},
        {"q": pair("Jak Python pozná, které příkazy patří do funkce?", "How does Python know which statements belong to a function?"),
         "options": [pair("Podle velikosti písmen", "From letter case"), pair("Podle odsazení", "From indentation"), pair("Podle čárek", "From commas")], "correct": 1},
        {"q": pair("Co udělá return uvnitř funkce?", "What does return do inside a function?"),
         "options": [pair("Vrátí výsledek volajícímu", "Sends the value to the caller"), pair("Znovu spustí funkci", "Restarts the function"), pair("Vypíše výsledek", "Prints the value")], "correct": 0},
    ]
    data["skip_unlocks"] = {"codex": ["variables", "integer_division"], "concepts": ["variables", "integer_division"]}
    (ROOT / "prologue_python.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
