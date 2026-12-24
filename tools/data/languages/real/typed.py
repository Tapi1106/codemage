"""Literály argumentů pro C# a Javu podle typů v hlavičce funkce a harness volání testů."""
import re

from real.common import blank, closing, signature, split_commas

LIST = {"List", "IList", "IEnumerable", "IReadOnlyList", "ICollection", "IReadOnlyCollection", "ArrayList", "LinkedList",
        "Collection", "Iterable"}
SET = {"Set", "HashSet", "ISet", "SortedSet", "TreeSet", "LinkedHashSet"}
QUEUE = {"Queue", "Stack", "Deque", "ArrayDeque"}
MAP = {"Map", "HashMap", "LinkedHashMap", "TreeMap", "Dictionary", "IDictionary", "IReadOnlyDictionary", "SortedDictionary"}
BOXED = {"int": "Integer", "double": "Double", "long": "Long", "boolean": "Boolean", "char": "Character", "float": "Float"}
GAME = {"Vec2": "double x, double y", "Damage": "int amount, Element element, bool critical, int pierce",
        "Spell": "bool hit, int damage, Element element, Target target", "Stats": "int hp, int speed, int magic, int mana, int regen"}


DIRECTIVES = {"csharp": re.compile(r"^[ \t]*using\s+(?:static\s+)?[\w.]+(?:\s*=\s*[\w.<>, ]+)?\s*;", re.M),
              "java": re.compile(r"^[ \t]*import\s+(?:static\s+|module\s+)?[\w.*]+\s*;", re.M)}


def hoist(language, code):
    """(using nebo import, zbytek kódu). Test s fixture je má až za řešením, kam nesmí."""
    pattern = DIRECTIVES[language]
    return "".join(line.strip() + "\n" for line in pattern.findall(code)), pattern.sub("", code)


def quoted(value, mark='"'):
    escapes = {"\n": "\\n", "\r": "\\r", "\t": "\\t", "\\": "\\\\", mark: "\\" + mark}
    return mark + "".join(escapes.get(c, "\\%03o" % ord(c) if ord(c) < 32 else c) for c in value) + mark


