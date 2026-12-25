class_name CodeLanguage
extends RefCounted
## Programovací jazyk průchodu (docs/LANGUAGES.md). Kód hry se neptá na konkrétní jazyk, ale na vlastnosti tady.
## Texty a ukázky jsou v profile_<id>.gd, obsah (úkoly, kapitoly, prolog…) v datech.

const IDS := ["cpp", "python", "javascript", "csharp", "java", "c", "sql"]
const DIR := "res://data/languages/"
const PROFILES := {
	"cpp": preload("res://scripts/systems/lang/profile_cpp.gd"),
	"python": preload("res://scripts/systems/lang/profile_python.gd"),
	"javascript": preload("res://scripts/systems/lang/profile_javascript.gd"),
	"csharp": preload("res://scripts/systems/lang/profile_csharp.gd"),
	"java": preload("res://scripts/systems/lang/profile_java.gd"),
	"c": preload("res://scripts/systems/lang/profile_c.gd"),
	"sql": preload("res://scripts/systems/lang/profile_sql.gd"),
}
const RUNTIMES := {
	"python": "res://scripts/systems/python_runtime.gd",
	"javascript": "res://scripts/systems/lang/js_runtime.gd",
	"csharp": "res://scripts/systems/lang/csharp_runtime.gd",
	"java": "res://scripts/systems/lang/java_runtime.gd",
	"c": "res://scripts/systems/lang/c_runtime.gd",
	"sql": "res://scripts/systems/lang/sql_runtime.gd",
}
## Data Pythonu vznikla dřív než ostatní jazyky, proto mají vlastní cesty.
const PYTHON_FILES := {
	"quests": "res://data/python_quests.json", "field_lessons": "res://data/python_field_lessons.json",
	"curriculum": "res://data/knowledge/python.json", "dialogue": "res://data/python_dialogue.json",
	"guidebook": "res://data/guidebook_python.json", "prologue": "res://data/tutorial/prologue_python.json",
	"repairs": "res://data/tutorial/python_repairs.json", "boss_spells": "res://data/boss_spells/python.json",
	"master": "res://data/master/python.json",
}
## Popis volání hry v příručce editoru kouzel: [skupina, volání, česky, anglicky].
const API_ROWS := [
	["me", "Mage.shoot", "výstřel: element, směr, síla, volitelný dosah v metrech", "shot: element, direction, power, optional range in metres"],
	["me", "Mage.heal", "vyléčení", "healing"],
	["me", "Mage.shield", "štít: síla, sekundy", "shield: strength, seconds"],
	["me", "Mage.dash", "úskok", "dash"],
	["me", "Mage.hp", "tvoje životy", "your health"],
	["me", "Mage.mana", "tvoje mana", "your mana"],
	["me", "Mage.pos", "kde stojíš", "where you stand"],
	["me", "Mage.facing", "kam se díváš", "where you look"],
	["world", "World.nearestEnemy", "nejbližší nepřítel, nebo prázdná hodnota", "nearest enemy, or an empty value"],
	["world", "World.enemies", "všichni nepřátelé kolem", "all enemies around"],
	["world", "World.distance", "vzdálenost dvou bodů", "distance between two points"],
	["enemy", "Enemy.pos", "pozice nepřítele", "enemy position"],
	["enemy", "Enemy.hp", "životy nepřítele", "enemy health"],
	["other", "wait", "počkej (s)", "wait (s)"],
	["other", "print", "vypiš", "print"],
	["other", "vec2", "bod nebo směr", "point or direction"],
]
const GROUP_NAMES := {"me": ["me", "me"], "world": ["world", "world"], "enemy": ["enemy", "enemy"], "other": ["další", "other"]}

var id := "cpp"
var label := "C++"
var comment := "//"            ## začátek komentáře do konce řádku
var starter := ""              ## první kouzlo nové hry
var empty_spell := ""
var build := ""                ## výchozí build()
var extension := "cpp"         ## přípona exportovaného grimoáru
var profile := {}

