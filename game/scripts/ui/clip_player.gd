class_name ClipPlayer
extends VideoStreamPlayer
## Krátká němá ukázka ve smyčce (tools/art/build_clips.py). Mimo viditelnou část okna stojí,
## takže dlouhá stránka příručky nepřehrává všechna videa najednou.

const FOLDER := "res://assets/video/"
const FRAME := Vector2(384, 240)


static func path_of(group: String, id: String) -> String:
	return FOLDER + "%s/%s.ogv" % [group, id]


## group: "skills", "reactions" nebo "elements"; id podle skill_tree.json.
static func make(group: String, id: String, width: float) -> ClipPlayer:
	var clip := ClipPlayer.new()
	clip.name = "Clip"
	clip.expand = true
	clip.loop = true
	clip.custom_minimum_size = Vector2(width, roundf(width * FRAME.y / FRAME.x))
	clip.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	clip.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var path := path_of(group, id)
	if ResourceLoader.exists(path, "VideoStream"):
		clip.stream = load(path)
	return clip


func _process(_delta: float) -> void:
	if stream == null or DisplayServer.get_name() == "headless":
		return
	var seen := is_visible_in_tree() and _on_screen()
	if seen and not is_playing():
		play()
	paused = not seen or Cinematics.is_playing()   # při filmovém předělu ukázka stojí


func _on_screen() -> bool:
	var area := get_global_rect()
	var parent := get_parent()
	while parent is Control:
		if parent is ScrollContainer and not area.intersects(parent.get_global_rect()):
			return false
		parent = parent.get_parent()
	return true
