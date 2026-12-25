"""Odraz kouzel bossů (D-276): omráčí jen kouzlo vrácené sesílateli, takže řádek s cílem musí mít každé z nich.

Region 1 má cíl napsaný ručně. Ostatním kouzlům ho sem doplní tahle jediná funkce, ve všech sedmi jazycích stejně:
druhý parametr „strazce" (sesílatel) a cíl na řádku s [EDIT]. Změnit ho stojí jeden Hack Point.
"""
import re

SQL_TARGET = "UPDATE spell SET target = 'player';        -- [EDIT]\n"
# jazyk → [(co najít, čím nahradit)]; každý vzor musí v kouzle sedět právě jednou
RULES = {
    "cpp": [(r"\(Target& t\) \{", "(Target& t, Target& strazce) {"), (r"s\.target = t;", "s.target = t;   // [EDIT]")],
    "python": [(r"^(def \w+)\(t\):", r"\1(t, strazce):"),
               (r'^( *)(return \{"hit".*"target": )t\}', r"\1target = t  # [EDIT]\n\1\2target}")],
    "c": [(r"\(Target \*t\) \{\n", "(Target *t, Target *strazce) {\n    (void)strazce;\n"),
          (r"^( *)(return \(Spell\)\{.*), t, 0, 0\};", r"\1Target *cil = t; // [EDIT]\n\1\2, cil, 0, 0};")],
    "csharp": [(r"\(Target cil\) \{", "(Target cil, Target strazce) {"),
               (r"^( *)(return new Spell \{.*Target = )cil \};", r"\1Target smer = cil; // [EDIT]\n\1\2smer };")],
    "java": [(r"\(Target t\) \{", "(Target t, Target strazce) {"),
             (r"^( *)(return new Spell\(.*, )t\);", r"\1Target cil = t; // [EDIT]\n\1\2cil);")],
    "javascript": [(r"^(function \w+)\(t\) \{", r"\1(t, strazce) {"), (r"^( *)target: t,", r"\1target: t, // [EDIT]")],
}


def reflectable(spell_id: str, source: str, language: str) -> str:
    if spell_id.startswith("p_") or "strazce" in source:       # Adino cvičné kouzlo zůstává beze změny
        return source
    if language == "sql":
        return source if "SET target" in source else source.rstrip("\n") + "\n" + SQL_TARGET
    for pattern, new in RULES[language]:
        source, found = re.subn(pattern, new, source, flags=re.M)
        if found != 1:
            raise ValueError(f"{language} {spell_id}: {pattern} sedí {found}×")
    return source
