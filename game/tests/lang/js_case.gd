extends GutTest
## Společné pomůcky testů JavaScriptu.

const Runtime := preload("res://scripts/systems/lang/js_runtime.gd")
const Base := preload("res://scripts/systems/lang/lang_runtime.gd")
const Profile := preload("res://scripts/systems/lang/profile_javascript.gd")
const PROGRAMS := "res://tests/lang/js/"


func compiled(code: String, flags := {}, language := "cs") -> Runtime:
	var out := Runtime.new()
	var result := out.compile(code, flags, language)
	assert_true(result.ok, "%s\n%s" % [code.left(200), result.diagnostics])
	return out


## Výstup programu bez posledního konce řádku.
func output(code: String, opts := {}) -> String:
	var run := compiled(code).run("main", [], opts)
	assert_true(run.ok, "%s\n%s" % [code.left(200), run.errors])
	return run.output.trim_suffix("\n")


## Hodnota výrazu, jak ji dostane hra.
func value_of(expression: String) -> Variant:
	var run := compiled("function f() { return %s; }" % expression).run("f", [])
	assert_true(run.ok, "%s\n%s" % [expression, run.errors])
	return run.value


func compile_error(code: String, language := "cs") -> Dictionary:
	var result := Runtime.new().compile(code, {}, language)
	assert_false(result.ok, "má skončit chybou: " + code.left(200))
	var errors: Array = result.diagnostics.filter(func(item): return item.severity == "error")
	return errors[0] if not errors.is_empty() else {"line": 0, "col": 0, "code": "", "message": "", "hint": ""}


func runtime_error(code: String, language := "cs") -> Dictionary:
	var run := compiled(code, {}, language).run("main", [])
	assert_false(run.ok, "má skončit chybou: " + code.left(200))
	return run


## Část hlášky, na které záleží; prázdná znamená, že stačí jakákoli.
func assert_mentions(text: String, part: String, label := "") -> void:
	assert_true(not text.is_empty() and (part.is_empty() or text.contains(part)), "%s: %s má zmínit %s" % [label, text, part])


func programs() -> Array:
	var out := []
	for file in DirAccess.get_files_at(PROGRAMS):
		if file.ends_with(".js") and not file.begins_with("_"):
			out.append(file.get_basename())
	return out
