extends Node
## Registrace herních akcí (klávesnice + myš + gamepad). Přemapování se ukládá v nastavení (M6).

const DEFAULT_BINDINGS := {
	"move_left": [KEY_A, KEY_LEFT],
	"move_right": [KEY_D, KEY_RIGHT],
	"move_up": [KEY_W, KEY_UP],
	"move_down": [KEY_S, KEY_DOWN],
	"dash": [KEY_SHIFT],
	"interact": [KEY_E, KEY_ENTER],
	"hack": [KEY_F],
	"open_editor": [KEY_TAB],
	"cast_1": [KEY_1],
	"cast_2": [KEY_2],
	"cast_3": [KEY_3],
	"cast_4": [KEY_4],
	"camera_left": [KEY_Q],
	"camera_right": [KEY_R],
	"pause": [KEY_ESCAPE],
	"toggle_map": [KEY_M],
	"quest_log": [KEY_J],
	"inventory": [KEY_I],
	"knowledge": [KEY_K],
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
