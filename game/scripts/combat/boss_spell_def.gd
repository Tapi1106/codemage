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
var language := CodeLanguage.of("cpp")
var _runtime: RefCounted = CppLiteRuntime.new()


static func load_def(spell_id: String) -> BossSpellDef:
	var d := BossSpellDef.new()
	d.id = spell_id
	d.meta = JSON.parse_string(FileAccess.get_file_as_string(DIR + spell_id + ".json"))
	d.source = FileAccess.get_file_as_string(DIR + str(d.meta.source))
	d.entry = d.meta.entry
	if Loc.language == "en":
		d.meta.name = d.meta.get("name_en", d.meta.name)
		d.meta.hint = d.meta.get("hint_en", d.meta.get("hint", ""))
	if not CodeLanguage.current().is_cpp():
		var own: Dictionary = CodeLanguage.current().data("boss_spells")
		if own.has(spell_id):
			var version: Dictionary = own[spell_id]
			d.language = CodeLanguage.current()
			d._runtime = d.language.runtime()
			d.source = version.source
			d.entry = version.entry
			d.meta.hint = Loc.pick(version.hint, "text")
	d._find_editable()
	return d


const MONSTER_SPELLS := "res://data/monster_spells.json"
const ELEMENTS := ["Arcane", "Fire", "Ice", "Lightning", "Earth", "Poison", "Wind", "Light", "Shadow"]
static var _monster_spells: Dictionary = {}


## Střely monster (D-275), které se hráč už mohl naučit číst: id kouzel do dané oblasti příběhu.
static func monster_spells(region: int) -> Array:
	if _monster_spells.is_empty():
		_monster_spells = JSON.parse_string(FileAccess.get_file_as_string(MONSTER_SPELLS))
	return _monster_spells.keys().filter(func(key: String) -> bool: return int(_monster_spells[key].region) <= region)


## Střela monstra v jazyce hráče. Neupravená ubere (až na zaokrouhlení třetin) právě damage.
static func for_monster(spell_id: String, damage: int, element: int) -> BossSpellDef:
	monster_spells(99)
	var entry_data: Dictionary = _monster_spells[spell_id]
	var d := BossSpellDef.new()
	d.id = spell_id
	d.language = CodeLanguage.current()
	if not d.language.is_cpp():
		d._runtime = d.language.runtime()
	var name_of: String = ELEMENTS[element]
	match d.language.id:
		"c", "java", "javascript", "python": name_of = name_of.to_upper()
		"sql": name_of = name_of.to_lower()
	d.source = str(entry_data.source[d.language.id]).replace("@D", str(damage)).replace("@T", str(maxi(1, roundi(damage / 3.0)))).replace("@E", name_of)
	d.entry = spell_id.capitalize() if d.language.id == "csharp" else spell_id
	d.meta = {"name": Loc.pick(entry_data, "name"), "hint": Loc.pick(entry_data, "hint"), "phase": int(entry_data.phase), "reflectable": true,
		"hack_points": 3, "time_limit": 20, "projectile": {"homing": false, "speed": 5.2, "element": element, "scale": 1.5}}
	d._find_editable()
	return d


func _find_editable() -> void:
	var lines := source.split("\n")
	for i in lines.size():
		if lines[i].contains("[EDIT]"):
			editable_lines.append(i)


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
	if language.is_cpp():
		return CppLiteRuntime.token_diff(source, code)
	if code.length() > 4000:
		return 4000
	return _edit_cost(source, code, language.comment)


## Kód bez značek [EDIT]: pokročilí si místo úpravy najdou sami. Vysvětlení za značkou zůstane komentářem.
static func unmarked(code: String) -> String:
	code = RegEx.create_from_string("(//|#|--)[ \\t]*\\[EDIT\\][ \\t]*(?=[^\\s])").sub(code, "$1 ", true)
	return RegEx.create_from_string("[ \\t]*(//|#|--)[ \\t]*\\[EDIT\\]").sub(code, "", true)


## Kolik slov kódu se změnilo (Levenshtein po slovech, komentáře se nepočítají).
static func _edit_cost(original: String, edited: String, comment: String) -> int:
	var regex := RegEx.create_from_string("[A-Za-z_]\\w*|[0-9]+(?:\\.[0-9]+)?|//|===|!==|==|!=|<=|>=|<>|&&|\\|\\||=>|->|\\+\\+|\\S")
	var words := func(code: String) -> Array:
		var plain := "\n".join(Array(code.split("\n")).map(func(line: String) -> String: return line.get_slice(comment, 0)))
		return regex.search_all(plain).map(func(m): return m.get_string())
	var a: Array = words.call(original)
	var b: Array = words.call(edited)
	while not a.is_empty() and not b.is_empty() and a[-1] == b[-1]:      # společný konec a začátek nestojí nic
		a.pop_back()
		b.pop_back()
	var same := 0
	while same < mini(a.size(), b.size()) and a[same] == b[same]:
		same += 1
	a = a.slice(same)
	b = b.slice(same)
	if b.size() > 128:
		return b.size()
	var row := range(b.size() + 1)
	for i in a.size():
		var diagonal: int = row[0]
		row[0] = i + 1
		for j in b.size():
			var above: int = row[j + 1]
			row[j + 1] = mini(mini(above + 1, row[j] + 1), diagonal + int(a[i] != b[j]))
			diagonal = above
	return row[-1]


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
	if not language.is_cpp():
		var spell: Variant = r.return_value
		if not spell is Dictionary or not spell.get("hit") is bool or not spell.get("damage") is int or not spell.get("element") is int or not spell.get("target") is int:
			return {"ok": false, "error_kind": "invalid", "message": "Kouzlo musí vrátit hit, damage, element a target."}
		if spell.element < 0 or spell.element > 8:
			return {"ok": false, "error_kind": "invalid", "message": "Neplatný element."}
	return {"ok": true, "spell": r.return_value}
