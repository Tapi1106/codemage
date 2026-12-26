extends GutTest
## Kouzla bossů r1 až r9 zkoušejí látku své oblasti ve všech jazycích: samotná změna cíle k odrazu nestačí.

const Solutions := preload("res://tests/boss_spell_solutions.gd")
const LANGUAGES := ["cpp", "python", "javascript", "csharp", "java", "c", "sql"]
const PLAYER := 1
const BOSS := 2
## Kde všude je v programu cíl na hráči (parametr nebo proměnná s ním, bez jejich deklarací)
const PLAYER_TOKENS := {
	"cpp": "\\bt\\b(?!, Target)", "c": "\\bt\\b(?!, Target)", "python": "\\bt\\b(?!, strazce)|(?<=: )target\\b", "javascript": "\\bt\\b(?!, strazce)",
	"csharp": "(?<!Target )\\b(cil|smer)\\b", "java": "(?<!Target )\\b(t|cil)\\b", "sql": "'player'",
}

var _language := ""


func before_each() -> void:
	_language = GameState.coding_language


func after_each() -> void:
	GameState.coding_language = _language


func _run(spell: BossSpellDef, code: String) -> Dictionary:
	return spell.evaluate(code, PLAYER, Solutions.host(BOSS), BOSS)


func _reflects(result: Dictionary) -> bool:
	return result.ok and int(result.spell.target) == BOSS and BossProjectile.broken_reason(result.spell) == ""


## Zavolá check(kouzlo, jazyk, popis) pro každé kouzlo bosse v každém jazyce.
func _each_spell(check: Callable) -> void:
	var count := 0
	for language: String in LANGUAGES:
		GameState.coding_language = language
		for file in DirAccess.get_files_at("res://data/boss_spells"):
			if file.begins_with("r") and file.ends_with(".json"):
				var spell := BossSpellDef.load_def(file.get_basename())
				assert_eq(spell.language.id, language)
				check.call(spell, language, "%s %s" % [language, spell.id])
				count += 1
	assert_eq(count, LANGUAGES.size() * Solutions.all().size(), "každé kouzlo má vzorové řešení")


func test_untouched_spell_hits_the_player() -> void:
	_each_spell(func(spell: BossSpellDef, _language_id: String, name: String) -> void:
		var result := _run(spell, spell.source)
		assert_true(result.ok, "%s: %s" % [name, result.get("message", "")])
		if result.ok:
			assert_eq(int(result.spell.target), PLAYER, name)
			assert_eq(BossProjectile.broken_reason(result.spell), "", name)
		var plain := BossSpellDef.unmarked(spell.source)      # tenhle kód vidí Kouzelník a Arcimág
		assert_false(plain.contains("[EDIT]"), name)
		assert_eq(spell.hack_points_used(plain), 0, name + ": schované značky nestojí body")
		assert_eq(_run(spell, plain), result, name + ": bez značek dělá totéž"))


func test_changing_only_the_target_never_reflects() -> void:
	_each_spell(func(spell: BossSpellDef, language: String, name: String) -> void:
		var caster := "'guardian'" if language == "sql" else "strazce"
		var plain := RegEx.create_from_string(spell.language.comment + ".*").sub(spell.source, "", true)
		var places := RegEx.create_from_string(PLAYER_TOKENS[language]).search_all(plain)
		assert_gt(places.size(), 1, name + ": cíl i pojistka")
		assert_lt(places.size(), 7, name)
		for chosen in range(1, 1 << places.size()):       # každé místo zvlášť i všechny jejich kombinace
			var code := plain
			for i in range(places.size() - 1, -1, -1):
				if chosen & (1 << i):
					code = code.substr(0, places[i].get_start()) + caster + code.substr(places[i].get_end())
			var result := _run(spell, code)
			assert_ne(result.get("error_kind", ""), "compile", "%s: %s" % [name, result.get("message", "")])
			assert_false(_reflects(result), "%s: odraz jen změnou cíle\n%s" % [name, code]))


func test_model_solutions_reflect_within_hack_points() -> void:
	_each_spell(func(spell: BossSpellDef, language: String, name: String) -> void:
		var points := int(spell.meta.hack_points)
		assert_lte(points, 3, name)
		var cheapest := 99
		var solutions: Array = Solutions.of(spell.id, language).reflect
		for i in solutions.size():
			var fixed := Solutions.apply(spell.source, solutions[i])
			assert_ne(fixed, "", "%s: úprava %d v kódu nesedí" % [name, i])
			assert_false(_reflects(_run(spell, fixed)), name + ": bez změny cíle se nic neodrazí")
			var solved := Solutions.solve(spell.source, spell.id, language, i)
			var result := _run(spell, solved)
			assert_true(_reflects(result), "%s: řešení %d neodráží %s" % [name, i, result])
			assert_true(_reflects(_run(spell, Solutions.solve(BossSpellDef.unmarked(spell.source), spell.id, language, i))), name + ": řešení bez značek")
			var cost := spell.hack_points_used(solved)
			cheapest = mini(cheapest, cost)
			assert_lte(cost, points, "%s: řešení %d stojí %d" % [name, i, cost])
		assert_true(spell.respects_locks(Solutions.solve(spell.source, spell.id, language)), name + ": značky [EDIT] ukazují na řešení")
		assert_lte(cheapest, 2, name + ": Arcimág má o bod méně"))


func test_every_spell_can_be_cancelled() -> void:
	_each_spell(func(spell: BossSpellDef, language: String, name: String) -> void:
		var code := Solutions.cancel(spell.source, spell.id, language)
		assert_ne(code, "", name + ": úprava v kódu nesedí")
		assert_lte(spell.hack_points_used(code), int(spell.meta.hack_points), name)
		var result := _run(spell, code)
		if result.ok:
			assert_ne(BossProjectile.broken_reason(result.spell), "", name + ": kouzlo se nezrušilo")
		else:
			assert_false(result.error_kind in BossProjectile.BACKFIRE, "%s: vybuchlo hráči v ruce, %s" % [name, result.message]))
