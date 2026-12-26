extends GutTest
## Projekt z více souborů v JavaScriptu, C#, Javě a C: moduly, using, import, vlastní hlavičky a srozumitelné chyby.


func _join(files: Dictionary) -> String:
	return CompilerBackend.join_files(files)


func _output(language: String, files: Dictionary, input := "") -> String:
	var runtime := CodeLanguage.of(language).runtime()
	var compiled: Dictionary = runtime.compile(_join(files))
	assert_true(compiled.ok, language + str(compiled.diagnostics))
	if not compiled.ok:
		return ""
	var result: Dictionary = runtime.run("main", [], {"input": input})
	assert_true(result.ok, language + str(result.errors))
	return result.output


func _error(language: String, files: Dictionary, file: String, line: int, words: String) -> void:
	var code := _join(files)
	var compiled: Dictionary = CodeLanguage.of(language).runtime().compile(code)
	assert_false(compiled.ok, words)
	var found: Dictionary = compiled.diagnostics[0] if compiled.diagnostics else {"message": "", "line": 0}
	assert_string_contains(found.message, words)
	assert_eq(found.line, code.get_slice(CompilerBackend.FILE_MARK % file, 0).count("\n") + 1 + line, words)


func test_javascript_modules() -> void:
	var stock := "const NAZEV = \"sklad\";\nlet pocet = 0;\nexport class Sklad {\n\tpridej(n) { pocet += n; return this; }\n\tget pocet() { return pocet; }\n}\nexport const start = 2, konec = [1, 2].length;\nexport default function popis() { return NAZEV; }\nfunction tajna() { return 7; }\nexport { tajna as cislo };\n"
	var main := "import popis, { Sklad, cislo as sedm } from \"./sklad.js\";\nimport * as vse from \"./sklad.js\";\nconst NAZEV = \"hlavni\";\nconsole.log(popis(), NAZEV, new Sklad().pridej(3).pocet, sedm(), vse.start + vse.konec);\n"
	assert_eq(_output("javascript", {"main.js": main, "sklad.js": stock}), "sklad hlavni 3 7 4\n")
	assert_eq(_output("javascript", {"sklad.js": stock, "main.js": main}), "sklad hlavni 3 7 4\n")


func test_javascript_require() -> void:
	var files := {"main.js": "\"use strict\";\nconst { Den } = require(\"./den\");\nconst casy = require(\"./casy.js\");\nfunction hlavni() { console.log(new Den(casy.hodina).minut()); }\nif (require.main === module) {\n\thlavni();\n}\nmodule.exports = { hlavni };\n",
		"den.js": "\"use strict\";\nconst { hodina } = require(\"./casy\");\nclass Den { constructor(n) { this.n = n; } minut() { return `${this.n + hodina} minut`; } }\nmodule.exports = { Den };\n",
		"casy.js": "exports.hodina = 60;\n"}
	assert_eq(_output("javascript", files), "120 minut\n")
	var runtime := CodeLanguage.of("javascript").runtime()
	runtime.compile(_join(files))
	assert_true(runtime.has_function("hlavni"))


func test_javascript_mistakes() -> void:
	var stock := "export function pocet() { return 1; }\nfunction tajna() { return 2; }\n"
	_error("javascript", {"main.js": "import { tajna } from \"./sklad.js\";\n", "sklad.js": stock}, "main.js", 1, "neexportuje tajna")
	_error("javascript", {"main.js": "import { pocet } from \"./sklat.js\";\n", "sklad.js": stock}, "main.js", 1, "sklat.js v projektu není")
	_error("javascript", {"main.js": "import { pocet } from \"./sklad\";\n", "sklad.js": stock}, "main.js", 1, "přípona .js")
	_error("javascript", {"main.js": "import fs from \"fs\";\n", "sklad.js": stock}, "main.js", 1, "fs ve hře není")
	_error("javascript", {"main.js": "const sleva = 5;\nimport { cena } from \"./cena.js\";\nconsole.log(cena());\n", "cena.js": "\nexport function cena() { return sleva; }\n"}, "cena.js", 2, "sleva neznám")
	_error("javascript", {"main.js": "import \"./a.js\";\n", "a.js": "import { b } from \"./b.js\";\nexport const a = 1;\n", "b.js": "import { a } from \"./a.js\";\nexport const b = 1;\n"}, "b.js", 0, "navzájem potřebují")
	_error("javascript", {"start.js": "console.log(1);\n", "b.js": ""}, "start.js", 0, "chybí hlavní soubor main.js")


