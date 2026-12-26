extends RefCounted
## Vzorová řešení kouzel bossů r1 až r9 pro testy. Data: {kouzlo: {jazyk nebo "*": {reflect: [úpravy, …], cancel: úpravy}}},
## úprava je [co najít, čím nahradit] a mění první výskyt. Změnu cíle k úpravám reflect přidá solve().

const DATA := "res://tests/boss_spell_solutions.json"
const TARGET := {
	"cpp": ["s.target = t;", "s.target = strazce;"],
	"c": ["s.target = t;", "s.target = strazce;"],
	"python": ["target = t", "target = strazce"],
	"javascript": ["target: t,", "target: strazce,"],
	"csharp": ["Target smer = cil;", "Target smer = strazce;"],
	"java": ["Target cil = t;", "Target cil = strazce;"],
	"sql": ["SET target = 'player'", "SET target = 'guardian'"],
}
static var _all := {}


static func all() -> Dictionary:
	if _all.is_empty():
		_all = JSON.parse_string(FileAccess.get_file_as_string(DATA))
	return _all


static func of(id: String, language := "cpp") -> Dictionary:
	var spell: Dictionary = all()[id]
	return spell.get(language, spell["*"])


## Provede úpravy. Když některá v kódu nesedí, vrátí prázdný text, ať test nemlčí.
static func apply(code: String, edits: Array) -> String:
	for edit: Array in edits:
		var at := code.find(edit[0])
		if at < 0:
			return ""
		code = code.substr(0, at) + str(edit[1]) + code.substr(at + str(edit[0]).length())
	return code


static func retarget(code: String, language := "cpp") -> String:
	return apply(code, [TARGET[language]])


## Oprava tématu i cíle: takhle kouzlo odrazí hráč, který látku umí.
static func solve(code: String, id: String, language := "cpp", variant := 0) -> String:
	return retarget(apply(code, of(id, language).reflect[variant]), language)


static func cancel(code: String, id: String, language := "cpp") -> String:
	return apply(code, of(id, language).cancel)


## Hostitel, který pojistce v C++ odpoví, jestli cíl je boss.
static func host(caster_id: int) -> Callable:
	return func(function: String, args: Array) -> Variant:
		return int(args[0]) == caster_id if function == "Target.isBoss" else null
