class_name CompilerErrors
extends RefCounted
## M10 (D-073): rozbor výstupu skutečného kompilátoru (g++ / clang++ / MSVC) na jednotlivé hlášky
## a české vysvětlení nejčastějších chyb (pravidla v data/compiler/error_rules.json).
## Hráč vidí originální hlášku i vysvětlení – učí se číst opravdové chyby.

const RULES_PATH := "res://data/compiler/error_rules.json"

static var _rules: Array = []


static func rules() -> Array:
	if _rules.is_empty():
		var d: Variant = JSON.parse_string(FileAccess.get_file_as_string(RULES_PATH))
		_rules = d.rules if d is Dictionary else []
	return _rules


## Rozebere výstup překladu. Vrátí pole hlášek:
## {file, line, col, severity ("error"/"warning"), stage ("compiler"/"linker"), message, notes: [], rule, explanation_cs, explanation_en}
static func parse(output: String) -> Array:
	var out: Array = []
	var gnu := RegEx.create_from_string("^(.*?):(\\d+):(?:(\\d+):)? (fatal error|error|warning|note): (.*)$")
	var msvc := RegEx.create_from_string("^(.*?)\\((\\d+)(?:,(\\d+))?\\)\\s*: (fatal error|error|warning|note) ([A-Z]+\\d+): (.*)$")
	var msvc_link := RegEx.create_from_string("^(.*?) : (fatal error|error|warning) (LNK\\d+): (.*)$")
	var gnu_link := RegEx.create_from_string("(undefined reference to `[^']+'|multiple definition of `[^']+'.*)$")
	# kdyby přesto přišly typografické uvozovky (‘x’, „x“), převeď je na obyčejné
	output = output.replace("‘", "'").replace("’", "'").replace("„", "'").replace("“", "'")
	for raw in output.replace("\r\n", "\n").split("\n"):
		var line := str(raw).rstrip(" ")
		var m := msvc.search(line)
		if m:
			_add(out, m.get_string(1), int(m.get_string(2)), int(m.get_string(3)) if m.get_string(3) != "" else 0,
				m.get_string(4), m.get_string(5) + ": " + m.get_string(6), "compiler")
			continue
		m = msvc_link.search(line)
		if m:
			_add(out, m.get_string(1), 0, 0, m.get_string(2), m.get_string(3) + ": " + m.get_string(4), "linker")
			continue
		m = gnu.search(line)
		if m and not line.begins_with(" "):
			var file := m.get_string(1)
			var linker := file.ends_with("collect2") or file.ends_with("/ld") or file.ends_with("ld.exe")
			_add(out, file, int(m.get_string(2)), int(m.get_string(3)) if m.get_string(3) != "" else 0,
				m.get_string(4), m.get_string(5), "linker" if linker else "compiler")
			continue
		m = gnu_link.search(line)
		if m:
			var file_part := line.substr(0, line.find(":("))
			_add(out, file_part, 0, 0, "error", m.get_string(1), "linker")
			continue
		if line.contains("ld returned 1 exit status") or line.contains("linker command failed"):
			_add(out, "", 0, 0, "error", line.substr(line.find("error:") + 7) if line.contains("error:") else line, "linker")
	return out


static func _add(out: Array, file: String, line: int, col: int, severity: String, message: String, stage: String) -> void:
	if severity == "note":
		if not out.is_empty():
			out.back().notes.append(message)
		return
	var sev := "warning" if severity == "warning" else "error"
	var d := {"file": file.get_file(), "line": line, "col": col, "severity": sev, "stage": stage, "message": message.strip_edges(),
		"notes": [], "rule": "", "explanation_cs": "", "explanation_en": ""}
	explain(d)
	out.append(d)


## Doplní k hlášce české a anglické vysvětlení podle prvního pravidla, které sedí.
static func explain(d: Dictionary) -> void:
	for r in rules():
		for pattern in r.match:
			var re := RegEx.create_from_string(str(pattern))
			var m := re.search(d.message)
			if m:
				var name: String = m.get_string(1) if m.get_group_count() >= 1 and m.get_string(1) != "" else d.message.get_slice("'", 1)
				d.rule = r.id
				d.explanation_cs = str(r.cs).replace("{1}", name.strip_edges())
				d.explanation_en = str(r.en).replace("{1}", name.strip_edges())
				if r.id in ["undefined_reference", "multiple_definition", "linker_failed"]:
					d.stage = "linker"
				return


## Krátké shrnutí pro hráče: počet chyb a varování a jestli jde o chybu linkeru.
static func summary(diags: Array) -> Dictionary:
	var errors := diags.filter(func(d): return d.severity == "error")
	var warnings := diags.filter(func(d): return d.severity == "warning")
	return {"errors": errors.size(), "warnings": warnings.size(),
		"linker": errors.any(func(d): return d.stage == "linker") and not errors.any(func(d): return d.stage == "compiler")}
