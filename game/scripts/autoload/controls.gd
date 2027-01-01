extends Node
## Registrace herních akcí (klávesnice + myš + gamepad). Přemapování se ukládá v nastavení (M6).

signal keyboard_changed

var _keyboard_overrides: Dictionary = {}

const DEFAULT_BINDINGS := {
	"move_left": [KEY_A, KEY_LEFT],
	"move_right": [KEY_D, KEY_RIGHT],
	"move_up": [KEY_W, KEY_UP],
	"move_down": [KEY_S, KEY_DOWN],
	"turn_left": [KEY_Q],            ## otáčení bez myši (D-298), gamepad má camera_left a camera_right
	"turn_right": [KEY_R],
	"dash": [KEY_SHIFT],
	"jump": [KEY_SPACE],
	"interact": [KEY_E, KEY_ENTER],
	"hack": [KEY_F],
	"open_editor": [KEY_TAB],
	"cast_1": [KEY_1, KEY_7],        ## 7 až 0 pro pravou ruku, levá zůstane na pohybu (D-298)
	"cast_2": [KEY_2, KEY_8],
	"cast_3": [KEY_3, KEY_9],
	"cast_4": [KEY_4, KEY_0],
	"potion_health": [KEY_H],
	"potion_mana": [KEY_G],
	"camera_left": [],
	"camera_right": [],
	"toggle_perspective": [KEY_V],
	"pause": [KEY_ESCAPE],
	"toggle_map": [KEY_M],
	"quest_log": [KEY_J],
	"guide_book": [KEY_B],
	"inventory": [KEY_I],
	"character_stats": [KEY_P],
	"knowledge": [KEY_K],
	"skills": [KEY_N],
	"quick_save": [KEY_F5],
	"quick_load": [KEY_F9],
}

const PAD_BUTTONS := {
	"dash": [JOY_BUTTON_B],
	"interact": [JOY_BUTTON_A],
	"hack": [JOY_BUTTON_Y],
	"open_editor": [JOY_BUTTON_BACK],
	"cast_1": [JOY_BUTTON_X],
	"cast_2": [JOY_BUTTON_RIGHT_SHOULDER],
	"cast_3": [JOY_BUTTON_LEFT_SHOULDER],
	"camera_left": [JOY_BUTTON_DPAD_LEFT],
	"camera_right": [JOY_BUTTON_DPAD_RIGHT],
	"pause": [JOY_BUTTON_START],
	"toggle_map": [JOY_BUTTON_DPAD_UP],
	"quest_log": [JOY_BUTTON_DPAD_DOWN],
	"inventory": [JOY_BUTTON_LEFT_STICK],
	"knowledge": [JOY_BUTTON_RIGHT_STICK],
}

const PAD_AXES := {
	"move_left": [JOY_AXIS_LEFT_X, -1.0],
	"move_right": [JOY_AXIS_LEFT_X, 1.0],
	"move_up": [JOY_AXIS_LEFT_Y, -1.0],
	"move_down": [JOY_AXIS_LEFT_Y, 1.0],
	"cast_4": [JOY_AXIS_TRIGGER_RIGHT, 1.0],
}


func _ready() -> void:
	register_defaults()


static func register_defaults() -> void:
	for action in DEFAULT_BINDINGS:
		if not InputMap.has_action(action):
			InputMap.add_action(action, 0.3)
		if not InputMap.action_get_events(action).is_empty():
			continue
		for key in DEFAULT_BINDINGS[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = key
			InputMap.action_add_event(action, ev)
		for button in PAD_BUTTONS.get(action, []):
			var jb := InputEventJoypadButton.new()
			jb.button_index = button
			InputMap.action_add_event(action, jb)
		if PAD_AXES.has(action):
			var jm := InputEventJoypadMotion.new()
			jm.axis = PAD_AXES[action][0]
			jm.axis_value = PAD_AXES[action][1]
			InputMap.action_add_event(action, jm)


## První klávesa je měnitelná, další výchozí klávesy slouží jako alternativy.
func keyboard_keys(action: String) -> Array:
	var defaults: Array = DEFAULT_BINDINGS.get(action, [])
	if defaults.is_empty():
		return []
	var binding := int(_keyboard_overrides.get(action, 0))
	if action == "guide_book" and binding == 0:
		for key in [KEY_B, KEY_F1, KEY_F2, KEY_F3]:
			if conflicting_action(action, key).is_empty():
				return [key]
		return []
	# Kdo si F5 nebo F9 dávno přidělil jiné akci, nesmí úskokem načíst starší hru.
	if action in ["quick_save", "quick_load"] and binding == 0 and defaults[0] in _keyboard_overrides.values():
		return []
	# Klávesa, kterou si hráč dal jinam ještě před D-298, patří jeho volbě.
	if action.begins_with("turn_") and binding == 0 and defaults[0] in _keyboard_overrides.values():
		return []
	var keys := [binding if binding > 0 else defaults[0]]
	for key in defaults.slice(1):
		if key not in keys and not (action.begins_with("cast_") and key in _keyboard_overrides.values()):
			keys.append(key)
	return keys


func key_caption(action: String) -> String:
	var binding := int(_keyboard_overrides.get(action, 0))
	if binding < 0:
		return ("Myš %d" if Loc.language == "cs" else "Mouse %d") % -binding
	var keys := keyboard_keys(action)
	if keys.is_empty():
		return ""
	var physical: int = keys[0]
	if physical == KEY_SPACE:
		return "Mezerník" if Loc.language == "cs" else "Space"
	var layout := physical
	if DisplayServer.get_name() != "headless":
		layout = DisplayServer.keyboard_get_keycode_from_physical(physical)
	return OS.get_keycode_string(physical if layout == KEY_NONE else layout)


func conflicting_action(action: String, key: int) -> String:
	for other in DEFAULT_BINDINGS:
		if other == action:
			continue
		var matches := int(_keyboard_overrides.get(other, 0)) == key if key < 0 else key in keyboard_keys(other)
		if matches:
			return other
	return ""


func apply_keyboard_overrides(values: Dictionary) -> void:
	var cleaned := {}
	for action in DEFAULT_BINDINGS:
		if action == "open_editor" or DEFAULT_BINDINGS[action].is_empty():
			continue
		var value = values.get(action)
		if typeof(value) not in [TYPE_INT, TYPE_FLOAT] or int(value) == KEY_NONE or int(value) == KEY_ESCAPE:
			continue
		if int(value) < 0 and (not action.begins_with("cast_") or -int(value) > MOUSE_BUTTON_XBUTTON2):
			continue
		cleaned[action] = int(value)
	if cleaned == _keyboard_overrides:
		return
	_keyboard_overrides = cleaned
	for action in DEFAULT_BINDINGS:
		Input.action_release(action)
		for event in InputMap.action_get_events(action):
			if event is InputEventKey or event is InputEventMouseButton:
				InputMap.action_erase_event(action, event)
		for key in keyboard_keys(action):
			var event := InputEventKey.new()
			event.physical_keycode = key
			InputMap.action_add_event(action, event)
		if int(cleaned.get(action, 0)) < 0:
			var mouse := InputEventMouseButton.new()
			mouse.button_index = -int(cleaned[action])
			InputMap.action_add_event(action, mouse)
	keyboard_changed.emit()
