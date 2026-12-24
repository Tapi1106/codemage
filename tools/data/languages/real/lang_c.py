"""C: gcc na PC. Testy funkce volá dopsaný main, výsledek zapíše jako JSON do souboru.

Každá úloha se přeloží dvakrát (obyčejně a s UBSan) a každý test běží v obou sestaveních jako vlastní proces.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from real.common import RUN_SECONDS, Unavailable, blank, signature, split_commas

HERE = Path(__file__).resolve().parent
FLAGS = ["-std=c17", "-Wall", "-Wextra"]
UBSAN = ["-fsanitize=undefined", "-fsanitize-undefined-trap-on-error"]
GAME = re.compile(r"\b(?:Mage|World|Familiar|Target|Vec2|mage_\w+|world_\w+|familiar_\w+|vec2_\w+|ELEMENT_\w+|EVENT_\w+|rand_between)\b")
GAME_STRUCTS = {"Vec2": "double x; double y;", "Damage": "int amount; int element; bool critical; int pierce;",
                "Spell": "bool hit; int damage; int element; double speed; int count;",
                "Stats": "int hp; int speed; int magic; int mana; int regen;"}
INTEGERS = {"int", "long", "short", "long long", "unsigned", "unsigned int", "unsigned long", "unsigned char",
            "size_t", "signed char", "Element", "Event", "int8_t", "int16_t", "int32_t", "int64_t", "uint8_t",
            "uint16_t", "uint32_t", "uint64_t", "long int", "unsigned short", "unsigned long long"}


class CType:
    def __init__(self, base, stars=0, dims=()):
        self.base, self.stars, self.dims = base, stars, list(dims)

    def element(self):
        """Typ prvku pole nebo cíle ukazatele."""
        return CType(self.base, self.stars, self.dims[1:]) if self.dims else CType(self.base, self.stars - 1)

    def plain(self):
        return not self.dims and not self.stars

    def name(self):
        return self.base + " " + "*" * self.stars


def ctype(text, suffix=""):
    text = re.sub(r"\b(?:const|struct|enum|volatile|restrict)\b", " ", text)
    base = " ".join(text.replace("*", " ").split())
    dims = [int(d) if d.strip().isdigit() else None for d in re.findall(r"\[([^\]]*)\]", suffix)]
    return CType(base, text.count("*"), dims)


def fields(body):
    out = {}
    for line in filter(None, (l.strip() for l in body.split(";"))):
        first, *others = split_commas(line)
        match = re.match(r"^(.*?)(\b\w+)\s*((?:\[[^\]]*\])*)$", first, re.S)
        if not match:
            continue
        out[match[2]] = ctype(match[1], match[3])
        for other in others:
            found = re.match(r"^(\**)\s*(\w+)\s*((?:\[[^\]]*\])*)$", other)
            if found:
                out[found[2]] = ctype(match[1].replace("*", "") + found[1], found[3])
    return out


class Unit:
    """Struktury a výčty jednoho řešení."""

    def __init__(self, code):
        text = blank(code)
        self.structs = {name: fields(body) for name, body in GAME_STRUCTS.items()}
        for body, name in re.findall(r"typedef\s+struct\s*\w*\s*\{([^{}]*)\}\s*(\w+)\s*;", text):
            self.structs[name] = fields(body)
        for name, body in re.findall(r"\bstruct\s+(\w+)\s*\{([^{}]*)\}", text):
            self.structs.setdefault(name, fields(body))
        self.enums = set(re.findall(r"typedef\s+enum\s*\w*\s*\{[^{}]*\}\s*(\w+)", text)) | set(re.findall(r"\benum\s+(\w+)", text))


def string(value):
    out = ""
    for byte in value.encode("utf-8"):
        out += chr(byte) if 32 <= byte < 127 and chr(byte) not in '"\\?' else "\\%03o" % byte
    return '"%s"' % out


def scalar(unit, t, value):
    """Konstanta (i složený inicializátor) pro hodnotu."""
    if value is None:
        return "NULL" if t.stars else "0"
    if t.stars == 1 and t.base == "char" and isinstance(value, str) and not t.dims:
        return string(value)
    if t.dims:
        if isinstance(value, str):
            return string(value)
        return "{%s}" % (", ".join(scalar(unit, t.element(), v) for v in value) or "0")
    if t.stars:
        if isinstance(value, list):
            inner = t.element()
            return "(%s[]){%s}" % (inner.name(), ", ".join(scalar(unit, inner, v) for v in value) or "0")
        return "&(%s){%s}" % (t.element().name(), scalar(unit, t.element(), value))
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, dict):
        known = unit.structs.get(t.base, {})
        return "(%s){%s}" % (t.base, ", ".join(".%s = %s" % (k, scalar(unit, known.get(k, CType("int")), v)) for k, v in value.items()) or "0")
    if isinstance(value, str):
        if t.base == "char" and len(value) == 1:
            return "'\\%03o'" % ord(value)
        return string(value)
    if isinstance(value, float) or t.base in ("double", "float"):
        return repr(float(value))
    if value == -2147483648:
        return "(-2147483647 - 1)"
    return "%dLL" % value if abs(value) > 2147483647 else str(value)


def declare(unit, name, t, value):
    """(řádky s deklarací, výraz argumentu, typ proměnné pro výpis po doběhnutí)."""
    if t.plain():
        base = "struct " + t.base if t.base not in unit.structs and isinstance(value, dict) else t.base
        return ["%s %s = %s;" % (base, name, scalar(unit, t, value).replace("(%s){" % t.base, "{", 1))], name, t
    if value is None:
        return ["%s %s%s = NULL;" % (t.base, "*" * (t.stars + bool(t.dims)), name)], name, t
    if t.stars == 1 and not t.dims and t.base == "char" and isinstance(value, str):
        return ["char %s[] = %s;" % (name, string(value))], name, CType("char", 0, [None])
    if isinstance(value, list):
        inner = t.element()
        lines, items = [], []
        if inner.stars == 1 and not inner.dims:   # pole ukazatelů: každý řádek má vlastní paměť
            for i, item in enumerate(value):
                more, expr, _ = declare(unit, "%s_%d" % (name, i), inner, item)
                lines += more
                items.append(expr)
        else:
            items = [scalar(unit, inner, v) for v in value]
        size = (t.dims[0] if t.dims and t.dims[0] else None) or max(1, len(value))
        suffix = "".join("[%d]" % d for d in inner.dims if d)
        lines.append("%s %s%s[%d]%s = {%s};" % (inner.base, "*" * inner.stars, name, size, suffix, ", ".join(items) or "0"))
        return lines, name, CType(inner.base, inner.stars, [len(value), *inner.dims])
    target = t.element()   # ukazatel na jednu hodnotu, typicky výstupní parametr
    lines, expr, _ = declare(unit, name + "_v", target, value)
    return lines, "&" + expr, CType(target.base, target.stars, [None]) if isinstance(value, str) else t


def emit(unit, out, expr, t, shape, depth=0):
    """Doplní do out příkazy, které vypíšou expr typu t jako JSON. shape je očekávaný tvar (délky polí za ukazatelem)."""
    put = out.append
    if depth > 8:
        put('fputs("null", __f);')
    elif t.base == "char" and ((t.stars == 1 and not t.dims) or (len(t.dims) == 1 and not t.stars)):
        if isinstance(shape, list):   # pole znaků, které úkol čeká po znacích
            emit_list(unit, out, expr, t, shape, len(shape), depth)
        else:
            put("__text(__f, %s);" % expr)
    elif t.dims:
        length = t.dims[0] if t.dims[0] is not None else len(shape) if isinstance(shape, (list, str)) else 0
        emit_list(unit, out, expr, t, shape, length, depth)
    elif t.stars:
        put('if ((%s) == NULL) fputs("null", __f); else {' % expr)
        if shape is None:
            put('fputs("\\"<ukazatel místo NULL>\\"", __f);')
        elif isinstance(shape, list):
            emit_list(unit, out, expr, t, shape, len(shape), depth)
        else:
            emit(unit, out, "*(%s)" % expr, t.element(), shape, depth + 1)
        put("}")
    elif t.base in ("bool", "_Bool"):
        put('fputs((%s) ? "true" : "false", __f);' % expr)
    elif t.base == "char":
        put("{ char __c[2] = {(char)(%s), 0}; __text(__f, __c); }" % expr)
    elif t.base in ("double", "float"):
        put("__number(__f, (double)(%s));" % expr)
    elif t.base in unit.structs:
        put("fputc('{', __f);")
        for i, (name, member) in enumerate(unit.structs[t.base].items()):
            put("fputs(%s, __f);" % string(("," if i else "") + json.dumps(name) + ":"))
            emit(unit, out, "(%s).%s" % (expr, name), member, shape.get(name) if isinstance(shape, dict) else None, depth + 1)
        put("fputc('}', __f);")
    elif t.base in INTEGERS or t.base in unit.enums:
        put('fprintf(__f, "%%lld", (long long)(%s));' % expr)
    else:
        put('fputs("\\"<neznámý typ %s>\\"", __f);' % t.base.replace('"', ""))


def emit_list(unit, out, expr, t, shape, length, depth):
    out.append("fputc('[', __f);")
    for i in range(length):
        if i:
            out.append("fputc(',', __f);")
        item = shape[i] if isinstance(shape, (list, str)) and i < len(shape) else None
        emit(unit, out, "(%s)[%d]" % (expr, i), t.element(), item, depth + 1)
    out.append("fputc(']', __f);")


HELPERS = r"""
#undef main
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
static void __text(FILE *f, const char *s) {
    if (s == NULL) { fputs("null", f); return; }
    fputc('"', f);
    for (int i = 0; s[i] && i < 65536; i++) {
        unsigned char c = (unsigned char)s[i];
        if (c == '"' || c == '\\') { fputc('\\', f); fputc(c, f); }
        else if (c < 32) fprintf(f, "\\u%04x", c);
        else fputc(c, f);
    }
    fputc('"', f);
}
static void __number(FILE *f, double v) {
    if (isnan(v) || isinf(v)) fprintf(f, "\"%g\"", v); else fprintf(f, "%.17g", v);
}
"""


def source(job):
    """Celý soubor pro gcc; u testů funkce s vlastním main, který vybere test podle argv[1]."""
    head = '#include "codemage.h"\n' if job.kind == "compile" or GAME.search(blank(job.code)) else ""
    if job.kind != "call":
        return head + '#line 1 "reseni.c"\n' + job.code + "\n"
    found = signature(job.code, job.entry)
    if not found:
        raise ValueError("chybí funkce %s" % job.entry)
    result, params = found
    result = ctype(result)
    unit = Unit(job.code)
    entry = "__user_main" if job.entry == "main" else job.entry
    body = []
    for n, case in enumerate(job.cases):
        if len(case.args) != len(params):
            raise ValueError("%s: funkce %s má %d parametrů, test dává %d argumentů" % (case.label, job.entry, len(params), len(case.args)))
        lines, exprs, after = [], [], []
        for i, ((_, type_text, _, suffix), value) in enumerate(zip(params, case.args)):
            t = ctype(type_text, suffix)
            more, expr, kind = declare(unit, "__a%d" % i, t, value)
            lines += more
            exprs.append(expr)
            after.append(("__a%d" % i + ("_v" if expr == "&__a%d_v" % i else ""), kind, expr))
        call = "%s(%s)" % (entry, ", ".join(exprs))
        kind, expected = case.expect
        if kind in ("value", "example", "ran") and not (result.base == "void" and result.plain()):
            lines.append("%s %s__r = %s;" % (result.base, "*" * result.stars, call))
            if kind != "ran":
                emit(unit, lines, "__r", result, expected if kind == "value" else None)
        else:
            lines.append(call + ";")
            if kind == "args":
                lines.append("fputc('[', __f);")
                for i, (name, t, expr) in enumerate(after):
                    if i:
                        lines.append("fputc(',', __f);")
                    shape = expected[i] if i < len(expected) else None
                    if expr == "&" + name:   # výstupní parametr: vypiš hodnotu, na kterou ukazuje
                        t = t.element() if t.stars and not t.dims else t
                    emit(unit, lines, name, t, shape)
                lines.append("fputc(']', __f);")
            else:
                lines.append('fputs("null", __f);')
        body.append("case %d: {\n    %s\n    break; }" % (n, "\n    ".join(lines)))
    return "".join([head, "#define main __user_main\n" if job.entry == "main" else "", '#line 1 "reseni.c"\n', job.code,
                    '\n#line 1 "harness.c"\n', HELPERS,
                    "int main(int argc, char **argv) {\n    FILE *__f = fopen(argv[2], \"wb\");\n    switch (atoi(argv[1])) {\n",
                    "\n".join(body), "\n    }\n    fclose(__f);\n    return 0;\n}\n"])


def compile_one(gcc, folder, name, flags):
    process = subprocess.run([gcc, *FLAGS, *flags, "-I", str(HERE), "main.c", "-lm", "-o", name], cwd=folder,
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
    return process.returncode == 0, process.stderr


def errors(log):
    lines = [l for l in log.split("\n") if "error:" in l or "undefined reference" in l]
    return "\n".join(lines) or log


def execute(folder, program, job, n, case, env):
    out = folder / (program + "_%d.json" % n)
    command = [str(folder / program)] + ([str(n), str(out)] if job.kind == "call" else [])
    try:
        process = subprocess.run(command, input=case.stdin.encode("utf-8"), capture_output=True, timeout=RUN_SECONDS, env=env)
    except subprocess.TimeoutExpired:
        return {"status": "timeout"}
    stdout = process.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    if process.returncode:
        said = process.stderr.decode("utf-8", errors="replace").strip()[-300:]
        return {"status": "error", "error": "kód %d %s" % (process.returncode, said), "stdout": stdout}
    result = {"status": "ok", "stdout": stdout}
    if job.kind == "call" and out.exists() and out.stat().st_size:
        try:
            result["value"] = json.loads(out.read_text(encoding="utf-8", errors="replace"))
        except ValueError:
            return {"status": "error", "error": "výsledek nejde přečíst", "stdout": stdout}
    return result


def run_job(gcc, root, number, job, env):
    folder = root / str(number)
    folder.mkdir()
    every = range(len(job.cases))

    def failed(status, message):
        return {i: {"status": status, "error": message} for i in every}, ""

    try:
        (folder / "main.c").write_text(source(job), encoding="utf-8", newline="\n")
    except (ValueError, TypeError, KeyError) as error:
        return failed("compile", str(error))
    syntax = job.kind == "compile"
    ok, log = compile_one(gcc, folder, "plain.exe", ["-fsyntax-only"] if syntax else [])
    if not ok:
        return failed("compile", errors(log))
    warnings = "\n".join(l for l in log.split("\n") if l.startswith("reseni.c") and "warning:" in l)
    if syntax:
        return {i: {"status": "ok"} for i in every}, ""
    ok, log = compile_one(gcc, folder, "ubsan.exe", UBSAN)
    if not ok:
        return failed("compile", errors(log))
    results, stopped = {}, False
    for n, case in enumerate(job.cases):
        if stopped:
            results[n] = {"status": "skipped"}
            continue
        result = execute(folder, "plain.exe", job, n, case, env)
        if result["status"] != "timeout":
            checked = execute(folder, "ubsan.exe", job, n, case, env)
            if checked["status"] != "ok" and result["status"] == "ok":
                checked["error"] = "UBSan (nedefinované chování): " + checked.get("error", "")
                result = checked
            elif checked != result and result["status"] == "ok":
                result = {"status": "error", "error": "obyčejné sestavení a UBSan dávají jiný výsledek"}
        stopped = result["status"] == "timeout"
        results[n] = result
    return results, warnings


def run(jobs):
    gcc = shutil.which("gcc")
    if not gcc:
        raise Unavailable("chybí gcc")
    env = {**os.environ, "PATH": str(Path(gcc).parent) + os.pathsep + os.environ.get("PATH", "")}
    results, warnings = {}, [""] * len(jobs)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work, ThreadPoolExecutor(os.cpu_count() or 4) as pool:
        for number, (cases, warning) in enumerate(pool.map(lambda pair: run_job(gcc, Path(work), *pair, env), enumerate(jobs))):
            warnings[number] = warning
            results.update({(number, i): value for i, value in cases.items()})
    return results, warnings