static var _all := {}
static var _data := {}


static func valid_id(language_id: Variant) -> String:
	return str(language_id) if str(language_id) in IDS else "cpp"


static func of(language_id: String) -> CodeLanguage:
	var key := valid_id(language_id)
	if not _all.has(key):
		var language := CodeLanguage.new()
		language._setup(key)
		_all[key] = language
	return _all[key]


## Jazyky s hotovým obsahem, které nabízí nová hra.
static func playable() -> Array:
	return IDS.filter(func(id): return id in ["cpp", "python"] or FileAccess.file_exists("%s%s/quests.json" % [DIR, id]))


## Jazyk rozehrané hry.
static func current() -> CodeLanguage:
	return of(GameState.coding_language)


## Jazyk úkolu; úkoly bez klíče code_language jsou v C++.
static func for_quest(q: Dictionary) -> CodeLanguage:
	return of(str(q.get("code_language", "cpp")))


func _setup(language_id: String) -> void:
	id = language_id
	profile = PROFILES[id].DATA
	label = profile.label
	comment = profile.comment
	extension = profile.extension
	starter = profile.starter
	empty_spell = profile.empty_spell
	build = profile.get("build", "")


func is_cpp() -> bool:
	return id == "cpp"


func runtime() -> RefCounted:
	return CppLiteRuntime.new() if is_cpp() else load(RUNTIMES[id]).new()


## Obsah jazyka z dat (quests, curriculum, prologue…). C++ má vlastní původní soubory.
func data(kind: String) -> Variant:
	var path: String = PYTHON_FILES[kind] if id == "python" else "%s%s/%s.json" % [DIR, id, kind]
	if not _data.has(path):
		_data[path] = JSON.parse_string(FileAccess.get_file_as_string(path))
	return _data[path]


func has_data(kind: String) -> bool:
	return id not in ["cpp", "python"] and FileAccess.file_exists("%s%s/%s.json" % [DIR, id, kind])


## Příběh, který s jazykem hráč zažije (nová hra). Každý další jazyk má vlastní cech (D-269).
func story() -> String:
	var cs := Loc.language == "cs"
	var guild: Variant = data("field_quests").guild if has_data("field_quests") else null
	if guild == null:
		return "Příběh: původní dobrodružství CodeMage. Každý další jazyk má vlastní úkoly, lidi i příběh." if cs else \
			"Story: the original CodeMage adventure. Every other language has its own quests, people and story."
	return ("Příběh: %s. %s" if cs else "Story: %s. %s") % [guild.name[Loc.language], guild.about[Loc.language]]


func curriculum() -> Dictionary:
	return data("curriculum")


## Zápis elementu ("Fire") v kódu.
func element(enum_name: String) -> String:
	return str(profile.element) % _constant(enum_name)


## Zápis události prstenu ("SHIELD_BLOCK") v kódu.
func event(enum_name: String) -> String:
	return str(profile.event) % _constant(enum_name)


## Konstanta podle zvyku jazyka: ShieldBlock, SHIELD_BLOCK nebo shield_block.
func _constant(enum_name: String) -> String:
	var snake := enum_name.to_snake_case()
	return snake.to_pascal_case() if profile.get("pascal_constants", false) else (snake if profile.get("lower_constants", false) else snake.to_upper())


## Hláška, že kódu chybí vstupní funkce ("cast", "build").
func missing(entry: String) -> String:
	var signature: String = profile.signatures.get(entry, entry)
	return ("chybí %s" if Loc.language == "cs" else "missing %s") % signature


## Hláška k úkolu, jehož kód nemá vstupní funkci. Jazyk bez funkcí má v profilu vlastní.
func missing_entry(entry: String) -> String:
	var cs := Loc.language == "cs"
	return profile.get("no_entry_cs" if cs else "no_entry_en", ("Chybí funkce %s." if cs else "Function %s is missing.") % entry)


