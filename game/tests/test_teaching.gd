extends GutTest
## D-155 až D-163: minilekce, nápověda „kde hledat“, zlatá okénka v 1. regionu, scénka výsledku,
## rada po neúspěchu, opakování a kódový souboj na nástěnce, Kniha mých kouzel.

const Village := preload("res://scenes/main/village.tscn")

## Herní print a Element pro skutečný kompilátor. lekce() vypíše výsledek stejně jako Lessons.run_example.
const REAL_PRELUDE := """#include <algorithm>
#include <cmath>
#include <iostream>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <set>
#include <stdexcept>
#include <string>
#include <type_traits>
#include <vector>
enum class Element { Fire, Ice, Lightning, Earth, Arcane };
template <class T> void print(const T& x) { std::cout << std::boolalpha << x << "\\n"; }
template <class F> void lekce(F f) {
    using R = decltype(f());
    if constexpr (std::is_void_v<R>) f();
    else {
        R r = f();
        std::cout << std::boolalpha << r;
        if constexpr (std::is_same_v<R, double>) if (r == std::floor(r)) std::cout << ".0";
        std::cout << "\\n";
    }
    std::cout << "@@\\n";
}
"""


func before_each() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()


func after_all() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()


func test_every_lesson_example_runs_and_question_is_valid() -> void:
	var lessons: Dictionary = Lessons.data().lessons
	assert_gte(lessons.size(), 20)
	for c in lessons:
		var l: Dictionary = lessons[c]
		var r := Lessons.run_example(c, l.example.get("start", 0))
		assert_true(r.ok, "%s: příklad běží (%s)" % [c, r.text])
		assert_ne(str(r.text), "", c)
		assert_between(int(l.question.correct), 0, l.question.options.size() - 1, c)
		assert_ne(Lessons.tip(c), "", c)


func test_every_cpp_concept_has_its_own_complete_lesson() -> void:
	var mistakes := {}
	for c in Knowledge.concepts:
		var l: Dictionary = Lessons.data().lessons.get(c.id, {})
		assert_false(l.is_empty(), c.id + ": pojem nemá lekci")
		if l.is_empty():
			continue
		for lang in ["cs", "en"]:
			for text in [l.text, l.tip, l.mistake, l.example.note, l.question.q, l.question.why]:
				assert_ne(str(text.get(lang, "")), "", "%s: chybí text (%s)" % [c.id, lang])
			assert_false(mistakes.has(l.mistake[lang]), c.id + ": chyba se opakuje")
			mistakes[l.mistake[lang]] = true
		if int(c.act) == 1:
			assert_true(Lessons.is_live(c.id), c.id + ": příklad 1. dějství běží ve hře")
			var region := int(c.region) if str(c.region).is_valid_int() else 9
			if c.id != "raii":   # poprvé v 9. oblasti, potřebuje třídy
				assert_eq(int(l.example.phase), mini(region, 8), c.id + ": fáze podle oblasti")


## Příklady 1. dějství dají ve skutečném C++ totéž co ve hře.
func test_live_examples_match_real_cpp() -> void:
	var compiler := Quests.native_compiler()
	if compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	var source := REAL_PRELUDE
	var calls := ""
	var expected: Array = []
	var ids: Array = []
	for id in Lessons.data().lessons:
		if not Lessons.is_live(id):
			continue
		var ex: Dictionary = Lessons.lesson(id).example
		var code := str(ex.code).replace("{v}", str(int(ex.start)))
		var shown := str(Lessons.run_example(id, ex.start).text)
		if code.contains("int main()"):
			_assert_program(compiler, id, {"main.cpp": code}, str(ex.stdin).replace("{v}", str(int(ex.start))), shown)
			continue
		source += "namespace l_%s {\n%s}\n" % [id, code]
		calls += "    lekce([] { return l_%s::%s(); });\n" % [id, ex.entry]
		ids.append(id)
		expected.append(shown)
	var built := _build(compiler, {"main.cpp": source + "int main() {\n" + calls + "}\n"})
	assert_true(built.ok, built.output)
	if not built.ok:
		return
	var parts: PackedStringArray = CompilerBackend.run(built.exe).stdout.split("@@\n", false)
	assert_eq(parts.size(), ids.size())
	for i in mini(parts.size(), ids.size()):
		assert_eq(parts[i].strip_edges(), expected[i], ids[i])


