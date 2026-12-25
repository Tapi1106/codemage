extends GutTest
## Krabičky proměnných: dlouhá hodnota neroztáhne okno a posuvník se nerozkmitá.


func _panel(width: float) -> Node:
	var panel: Control = load("res://scripts/ui/variables_panel.gd").new()
	add_child_autofree(panel)
	panel.size = Vector2(width, 84)
	return panel


func test_long_value_does_not_stretch_the_window() -> void:
	var panel := _panel(700)
	var long := "Erb {barva: \"modrý\", vyveseno: 1} ".repeat(20)
	panel.set_trace([{"name": "this", "type": "Erb", "value": long}, {"name": "this", "type": "Erb", "value": long + "2"}, {"name": "this", "type": "Erb", "value": long + "3"}])
	await wait_process_frames(3)
	assert_lt(panel.get_combined_minimum_size().x, 1000.0)
	assert_eq(panel.value_of("this"), long + "3", "celá hodnota zůstává k dispozici")


## Dřív se lišta u některých šířek ukazovala a schovávala donekonečna a hra spadla na plnou frontu volání.
func test_boxes_settle_at_every_width() -> void:
	var trace := []
	for i in 14:
		trace.append({"name": "promenna%d" % i, "type": "int", "value": str(i * 1000)})
	for count in range(1, 15):
		var panel := _panel(300)
		panel.set_trace(trace.slice(0, count))
		for width in range(300, 900, 25):
			panel.size.x = width
			await wait_process_frames(1)
		assert_true(panel.is_inside_tree())
