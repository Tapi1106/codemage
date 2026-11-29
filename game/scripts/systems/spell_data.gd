class_name SpellData
extends RefCounted
## Jedno kouzlo v grimoáru: jméno, zdrojový kód a zkompilovaný program (cache).

var name := ""
var code := ""
var runtime := CppLiteRuntime.new()
var ok := false
var diagnostics: Array = []
var statements := 0


func is_empty() -> bool:
	return code.strip_edges() == ""


func compile(flags: Dictionary, language := "cs") -> bool:
	if is_empty():
		ok = false
		diagnostics = []
		statements = 0
		return false
	var result: Dictionary = runtime.compile(code, flags, language)
	diagnostics = result.diagnostics
	statements = result.statements
	ok = result.ok and runtime.has_function("cast")
	if result.ok and not runtime.has_function("cast"):
		diagnostics.append({"line": 1, "col": 1, "length": 1, "severity": "error", "code": "missing_cast",
			"message": "chybí funkce void cast(Mage& me, World& world)", "hint": ""})
	return ok


func errors() -> Array:
	return diagnostics.filter(func(d): return d.severity == "error")