## Programy 2. dějství hra nespouští, proto jejich uvedený výstup hlídá skutečný kompilátor. Bez jediného varování.
func test_native_examples_print_the_shown_output() -> void:
	var compiler := Quests.native_compiler()
	if compiler.is_empty():
		pending("v počítači není kompilátor C++")
		return
	for id in Lessons.data().lessons:
		if Lessons.is_live(id):
			continue
		var ex: Dictionary = Lessons.lesson(id).example
		_assert_program(compiler, id, Quests.native_files(ex, str(ex.code)), str(ex.get("stdin", "")), str(ex.output))


func _build(compiler: Dictionary, files: Dictionary) -> Dictionary:
	return CompilerBackend.compile(compiler, CompilerBackend.write_project("test_lekce", files), CompilerBackend.exe_path("test_lekce"))


func _assert_program(compiler: Dictionary, id: String, files: Dictionary, stdin_text: String, shown: String) -> void:
	var built := _build(compiler, files)
	assert_true(built.ok, "%s: %s" % [id, built.output])
	if not built.ok:
		return
	assert_false(str(built.output).contains("warning"), "%s: %s" % [id, built.output])
	var r := CompilerBackend.run(built.exe, stdin_text)
	var output := CompilerBackend.normalize_output(r.stdout)
	assert_eq(int(r.exit_code), 0, id)
	if files.has("doctest.h"):
		output = output.get_slice("\n", output.count("\n"))   # lekce ukazuje jen poslední řádek
	assert_eq(output, shown, id)


func test_native_and_program_quests_start_with_lesson() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest("r4_program")
	assert_eq(editor.lesson_panel.current(), "main_cout")
	assert_true(editor.lesson_panel.visible)
	assert_true(editor.lesson_panel._value.visible)
	editor.lesson_panel._value.value = 9
	assert_string_contains(editor.lesson_panel._result.text, "10", "číslo jde programu na vstup")
	editor.lesson_panel.finish()
	editor.close()
	editor.open_quest("r10_q02")
	assert_eq(editor.lesson_panel.concepts, ["cin"], "main_cout už hráč viděl")
	assert_false(editor.lesson_panel._value.visible, "program pro kompilátor se jen ukazuje")
	assert_string_contains(editor.lesson_panel._result.text, "Horkych peci: 2")
	assert_string_contains(editor.lesson_panel._try_label.text, "80 120 150")
	assert_string_contains(editor.lesson_panel._mistake.text, "eof()")
	editor.lesson_panel.finish()
	assert_true(editor._main.visible)
	editor.close()
	editor.open_quest("r10_q02")
	assert_false(editor.lesson_panel.visible, "podruhé už bez lekce")
	editor.close()


## Starší uložená hra: pojmy ze splněných úkolů hráč zná, i když k nim tehdy lekce nebyla.
func test_older_save_skips_lessons_of_finished_quests() -> void:
	assert_eq(Lessons.new_concepts(["compiler", "cin"]), ["compiler", "cin"])
	Quests.states["r10_kovarna"] = "done"
	assert_eq(Lessons.new_concepts(["compiler", "cin"]), ["cin"])
	Quests.states["r2_q11"] = "done"
	assert_eq(Lessons.new_concepts(["conditions"]), ["conditions"], "hack lekci neukazuje, takže ji nenahradí")


func test_lesson_fits_quest_window(size: Vector2i = use_parameters([Vector2i(1920, 1080), Vector2i(1280, 720), Vector2i(960, 600)])) -> void:
	var viewport := SubViewport.new()
	viewport.size = size
	add_child_autofree(viewport)
	var editor := QuestEditor.new()
	viewport.add_child(editor)
	editor.open_quest("r10_q02")
	for id in ["masterwork", "cmake", "virtual"]:
		editor.lesson_panel.start([id], "")
		await wait_process_frames(4)
		var screen := Rect2(Vector2.ZERO, Vector2(size)).grow(1.0)
		assert_true(screen.encloses(editor.panel.get_global_rect()), "%s %s: okno %s" % [size, id, editor.panel.get_global_rect()])
		assert_true(screen.encloses(editor.lesson_panel._next.get_global_rect()), "%s %s: tlačítko %s" % [size, id, editor.lesson_panel._next.get_global_rect()])
	editor.close()