class Literals:
    def __init__(self, language, code):
        self.java = language == "java"
        self.code = blank(code)

    def quoted(self, value, mark='"'):
        out = quoted(value, mark)
        # C# nezná osmičkové \ooo
        return out if self.java else re.sub(r"\\([0-7]{3})", lambda m: "\\u%04x" % int(m[1], 8), out)

    def infer(self, value):
        if isinstance(value, bool):
            return "boolean" if self.java else "bool"
        if isinstance(value, int):
            return "int"
        if isinstance(value, float):
            return "double"
        if isinstance(value, str):
            return "String" if self.java else "string"
        if isinstance(value, list):
            return (self.infer(value[0]) if value else "int") + "[]"
        return "Object" if self.java else "object"

    def literal(self, t, value):
        t = t.strip().rstrip("?")
        if value is None:
            return "null"
        array = re.match(r"^(.*)\[(,*)\]$", t, re.S)
        if array:
            if isinstance(value, str):
                value = list(value)
            element = array[1]
            if array[2]:   # obdélníkové pole C# int[,]
                rows = ", ".join("{%s}" % ", ".join(self.literal(element, v) for v in row) for row in value)
                return "new %s[,] {%s}" % (element, rows) if value else "new %s[0, 0]" % element
            base = element.split("[")[0]
            if not value:
                return "new %s[0]%s" % (base, element[len(base):] + "" if element != base else "")
            return "new %s[] {%s}" % (element, ", ".join(self.literal(element, v) for v in value))
        generic = re.match(r"^([\w.]+)\s*(?:<(.*)>)?$", t, re.S)
        name = generic[1].split(".")[-1] if generic else t
        params = split_commas(generic[2]) if generic and generic[2] else []
        if name in MAP and isinstance(value, dict):
            return self.mapping(name, params, value)
        if name in LIST | SET | QUEUE and isinstance(value, (list, str)):
            return self.collection(name, params, list(value))
        if name in ("Element", "Event") and isinstance(value, int):
            return "%s.values()[%d]" % (name, value) if self.java else "(%s)%d" % (name, value)
        if isinstance(value, dict):
            return self.object(name, t, value)
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, str):
            if name in ("char", "Character") and len(value) == 1:
                return self.quoted(value, "'")
            return self.quoted(value)
        if isinstance(value, list):
            return self.literal(self.infer(value), value)
        if name in ("double", "Double"):
            return repr(float(value))
        if name in ("float", "Float"):
            return repr(float(value)) + "f"
        if name in ("long", "Long"):
            return "%dL" % value
        if value == -2147483648:
            return "int.MinValue" if not self.java else "Integer.MIN_VALUE"
        return repr(value) if isinstance(value, float) else str(value)

    def collection(self, name, params, values):
        element = params[0] if params else ("Object" if self.java else "object")
        items = [self.literal(element, v) for v in values]
        if not self.java:
            kind = name if name in ("HashSet", "SortedSet", "LinkedList", "Queue", "Stack") else "HashSet" if name == "ISet" else "List"
            if kind in ("LinkedList", "Queue", "Stack"):
                # zásobník: první prvek testu patří na dno
                return "new %s<%s>(new %s[] {%s})" % (kind, element, element, ", ".join(items)) if items else "new %s<%s>()" % (kind, element)
            return "new %s<%s> {%s}" % (kind, element, ", ".join(items)) if items else "new %s<%s>()" % (kind, element)
        kind = {"List": "ArrayList", "Collection": "ArrayList", "Iterable": "ArrayList", "Set": "LinkedHashSet",
                "HashSet": "HashSet", "SortedSet": "TreeSet", "Queue": "ArrayDeque", "Deque": "ArrayDeque"}.get(name, name)
        if not items:
            return "new %s<>()" % kind
        return "new %s<%s>(Arrays.<%s>asList(%s))" % (kind, element, element, ", ".join(items))

    def mapping(self, name, params, value):
        key, item = params if len(params) == 2 else ("String" if self.java else "string", "Object" if self.java else "object")
        keys = [self.literal(key, k if key in ("String", "string") else k if key in ("char", "Character") else int(k)) for k in value]
        items = [self.literal(item, v) for v in value.values()]
        if not self.java:
            kind = "SortedDictionary" if name == "SortedDictionary" else "Dictionary"
            pairs = ", ".join("{%s, %s}" % pair for pair in zip(keys, items))
            return "new %s<%s, %s> {%s}" % (kind, key, item, pairs) if pairs else "new %s<%s, %s>()" % (kind, key, item)
        kind = {"Map": "LinkedHashMap"}.get(name, name)
        puts = "".join("put(%s, %s); " % pair for pair in zip(keys, items))
        return "new %s<%s, %s>() {{ %s}}" % (kind, key, item, puts) if puts else "new %s<%s, %s>()" % (kind, key, item)

    def constructor(self, name):
        """Parametry záznamu nebo konstruktoru jako [(typ, jméno)], nebo None."""
        found = re.search(r"\b(?:record(?:\s+(?:struct|class))?)\s+%s\s*(?:<[^>]*>)?\s*\(" % name, self.code) or \
            re.search(r"(?<!new )(?<!new)\b%s\s*\((?=[^;{}()]*\)\s*(?::[^{};]*)?\{)" % name, self.code)
        if found:
            start = found.end() - 1
            text = self.code[found.end():closing(self.code, start)]
        elif name in GAME:
            text = GAME[name]
        else:
            return None
        return [tuple(part.split("=")[0].rsplit(None, 1)) for part in split_commas(text)]

    def fields(self, name):
        found = re.search(r"\b(?:class|struct)\s+%s\b[^{;]*\{" % name, self.code)
        if not found:
            return {}
        body = self.code[found.end():closing(self.code, found.end() - 1)]
        return {m[2]: m[1] for m in re.finditer(r"([\w<>\[\], ?]+?)\s+(\w+)\s*(?=[;={])", body)}

    def object(self, name, full, value):
        params = self.constructor(name)
        lower = {k.lower(): k for k in value}
        if params and {p[1].lower() for p in params} >= set(lower):
            args = [self.literal(t, value[lower[n.lower()]]) if n.lower() in lower else "default" for t, n in params]
            return "new %s(%s)" % (full, ", ".join(args))
        types = {k.lower(): (k, t) for k, t in self.fields(name).items()}
        pairs = []
        for key, item in value.items():
            member, t = types.get(key.lower(), (key, self.infer(item)))
            pairs.append((member, self.literal(t.split()[-1], item)))
        if not self.java:
            return "new %s {%s}" % (full, ", ".join("%s = %s" % p for p in pairs))
        return "((java.util.function.Supplier<%s>) (() -> { var o = new %s(); %sreturn o; })).get()" % (
            full, full, "".join("o.%s = %s; " % p for p in pairs))


def harness(language, job):
    """Metody __t0, __t1, … třídy s řešením. Hodnotí se jejich návratová hodnota."""
    found = signature(job.code, job.entry)
    if not found:
        raise ValueError("chybí funkce %s" % job.entry)
    result, params = found
    literals = Literals(language, job.code)
    methods = []
    for n, case in enumerate(job.cases):
        if len(case.args) != len(params):
            raise ValueError("%s: funkce %s má %d parametrů, test dává %d argumentů" % (case.label, job.entry, len(params), len(case.args)))
        lines, call = [], []
        for i, ((modifiers, t, _, suffix), value) in enumerate(zip(params, case.args)):
            t = t + suffix
            if t.endswith("..."):
                t = t[:-3] + "[]"
            passing = next((m for m in modifiers.split() if m in ("ref", "out")), "")
            lines.append("%s __a%d%s;" % (t, i, "" if passing == "out" else " = " + literals.literal(t, value)))
            call.append((passing + " " if passing else "") + "__a%d" % i)
        invoke = "%s(%s)" % (job.entry, ", ".join(call))
        array = "new Object[] {%s}" if language == "java" else "new object[] {%s}"
        if case.expect[0] == "args":
            lines += [invoke + ";", "return " + array % ", ".join("__a%d" % i for i in range(len(params))) + ";"]
        elif result == "void":
            lines += [invoke + ";", "return null;"]
        else:
            lines.append("return %s;" % invoke)
        head = "Object __t%d() throws Throwable" % n if language == "java" else "public object __t%d()" % n
        methods.append("%s {\n    %s\n}" % (head, "\n    ".join(lines)))
    return "\n".join(methods)
