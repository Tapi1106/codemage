extends GutTest
## Integrace ve vlastní dočasné složce. Bez nástroje se konkrétní případ přeskočí.

const EXAMPLES := "res://tests/projects/outside/"
const SMALL := {
	"python":"print('ok')", "javascript":"console.log('ok')", "csharp":'System.Console.WriteLine("ok");',
	"java":'class Main { public static void main(String[] args) { System.out.println("ok"); } }',
	"c":'#include <stdio.h>\nint main(void) { puts("ok"); }', "cpp":'#include <iostream>\nint main() { std::cout << "ok"; }',
	"sql":"SELECT 'ok';",
}


func after_all() -> void:
	ProjectFiles.documents_override = ""
	GameState.new_game()


func test_check_button_runs_in_worker() -> void:
	GameState.new_game("python")
	if ProjectRunner.new("python", {}, true).detect().is_empty():
		pending("Python")
		return
	var temp := DirAccess.create_temp("CodeMageTest")
	ProjectFiles.documents_override = temp.get_current_dir()
	Quests.states.kniha_17 = "done"
	var files := ProjectFiles.sources("python", EXAMPLES + "python/zadani", true)
	ProjectFiles.save("python", "venku_zadani", files)
	var journal := Journal.new()
	add_child_autofree(journal)
	journal.refresh()
	journal.show_quest("venku_zadani")
	var panel := journal._outside
	panel._check.pressed.emit()
	assert_true(panel._check.disabled)
	await wait_until(func(): return panel._job == null, 20.0)
	assert_true(journal._detail.text.contains("Git · 0 / 5"), journal._detail.text)
	assert_eq(journal._detail.text.count("✓"), 6)
	assert_eq(Quests.state("venku_zadani"), "active")


func test_tool(lang = use_parameters(["cpp", "c", "python", "javascript", "csharp", "java", "sql"])) -> void:
	var runner := ProjectRunner.new(lang, {"id":"venku_vlastni", "tests":[{"input":"", "expect_output":"ok"}]}, true)
	var tool := runner.detect()
	if tool.is_empty():
		pending("Chybí nástroj pro " + lang)
		return
	gut.p(lang + " / " + tool.name)
	runner.exercise(tool, {ProjectFiles.MAIN[lang]:SMALL[lang]})
	assert_eq(runner.points.size(), 1, str(runner.points))
	assert_true(runner.points.all(func(p): return p.ok), str(runner.points))


func test_booking_and_persistence(lang = use_parameters(["cpp", "python", "javascript", "csharp"])) -> void:
	GameState.new_game(lang)
	var runner := ProjectRunner.new(lang, Quests.outside_task("venku_cizi"), true)
	var tool := runner.detect()
	if tool.is_empty():
		pending(lang)
		return
	var temp := DirAccess.create_temp("CodeMageTest")
	ProjectFiles.documents_override = temp.get_current_dir()
	ProjectFiles.create(lang, "venku_cizi")
	var path := ProjectFiles.folder(lang, "venku_cizi")
	assert_ne(ProjectFiles.read_text(path, "README.md"), "")
	runner.exercise(tool, ProjectFiles.sources(lang, path))
	assert_eq(runner.points.map(func(p): return p.ok), [true, true, false, false, false], str(runner.points))
	runner.points.clear()
	runner.exercise(tool, ProjectFiles.sources(lang, EXAMPLES + lang + "/cizi"))
	assert_true(runner.points.all(func(p): return p.ok), str(runner.points))
	var expenses := ProjectRunner.new(lang, Quests.outside_task("venku_zadani"), true)
	var files := ProjectFiles.sources(lang, EXAMPLES + lang + "/zadani", true)
	ProjectFiles.save(lang, "venku_zadani", files)
	var job := Thread.new()
	assert_eq(job.start(expenses.check), OK)
	var checks: Array = job.wait_to_finish()
	assert_eq(checks.filter(func(p): return not p.ok).size(), 1, str(checks))
	assert_true(checks[1].message.contains("Git"))
	assert_eq(DirAccess.get_files_at(ProjectFiles.folder(lang, "venku_zadani")).size(), files.size())


func test_ledger(lang = use_parameters(["python", "javascript", "cpp", "c", "java", "csharp", "sql"])) -> void:
	GameState.new_game(lang)
	var path := "res://tests/projects/%s/final.%s" % [lang, str(ProjectFiles.MAIN[lang]).get_extension()]
	if lang == "sql":
		path = "res://tests/projects/sql/step_17.sql"
	if not FileAccess.file_exists(path) or not Quests.defs.has("kniha_17"):
		pending("Chybí vzor " + lang)
		return
	Quests.states.kniha_17 = "done"
	var runner := ProjectRunner.new(lang, Quests.outside_task("venku_dilna"), true)
	var tool := runner.detect()
	if tool.is_empty():
		pending(lang)
		return
	runner.exercise(tool, ProjectFiles.split(lang, FileAccess.get_file_as_string(path)))
	assert_true(runner.points.all(func(p): return p.ok), str(runner.points.filter(func(p): return not p.ok)))


func test_limits() -> void:
	var runner := ProjectRunner.new("python", {"id":"venku_vlastni", "tests":[{"input":""}]}, true)
	var tool := runner.detect()
	if tool.is_empty():
		pending("Python")
		return
	runner.exercise(tool, {"main.py":"print('a' * 100000)"})
	assert_false(runner.points[0].ok)
	runner.points.clear()
	runner.exercise(tool, {"main.py":"while True: pass"})
	assert_false(runner.points[0].ok)
	assert_true(runner.points[0].message.contains("čas"), str(runner.points))


## C, Java a SQL nemají vzor evidence výdajů, zkouší se jen cizí program.
func test_booking_starters(lang = use_parameters(["c", "java", "sql"])) -> void:
	GameState.new_game(lang)
	var runner := ProjectRunner.new(lang, Quests.outside_task("venku_cizi"), true)
	var tool := runner.detect()
	if tool.is_empty():
		pending(lang)
		return
	var temp := DirAccess.create_temp("CodeMageTest")
	ProjectFiles.documents_override = temp.get_current_dir()
	ProjectFiles.create(lang, "venku_cizi")
	var path := ProjectFiles.folder(lang, "venku_cizi")
	assert_ne(ProjectFiles.read_text(path, "README.md"), "")
	runner.exercise(tool, ProjectFiles.sources(lang, path))
	assert_eq(runner.points.map(func(p): return p.ok), [true, true, false, false, false], str(runner.points))
	runner.points.clear()
	runner.exercise(tool, ProjectFiles.sources(lang, EXAMPLES + lang + "/cizi"))
	assert_true(runner.points.all(func(p): return p.ok), str(runner.points))
