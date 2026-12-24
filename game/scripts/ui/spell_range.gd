extends GameWindow
## Izolovaný suchý běh dvou verzí kouzla proti stejnému terči.

const MAX_RANGE := Projectile.SPEED * Projectile.LIFETIME
const TARGET_RADIUS := 0.55


class RangeLane extends Control:
	var distance := 6.0
	var second := false
	var paths: Array = []

	func _draw() -> void:
		var origin := Vector2(12.0, size.y * 0.5)
		var unit := (size.x - 24.0) / 32.0
		draw_line(origin, origin + Vector2(32.0 * unit, 0), UiTheme.LINE, 2.0)
		for p in paths:
			var end: Vector2 = p.end
			var finish := origin + Vector2(end.y, end.x * 0.3) * unit
			finish = finish.clamp(Vector2(2.0, 3.0), size - Vector2(2.0, 3.0))
			var color: Color = Skills.element_color(p.element)
			draw_line(origin, finish, color, 3.0 if p.hit else 1.0, true)
		if second:
			draw_arc(origin + Vector2((distance + 2.0) * unit, 2.0 * 0.3 * unit), 6.0, 0.0, TAU, 14, Color("#ffd086"), 2.0, true)
		draw_circle(origin, 4.0, Color("#f0ca78"))
		draw_arc(origin + Vector2(distance * unit, 0), 6.0, 0.0, TAU, 14, Color.WHITE, 2.0, true)


var _distance: SpinBox
var _resistance: SpinBox
var _mana: SpinBox
var _second: CheckBox
var _lanes: Array[Label] = []
var _drawings: Array[RangeLane] = []
var _codes: Array[String] = ["", ""]
var _slot := 0
var _field_example := false
var _copy_example: Button


func _init() -> void:
	var cs := Loc.language == "cs"
	super("Kouzelnická střelnice" if cs else "Spell practice range", "book", Vector2(880, 640))
	pauses = false
	var settings := HFlowContainer.new()
	settings.add_theme_constant_override("h_separation", 14)
	settings.add_theme_constant_override("v_separation", 10)
	body.add_child(settings)
	_distance = _setting(settings, "Vzdálenost (m)" if cs else "Distance (m)", 1, 30, 6)
	_resistance = _setting(settings, "Odolnost (%)" if cs else "Resistance (%)", 0, 100, 0)
	_mana = _setting(settings, "Startovní mana" if cs else "Starting mana", 0, 300, 100)
	_second = CheckBox.new()
	_second.text = "Druhý terč" if cs else "Second target"
	_second.toggled.connect(func(_value): _refresh())
	settings.add_child(_second)
	for i in 2:
		var lane := label("")
		lane.add_theme_color_override("font_color", UiTheme.ACCENT if i == 0 else UiTheme.TEXT)
		body.add_child(lane)
		_lanes.append(lane)
		var drawing := RangeLane.new()
		drawing.custom_minimum_size.y = 52.0
		body.add_child(drawing)
		_drawings.append(drawing)
	body.add_child(label("Zkouška ukazuje přímé střely a základní poškození na nehybném terči. Stav postavy se nemění." if cs else "This tests direct shots and base damage against a stationary target. Your character's state is unchanged."))
	body.get_child(body.get_child_count() - 1).add_theme_color_override("font_color", UiTheme.DIM)
	_copy_example = Button.new()
	_copy_example.text = "Zkopírovat kód příkladu" if cs else "Copy example code"
	_copy_example.pressed.connect(func():
		DisplayServer.clipboard_set(_codes[0])
		_copy_example.text = "Kód zkopírován" if Loc.language == "cs" else "Code copied")
	var actions := HBoxContainer.new()
	actions.alignment = BoxContainer.ALIGNMENT_END
	actions.add_theme_constant_override("separation", 12)
	body.add_child(actions)
	actions.add_child(_copy_example)
	var exit := Button.new()
	exit.text = "Zpět do grimoáru" if cs else "Back to grimoire"
	exit.pressed.connect(close)
	actions.add_child(exit)


func _ready() -> void:
	super()
	panel.minimum_size_changed.connect(_fit_window, CONNECT_DEFERRED)


func _fit_window() -> void:
	var available := (get_viewport_rect().size - Vector2(26.0, 26.0)).max(Vector2.ONE)
	var target := win_size.max(panel.get_combined_minimum_size())
	var scale_factor := minf(1.0, minf(available.x / target.x, available.y / target.y))
	panel.pivot_offset = target * 0.5
	panel.scale = Vector2.ONE * scale_factor
	Hud.place(panel, Control.PRESET_CENTER, -target * 0.5, target)


func _setting(parent: Container, caption: String, low: int, high: int, initial: int) -> SpinBox:
	var field := VBoxContainer.new()
	field.custom_minimum_size.x = 240.0
	parent.add_child(field)
	field.add_child(label(caption))
	var input := SpinBox.new()
	input.custom_minimum_size.x = 120.0
	input.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	input.min_value = low
	input.max_value = high
	input.set_value_no_signal(initial)
	input.value_changed.connect(func(_value): _refresh())
	field.add_child(input)
	return input


