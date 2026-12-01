class_name BossSpellDef
extends RefCounted
## Hackovatelné kouzlo bosse: zdroj v res://data/boss_spells/<id>.cpp + metadata JSON.
## Řádky s komentářem // [EDIT] jdou upravit, ostatní jsou zamčené.

const DIR := "res://data/boss_spells/"

var id := ""
var meta: Dictionary = {}
var source := ""
var entry := ""
var editable_lines: Array[int] = []    ## 0-based
var _runtime := CppLiteRuntime.new()


static func load_def(spell_id: String) -> BossSpellDef:
	var d := BossSpellDef.new()
	d.id = spell_id
	d.meta = JSON.parse_string(FileAccess.get_file_as_string(DIR + spell_id + ".json"))
	d.source = FileAccess.get_file_as_string(DIR + str(d.meta.source))
	d.entry = d.meta.entry
	var lines := d.source.split("\n")
	for i in lines.size():
		if lines[i].contains("[EDIT]"):
			d.editable_lines.append(i)
	return d


func display_name() -> String:
	return meta.get("name", id)


func locked_lines() -> Array[int]:
	var out: Array[int] = []
	for i in source.split("\n").size():
		if not i in editable_lines:
			out.append(i)
	return out


func flags() -> Dictionary:
	var f := {"phase": int(meta.get("phase", 1))}   # kód bosse: vlastní povolené API (bez svitků hráče)
	for feat in meta.get("features", []):          # např. reference v Regionu 4 (dřív než ve fázi 6)
		f[feat] = true
	return f


## Změnil hráč jen povolené řádky? (počet řádků musí sedět, zamčené beze změny)
func respects_locks(code: String) -> bool:
	var a := source.split("\n")
	var b := code.split("\n")
	if a.size() != b.size():
		return false
	for i in a.size():
		if not i in editable_lines and a[i] != b[i]:
			return false
	return true


func hack_points_used(code: String) -> int:
	return CppLiteRuntime.token_diff(source, code)


## Zkompiluje a spustí kód kouzla. Vrací {ok, spell: {hit, damage, element, target}, error_kind, message}.
## Kouzla s metadaty "reflectable" mají druhý parametr – sesílatele (Target& strazce): s.target = strazce je odraz.
func evaluate(code: String, target_id: int, host: Callable, caster_id := 0) -> Dictionary:
	var c: Dictionary = _runtime.compile(code, flags(), "cs")
	if not c.ok:
		var msg := "kouzlo se nezkompilovalo"
		for d in c.diagnostics:
			if d.severity == "error":
				msg = "řádek %d: %s" % [d.line, d.message]
				break
		return {"ok": false, "error_kind": "compile", "message": msg}
	_runtime.set_host(host)
	var args := [target_id, caster_id] if bool(meta.get("reflectable", false)) else [target_id]
	var r: Dictionary = _runtime.run(entry, args, {"max_steps": 5000})
	if not r.ok:
		return {"ok": false, "error_kind": r.error_kind, "message": r.errors[0].message if not r.errors.is_empty() else r.error_kind}
	return {"ok": true, "spell": r.return_value}