func test_quest_with_new_concept_starts_with_lesson_once() -> void:
	var game: Node = Village.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var editor: QuestEditor = game.quest_editor
	Quests.start("r1_q04")
	editor.open_quest("r1_q04")
	assert_true(editor.lesson_panel.visible, "celočíselné dělení se nejdřív vysvětlí")
	assert_eq(editor.lesson_panel.current(), "integer_division")
	assert_true(editor.lesson_panel.answer(1), "správná odpověď: 4")
	editor.lesson_panel.finish()
	assert_false(editor.lesson_panel.visible)
	assert_true(GameState.flags.has("lesson:integer_division"))
	assert_true("integer_division" in GameState.codex, "Kodex se odemkne zdarma")
	editor.close()
	editor.open_quest("r1_q04")
	assert_false(editor.lesson_panel.visible, "podruhé už bez lekce")
	var code := editor.code_panel.editor
	code.add_theme_font_size_override("font_size", 48)
	editor._resize_quest_panel()
	await wait_process_frames(2)
	assert_eq(code.get_selected_text(), "x / 2")
	assert_gte(code.size.y, float(5 * code.get_line_height()))
	var field := code.get_rect_at_line_column(1, code.get_selection_from_column())
	assert_gte(field.position.y, 0)
	assert_lte(float(field.end.y), code.size.y)


func test_first_hint_points_to_line_and_explains() -> void:
	Quests.start("r1_q02")
	var hint := Quests.reveal_hint("r1_q02")
	assert_string_contains(hint, "řádek 2")
	assert_string_contains(hint, Lessons.tip("expressions"))
	assert_eq(Quests.hint_line(Quests.defs.r1_q02), 1)


func test_region1_uses_golden_boxes_and_showcase() -> void:
	var game: Node = Village.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	for c in ["expressions", "return", "variables"]:
		GameState.flags.append("lesson:" + c)
	var editor: QuestEditor = game.quest_editor
	Quests.start("r1_q02")
	editor.open_quest("r1_q02")
	assert_true(editor.code_panel.has_template(), "ve vesnici jen zlatá okénka")
	assert_false(editor.code_panel.type_text("void x() {}"), "zamčený zbytek funkce nejde přepsat")
	editor.code_panel.set_hole(0, "kusy + zaKus")
	var bad := editor.run_tests()
	assert_false(bad.passed)
	editor.run_tests()
	var text := editor.format_results(editor.last_result)
	assert_string_contains(text, "Ve světě:", "scénka i při chybě")
	assert_string_contains(text, "Obchodník", "hláška zadavatele")
	assert_string_contains(text, "case:", "po druhém neúspěchu nabídne krokování")
	editor.code_panel.set_hole(0, "kusy * zaKus")
	var seen: Array = []
	editor.showcase_shown.connect(func(_g, t, _ok): seen.append(t))
	assert_true(editor.turn_in())
	assert_eq(seen.size(), 1)
	assert_string_contains(seen[0], "15 zl.")


func test_new_region1_quests_are_simple_and_required() -> void:
	assert_true("r1_q09" in Quests.defs.r1_main.requires)
	assert_true(Quests.evaluate("r1_q03", Quests.defs.r1_q03.solution).passed)
	assert_false(Quests.defs.r1_q03.get("features_required", []).has("conditions"), "průměr bez podmínek")
	assert_true(Quests.evaluate("r1_q06", Quests.defs.r1_q06.solution).passed)
	assert_true(Quests.evaluate("r1_q09", Quests.defs.r1_q09.solution).passed)
	assert_true(Quests.evaluate("r1_q09", "int pokladna(int jablka, int hrusky) {\n    return (3 * jablka + 4 * hrusky) % 3;\n}\n").passed,
		"i jiné řešení projde")


func test_review_and_duel_on_noticeboard() -> void:
	for c in ["variables", "expressions"]:
		Knowledge.on_quest_completed("x", [c], 0)
	Knowledge.clock += 10
	var t: Dictionary = Knowledge.templates.filter(func(x): return x.id == "ch_var_sum")[0]
	var rng := RandomNumberGenerator.new()
	var ch := Knowledge.instantiate(t, rng)
	assert_true(ch.review, "dávno použitý pojem → opakování")
	var gold := GameState.gold
	Knowledge.on_challenge_completed(ch)
	assert_eq(GameState.gold, gold + 15, "opakování dá bonus")
	var duel := Knowledge.make_duel(7)
	assert_false(duel.is_empty())
	assert_eq(float(duel.time_limit), Knowledge.DUEL_SECONDS)
	duel["in_time"] = true
	gold = GameState.gold
	Knowledge.on_challenge_completed(duel)
	assert_eq(GameState.gold, gold + Knowledge.DUEL_GOLD)


func test_spellbook_collects_working_spells() -> void:
	GameState.set_spell(1, "Moje střela", "void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 6);\n}\n")
	assert_true(GameState.spellbook.has("Moje střela"))
	GameState.set_spell(2, "Rozbité", "void cast(Mage& me, World& world) {\n    me.shoot(\n}\n")
	assert_false(GameState.spellbook.has("Rozbité"), "nefunkční kouzlo se nesbírá")
	assert_true(GameState.snapshot().spellbook.has("Moje střela"))