func begin(current: String, saved: String, slot: int, field_example := false) -> void:
	_field_example = field_example
	_copy_example.visible = field_example
	_copy_example.text = "Zkopírovat kód příkladu" if Loc.language == "cs" else "Copy example code"
	_codes = [current, saved]
	_slot = slot
	_refresh()
	open()
	_distance.get_line_edit().grab_focus()


func _refresh() -> void:
	var cs := Loc.language == "cs"
	var names := ["Rozpracované kouzlo", "Uložené kouzlo"] if cs else ["Draft spell", "Saved spell"]
	if _field_example:
		names[0] = "Příklad z terénní zkoušky" if cs else "Field trial example"
	for i in 2:
		var result := measure(_codes[i], _slot, _distance.value, int(_resistance.value), int(_mana.value), _second.button_pressed)
		var outcome := str(result.get("message", ""))
		if result.has("hits"):
			outcome = ("%d/%d zásahů · Přímé poškození %d · Mana %d/%d · Seslání %.2f s" if cs else "%d/%d hits · Direct damage %d · Mana %d/%d · Cast %.2f s") % [
				result.hits, result.shots, result.damage, result.cost, int(_mana.value), result.cast_time]
		if _second.button_pressed and result.has("hits"):
			outcome += (" · Terč A: %d / terč B: %d" if cs else " · Target A: %d / target B: %d") % [result.first, result.second]
		_drawings[i].second = _second.button_pressed
		_drawings[i].paths = result.get("paths", [])
		_drawings[i].distance = _distance.value
		_drawings[i].queue_redraw()
		_lanes[i].text = names[i] + "\n" + outcome


static func measure(code: String, slot: int, distance: float, resistance: int, mana: int, second := false) -> Dictionary:
	var cs := Loc.language == "cs"
	var runtime = GameState.code_runtime()
	var compiled: Dictionary = runtime.compile(code, GameState.feature_flags(), GameState.language)
	if not compiled.ok or not runtime.has_function("cast"):
		return {"message": "Chybí funkční kouzlo." if cs else "No working spell."}
	if compiled.statements > GameState.wand_statement_limit():
		return {"message": "Kód přesahuje limit příkazů hůlky." if cs else "The code exceeds the wand's statement limit."}
	var host := SpellHost.new(null)
	host.dry = true
	host.practice = {"distance": distance, "mana": mana, "second": second}
	runtime.set_host(host.call_api)
	var run: Dictionary = runtime.run("cast", [1, Entities.WORLD_ID], {"seed": 1, "max_steps": 100000})
	if not run.ok:
		return {"message": run.errors[0].message if not run.errors.is_empty() else run.error_kind}
	if host.power_was_limited:
		return {"message": host.power_limit_message()}
	var type := SpellRules.classify(run.stats, GameState.language_phase, GameState.flags)
	var invalid := SpellRules.validate(type, run.stats)
	if not invalid.is_empty():
		return {"message": invalid}
	var types := SpellRules.slot_types(GameState.wand_tier)
	if slot >= types.size() or not SpellRules.slot_allows(types[slot], type):
		return {"message": "Kouzlo nepatří do tohoto slotu." if cs else "This spell does not fit the slot."}
	var cost := SpellRules.mana_cost(host.actions, run.steps)
	if Skills.has("arcane_focus"):
		cost = maxi(1, roundi(cost * (1.0 - float(Skills.param("arcane_focus", "mana", 0.0)))))
	if cost > mana:
		return {"message": ("Nedostatek many. Potřebuješ %d, startuješ s %d." if cs else "Insufficient mana. Need %d, starting with %d.") % [cost, mana]}
	var target := Vector2(0, distance)
	var result := {"hits": 0, "first": 0, "second": 0, "shots": 0, "damage": 0, "cost": cost, "cast_time": float(Balance.spells.types[type].cast_time), "paths": []}
	var multiplier := SpellRules.multiplier(type) * Balance.magic_scale(GameState.magic())
	for action in host.actions:
		if action.type != "shoot":
			continue
		var element := int(action.args[0])
		if not Skills.knows_element(element):
			return {"message": ("Element %s ještě neovládáš." if cs else "Element %s is still locked.") % Skills.element_name(element)}
		result.shots += 1
		var direction: Vector2 = action.args[1]
		var reach := MAX_RANGE
		if element == 6:
			reach *= float(Skills.param("wind_tornado", "speed_mult", 1.0))
		if action.args.size() > 3 and float(action.args[3]) > 0.0:
			reach = float(action.args[3])
		var closest := Geometry2D.get_closest_point_to_segment(target, Vector2.ZERO, direction * reach)
		var hit := closest.distance_to(target) <= TARGET_RADIUS
		if hit:
			result.first += 1
		elif second:
			var alternate := Vector2(2.0, distance + 2.0)
			closest = Geometry2D.get_closest_point_to_segment(alternate, Vector2.ZERO, direction * reach)
			hit = closest.distance_to(alternate) <= TARGET_RADIUS
			if hit:
				result.second += 1
		result.paths.append({"end": closest if hit else direction * minf(reach, 32.0), "element": element, "hit": hit})
		if hit:
			result.hits += 1
			var power := roundi(int(action.args[2]) * multiplier)
			result.damage += maxi(0, roundi(power * (1.0 - resistance / 100.0)))
	return result
