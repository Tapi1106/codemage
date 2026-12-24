extends GutTest

const Runtime = preload("res://scripts/systems/lang/java_runtime.gd")


func test_smoke() -> void:
	var r := Runtime.new()
	var result := r.compile("int sum(int n) { int s = 0; for (int i=1; i<=n; ++i) s += i; return s; }")
	assert_true(result.ok,str(result))
	var value := r.run("sum",[5])
	assert_eq(value.value,15,str(value))


func test_compiler_examples() -> void:
	var cases = JSON.parse_string(FileAccess.get_file_as_string("res://tests/lang/java/programs.json"))
	assert_gte(cases.programs.size(),40)
	for example in cases.programs:
		var r := Runtime.new()
		var result := r.compile(example.code)
		var label: String = "java/" + example.name
		assert_true(result.ok,label + " " + str(result.diagnostics))
		if result.ok:
			var run := r.run("main",[])
			assert_true(run.ok,label + " " + str(run.errors))
			assert_eq(run.output,example.output,label)

