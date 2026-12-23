extends GutTest
## Žádná stavba světa nesmí viset nad terénem (ani nad hrubým terénem dálky) a základy musí mít rezervu.
## Podrobný výpis se souřadnicemi: tools/foundation_check.gd.

const Survey = preload("res://tests/foundation_survey.gd")
const SHOWN := 10

var survey: RefCounted


func before_all() -> void:
	survey = Survey.new()
	survey.run()


func _assert_none(cat: String) -> void:
	var list: Array = survey.of(cat)
	var lines := PackedStringArray()
	for i in mini(SHOWN, list.size()):
		lines.append(Survey.line(list[i]))
	assert_eq(list.size(), 0, "%s\n%s" % [Survey.TITLES[cat], "\n".join(lines)])


func test_world_was_surveyed() -> void:
	assert_gt(survey.instances, 1000, "kontrola nenašla stavby světa")


func test_no_gaps_under_structures() -> void:
	_assert_none("a")


func test_foundations_keep_reserve_below_terrain() -> void:
	_assert_none("b")


func test_no_gaps_on_far_terrain() -> void:
	_assert_none("e")


func test_every_fixed_model_has_deep_foundation() -> void:
	var shallow := PackedStringArray()
	for file in DirAccess.get_files_at("res://assets/models"):
		if not file.ends_with(".glb.import"):
			continue
		var model := file.trim_suffix(".glb.import")
		if survey.is_loose(model):
			continue
		var lowest: float = survey.model_info(model).lowest
		if lowest > -Survey.required_depth(model):
			shallow.append("%s: %.2f (chce %.1f)" % [model, lowest, -Survey.required_depth(model)])
	assert_eq(shallow.size(), 0, "modely s mělkým základem:\n" + "\n".join(shallow))
