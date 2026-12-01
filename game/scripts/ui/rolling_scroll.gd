extends Control
## Odkryje pergamen shora dolů. Spodní váleček sleduje hranu odkrytého papíru.

const ROLLER_HEIGHT := 8.0
const TRAVEL_TIME := 0.28

var _paper: Control
var _roller: Panel
var _paper_height := 0.0
var _reveal := 0.0
var _tween: Tween


func setup(paper: Control, open: bool, paper_height := 0.0) -> void:
	_paper = paper
	_paper_height = paper_height
	clip_contents = true
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_paper)
	_roller = Panel.new()
	_roller.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var style := StyleBoxFlat.new()
	style.bg_color = Color("#80502f")
	style.border_color = Color("#d4a266")
	style.set_border_width_all(1)
	style.set_corner_radius_all(4)
	_roller.add_theme_stylebox_override("panel", style)
	add_child(_roller)
	resized.connect(_layout)
	_paper.minimum_size_changed.connect(_layout)
	_set_reveal(1.0 if open else 0.0)


func roll(open: bool) -> void:
	if _tween:
		_tween.kill()
	var target := 1.0 if open else 0.0
	var travel := absf(target - _reveal)
	if is_zero_approx(travel):
		return
	_tween = create_tween()
	_tween.tween_method(_set_reveal, _reveal, target, TRAVEL_TIME * travel) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _set_reveal(value: float) -> void:
	_reveal = value
	visible = value > 0.0
	_layout()


func _layout() -> void:
	var paper_height := maxf(_paper_height, _paper.get_combined_minimum_size().y)
	_paper.size = Vector2(size.x, paper_height)
	var height := (paper_height + ROLLER_HEIGHT) * _reveal
	custom_minimum_size.y = height
	if not get_parent() is Container:
		size.y = height
	_roller.position.y = height - ROLLER_HEIGHT
	_roller.size = Vector2(size.x, ROLLER_HEIGHT)