## Háček výbavy {signature, sample, empty}; prázdný slovník = slot kód nemá nebo platí šablona C++.
func hook(slot: String) -> Dictionary:
	return profile.get("hooks", {}).get(slot, {})


## Přepíše název funkce podle zvyku jazyka (C# píše Unlock).
func function_name(name: String) -> String:
	return name.to_pascal_case() if id == "csharp" else name


## Malá úloha ze světa (zámek truhly, obelisk): funkce celých čísel, která zatím vrací result.
## cases = [[argumenty], výsledek] nebo [[argumenty], výsledek, viditelný].
func puzzle(entry: String, params: Array, cases: Array, result := "0") -> Dictionary:
	var tests: Array = []
	for case in cases:
		var visible: bool = case[2] if case.size() > 2 else true
		tests.append({"tables": {"vstup": {"columns": params, "rows": [case[0]]}}, "args": case[0], "expect": [[case[1]]], "visible": visible}
			if id == "sql" else {"args": case[0], "expect": case[1], "visible": visible})
	var typed: Array = params.map(func(name): return str(profile.parameter) % name)
	return {"entry": function_name(entry), "code_language": id, "tests": tests,
		"template": str(profile.stub).format({"name": function_name(entry), "params": ", ".join(typed), "result": result})}


## Jeden vstup výzvy Režimu Mistra v podobě, jakou jazyk čeká: C dostane za každé pole jeho délku, SQL tabulky.
func master_case(challenge: Dictionary, args: Array) -> Dictionary:
	if id == "c":
		var sized: Array = []
		for value in args:
			sized.append(value)
			if value is Array:
				sized.append(value.size())
		return {"args": sized}
	if id == "sql":
		var tables := {}
		var names: Array = challenge.inputs
		var single := {"columns": [], "rows": [[]]}   # jednotlivá čísla a texty sdílí tabulku vstup
		for i in names.size():
			if args[i] is Array:
				var rows: Array = []
				for at in args[i].size():
					rows.append([at + 1, args[i][at]])
				tables[names[i]] = {"columns": ["poradi", "hodnota"], "rows": rows}
			else:
				single.columns.append(names[i])
				single.rows[0].append(args[i])
		if not single.columns.is_empty():
			tables.vstup = single
		return {"args": [], "tables": tables}
	return {"args": args}


## Kód bez komentářů a textů, pro kontrolu použitých konstrukcí.
func without_comments(code: String) -> String:
	var strings := "'(?:[^'\\\\\\n]|\\\\.)*'|\"(?:[^\"\\\\\\n]|\\\\.)*\""
	return RegEx.create_from_string("%s|/\\*[\\s\\S]*?\\*/|%s[^\\n]*" % [strings, comment]).sub(code, " ", true)


## Řádky přehledu herního API: [skupina, vkládaný kód, popis].
func command_reference() -> Array:
	var out: Array = []
	var cs := Loc.language == "cs"
	for row in API_ROWS:
		if profile.api.has(row[1]):
			out.append([GROUP_NAMES[row[0]][0 if cs else 1], profile.api[row[1]], row[2 if cs else 3]])
	return out


## Našeptávání: co může následovat za rozepsaným řádkem.
func completions(line: String) -> Array:
	var word := RegEx.create_from_string("[\\w.]*$").search(line).get_string()
	var prefix: String = str(profile.element).get_slice("%s", 0)
	if prefix != "" and word.begins_with(prefix):
		var elements: Array = []
		for i in Skills.data.elements.size():
			if Skills.knows_element(i):
				elements.append(element(str(Skills.data.elements[i].enum)).trim_prefix(word.left(word.rfind(".") + 1)))
		return elements
	var out: Array = []
	var object := word.left(word.rfind(".") + 1)
	for call: String in profile.api.values():
		var name := call.get_slice("(", 0)
		if object == name.left(name.rfind(".") + 1):
			out.append(name.trim_prefix(object) + ("()" if call.contains("()") else ("(" if call.contains("(") else "")))
	return out if object != "" else out + Array(profile.keywords)