## Editor překládá i nedopsaný text. Ať hráč přestane psát kdekoli, překlad musí skončit hned.
func test_unfinished_javascript_modules_end() -> void:
	var runtime := CodeLanguage.of("javascript").runtime()
	for line in ["import popis, * as vse from \"./sklad.js\";", "import { a as b, c } from \"./sklad.js\";", "export default async function f() {}",
			"export const a = [1, 2], { b } = {};", "export { a as b };", "const { a } = require(\"./sklad.js\");", "if (require.main === module) {}", "import * as"]:
		for length in line.length() + 1:
			var start := Time.get_ticks_msec()
			var result: Dictionary = runtime.compile(_join({"main.js": line.left(length), "sklad.js": "export const a = 1;\n"}))
			assert_true(Time.get_ticks_msec() - start < 1000 and result.diagnostics.size() < 50, line.left(length))


func test_csharp_files() -> void:
	var files := {"Sklad.cs": "using System.Collections.Generic;\n\nnamespace Obchod;\n\npublic class Sklad\n{\n    private readonly List<string> veci = new();\n    public void Pridej(string v) => veci.Add(v);\n    public int Pocet => veci.Count;\n}\n",
		"Zbozi.cs": "namespace Obchod\n{\n    public record Zbozi(string Nazev, int Cena);\n}\n",
		"Program.cs": "using System;\nusing Obchod;\n\nvar s = new Sklad();\ns.Pridej(new Zbozi(\"lano\", 5).Nazev);\nConsole.WriteLine(s.Pocet);\n"}
	assert_eq(_output("csharp", files), "1\n")
	files["Zbozi.cs"] = "int Navic() { return 1; }\n"
	_error("csharp", files, "Zbozi.cs", 1, "kód mimo třídu")
	files["Zbozi.cs"] = "class Zbozi\n{\n    int cena;\n"
	_error("csharp", files, "Zbozi.cs", 3, "}")


func test_java_files() -> void:
	var stock := "package obchod;\n\nimport java.util.ArrayList;\nimport java.util.List;\n\npublic class Sklad {\n    private final List<String> veci = new ArrayList<>();\n    public void pridej(String v) { veci.add(v); }\n    public int pocet() { return veci.size(); }\n}\n"
	var full := "package obchod;\n\npublic class Main {\n    public static void main(String[] args) {\n        Sklad s = new Sklad();\n        s.pridej(\"lano\");\n        System.out.println(s.pocet());\n    }\n}\n"
	assert_eq(_output("java", {"Main.java": full, "Sklad.java": stock}), "1\n")
	assert_eq(_output("java", {"Sklad.java": stock, "Main.java": "static Sklad novy() { return new Sklad(); }\n\nvoid main() {\n    Sklad s = novy();\n    System.out.println(s.pocet());\n}\n"}), "0\n")
	_error("java", {"Main.java": full, "Zboží.java": stock}, "Zboží.java", 6, "musí být v souboru Sklad.java")


func test_c_files() -> void:
	var files := {"main.c": "#include <stdio.h>\n#include \"sklad.h\"\n#include \"bod.h\"\n#define MAX 2\n\nstatic int chyba(void) { return 1; }\n\nint main(void) {\n    Sklad s = {0};\n    pridej(&s, MAX);\n    printf(\"%d %d %d\\n\", s.pocet, chyba(), LIMIT);\n    return 0;\n}\n",
		"sklad.c": "#include \"sklad.h\"\n#define MAX 100\n\nstatic int chyba(void) { return 5; }\n\nvoid pridej(Sklad *s, int n) { s->pocet += n < MAX ? n + chyba() : 0; }\n",
		"sklad.h": "#ifndef SKLAD_H\n#define SKLAD_H\n#include \"bod.h\"\n#define LIMIT 9\ntypedef struct { int pocet; Bod kde; } Sklad;\nvoid pridej(Sklad *s, int n);\n#endif\n",
		"bod.h": "#ifndef BOD_H\n#define BOD_H\ntypedef struct { int x, y; } Bod;\n#endif\n"}
	assert_eq(_output("c", files), "7 1 9\n")
	files["main.c"] = "#include \"sklat.h\"\nint main(void) { return 0; }\n"
	_error("c", files, "main.c", 1, "sklat.h v projektu není")
	files["main.c"] = "#include \"sklad.h\"\nint main(void) { return nic; }\n"
	_error("c", files, "main.c", 2, "nic")
	files["main.c"] = "#include \"kruh.h\"\nint main(void) { return 0; }\n"
	files["kruh.h"] = "#include \"kruh.h\"\n"
	_error("c", files, "kruh.h", 1, "vkládá sama sebe")


## Cizí program z nabídky projektů mimo hru jde načíst i do editoru hry.
func test_foreign_projects_run_in_game() -> void:
	var files := ProjectFiles.sources("python", ProjectFiles.STARTERS + "python")
	assert_gt(files.size(), 2)
	var compiled: Dictionary = CodeLanguage.of("python").runtime().compile(ProjectFiles.join("python", files))
	assert_true(compiled.ok, str(compiled.diagnostics))
