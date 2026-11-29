extends GutTest
## Akceptační test M2: v konzoli napíšu `print(1+2);` a zobrazí se 3.

const ConsoleScene := preload("res://scenes/main/code_console.tscn")


func test_print_one_plus_two_shows_three() -> void:
	var console = ConsoleScene.instantiate()
	add_child_autofree(console)
	await wait_process_frames(1)
	console.set_code("print(1+2);")
	var result: Dictionary = console.run_code()
	assert_true(result.ok)
	assert_string_contains(console.get_console_text(), "\n3\n")


func test_syntax_error_is_shown_with_line() -> void:
	var console = ConsoleScene.instantiate()
	add_child_autofree(console)
	await wait_process_frames(1)
	console.set_code("int a = 5\nprint(a);")
	var result: Dictionary = console.run_code()
	assert_false(result.ok)
	assert_string_contains(console.get_console_text(), "řádek 1")
