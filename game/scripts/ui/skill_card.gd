class_name SkillCard
extends PanelContainer
## Detail uzlu: video vedle textu, v úzkém místě nad ním. Obsah se posouvá, akce učení zůstává na místě.

signal learn_requested

const WIDTH := 440.0
const WIDE := 820.0              ## video a text vedle sebe
const WIDE_MIN := 480.0
const SIDE_WIDTH := 360.0
const NARROW_WIDTH := 260.0
const GAP := 8.0

var learn_button: Button
var _scroll: ScrollContainer
var _content: BoxContainer
var _text: RichTextLabel
var _clip: ClipPlayer
var _id := ""


func _init() -> void:
	name = "SkillCard"
	hide()
	add_theme_stylebox_override("panel", UiTheme.frame_style())
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 10)
	add_child(column)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_RESERVE
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.focus_mode = Control.FOCUS_ALL
	_scroll.accessibility_name = "Podrobnosti dovednosti" if Loc.language == "cs" else "Skill details"
	column.add_child(_scroll)
	_content = BoxContainer.new()
	_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content.add_theme_constant_override("separation", 16)
	_scroll.add_child(_content)
	_text = RichTextLabel.new()
	_text.fit_content = true
	_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_text.scroll_active = false
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_text.add_theme_color_override("default_color", UiTheme.TEXT)
	_content.add_child(_text)
	learn_button = UiTheme.make_primary(Button.new())
	learn_button.pressed.connect(learn_requested.emit)
	column.add_child(learn_button)


func show_skill(id: String) -> void:
	var cs := Loc.language == "cs"
	var node: Dictionary = Skills.by_id[id]
	var spent := Skills.has(id)
	var gate: bool = node.branch == "gate"
	var from_scroll := gate and not spent and str(node.params.element) in GameState.known_elements
	var learned := spent or from_scroll
	var reason := Skills.blocked_reason(id)
	if id != _id:
		_id = id
		_scroll.set_deferred("scroll_vertical", 0)
		if _clip:
			_clip.hide()
			_clip.queue_free()
		_clip = ClipPlayer.make("skills", id, 0)
		_clip.visible = _clip.stream != null
		_clip.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		_clip.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
		_content.add_child(_clip)
		_content.move_child(_clip, 0)

	_text.clear()
	_text.push_font_size(UiTheme.TITLE_SIZE)
	_text.push_color(UiTheme.ACCENT)
	_text.add_text(Skills.txt(node.name))
	_text.pop()
	_text.pop()
	_text.add_text("\n" + in_language(Skills.txt(node.desc)) + "\n\n")
	if learned:
		_line(reason if from_scroll else ("Naučeno – už to funguje." if cs else "Learned – it already works."), UiTheme.OK)
	elif reason.is_empty():
		_line("Můžeš koupit." if cs else "Available to buy.", UiTheme.ACCENT)
	else:
		_line("Zamčeno" if cs else "Locked", UiTheme.WARN)

	var level := int(node.level)
	var cost := int(node.cost)
	var points := Skills.free_points()
	_requirement(("Potřebuješ úroveň %d (máš %d)" if cs else "Requires level %d (yours: %d)") % [level, GameState.level],
		GameState.level >= level)
	var price := ("Zaplaceno %d %s (máš %d)" if cs else "Paid %d %s (available: %d)") if spent else (
		"Cena %d %s (máš %d)" if cs else "Cost: %d %s (available: %d)")
	_requirement(price % [cost, _points_word(cost), points], learned or points >= cost)
	var element_index := Skills.element_index(str(node.branch))
	if not gate and element_index >= 0 and not Skills.knows_element(element_index):
		var requires_gate: bool = node.requires.any(func(required: String) -> bool:
			var prerequisite: Dictionary = Skills.by_id[required]
			return prerequisite.branch == "gate" and prerequisite.params.element == node.branch)
		if not requires_gate:
			_requirement(("Nejdřív se nauč element %s" if cs else "Learn the %s element first") %
				Skills.element_name(element_index), false)
	if not node.requires.is_empty():
		_line("Předchozí dovednosti" if cs else "Prerequisite skills", UiTheme.DIM)
		for id_required: String in node.requires:
			_requirement(Skills.txt(Skills.by_id[id_required].name), Skills.has(id_required))
	if gate:
		var index := Skills.element_index(str(node.params.element))
		var element := Skills.element_info(index)
		var growth: Dictionary = Balance.elements.growth
		_text.add_text("\n")
		_line(("Základní síla elementu +%d %%. Naučením navíc zesílí všechna tvoje kouzla o %d %%." if cs else
			"Base element power +%d %%. Learning it also makes all your spells %d %% stronger.") %
			[roundi(Skills.element_rank(index) * float(growth.step) * 100), roundi(float(growth.mastery) * 100)])
		_line("%s – %s" % [Skills.element_code(element.enum), Skills.txt(element.effect)], Color(str(element.color)))
	if node.has("use"):
		_text.add_text("\n")
		_line("Použití" if cs else "Use", UiTheme.ACCENT)
		_line(in_language(Skills.txt(node.use)).replace("Funguje samo: ", "Automaticky: ").replace("Works automatically: ", "Automatic: "))
	var code := str(node.get("codes", {}).get(CodeLanguage.current().id, node.get("code", "")))
	if not code.is_empty():
		_text.add_text("\n")
		_line("Příklad kódu" if cs else "Code example", UiTheme.ACCENT)
		_text.push_mono()
		_text.push_font_size(UiTheme.CODE_FONT_SIZE)
		_text.add_text(code)
		_text.pop()
		_text.pop()
	var had_focus := learn_button.has_focus()
	learn_button.disabled = learned or not reason.is_empty()
	learn_button.text = ("Naučeno" if cs else "Learned") if learned else ("Naučit se" if cs else "Learn")
	if had_focus and learn_button.disabled:
		_scroll.grab_focus()


func _line(value: String, color := UiTheme.TEXT) -> void:
	_text.push_color(color)
	_text.add_text(value)
	_text.pop()
	_text.newline()


func _requirement(value: String, met: bool) -> void:
	var color := UiTheme.OK if met else UiTheme.WARN
	_text.add_image(UiTheme.icon("widgets", 0 if met else 7), 20, 20, color, INLINE_ALIGNMENT_CENTER)
	_line("  " + value, color)


## Texty uzlů píšou elementy jako Element::Fire, hráč je uvidí tak, jak je píše ve svém jazyce.
static func in_language(text: String) -> String:
	for i in Skills.element_ids.size():
		var name: String = Skills.element_info(i).enum
		text = text.replace("Element::" + name, Skills.element_code(name))
	return text


static func _points_word(points: int) -> String:
	if Loc.language == "cs":
		return "bod" if points == 1 else ("body" if points >= 2 and points <= 4 else "bodů")
	return "point" if points == 1 else "points"


## Všechny souřadnice jsou v prostoru rodičovského okna. Přednost má strana s větším prostorem.
func place(anchor: Rect2, bounds: Rect2) -> void:
	var left := anchor.position.x - bounds.position.x - GAP
	var right := bounds.end.x - anchor.end.x - GAP
	var above := anchor.position.y - bounds.position.y - GAP
	var below := bounds.end.y - anchor.end.y - GAP
	var side_room := maxf(left, right)
	var beside := side_room >= SIDE_WIDTH or (side_room >= NARROW_WIDTH and maxf(above, below) < 280.0)
	var room := bounds.size
	if beside:
		room.x = side_room
	else:
		room.y = maxf(above, below)

	var frame := get_theme_stylebox("panel").get_minimum_size()
	var wide := _clip.visible and room.x >= WIDE_MIN
	_content.vertical = not wide
	var gap := float(_content.get_theme_constant("separation"))
	var width := minf(WIDE if wide else WIDTH, room.x)
	var text_width := maxf(1.0, width - frame.x - _scroll.get_v_scroll_bar().get_combined_minimum_size().x)
	var video_height := 0.0
	if _clip.visible:
		var video_width := minf(ClipPlayer.FRAME.x, floorf(text_width * 0.48) if wide else text_width)
		video_height = roundf(video_width * ClipPlayer.FRAME.y / ClipPlayer.FRAME.x)
		_clip.custom_minimum_size = Vector2(video_width, video_height)
		if wide:
			text_width -= video_width + gap
	_text.size.x = text_width
	var text_height := float(_text.get_content_height())
	var content_height := maxf(text_height, video_height) if wide else text_height + video_height + (gap if _clip.visible else 0.0)
	var height := minf(room.y, frame.y + content_height
		+ learn_button.get_combined_minimum_size().y + get_child(0).get_theme_constant("separation"))
	size = Vector2(width, height)
	if beside:
		position.x = anchor.end.x + GAP if right >= left else anchor.position.x - GAP - size.x
		position.y = clampf(anchor.get_center().y - size.y / 2.0, bounds.position.y, bounds.end.y - size.y)
	else:
		position.x = clampf(anchor.get_center().x - size.x / 2.0, bounds.position.x, bounds.end.x - size.x)
		position.y = anchor.end.y + GAP if below >= above else anchor.position.y - GAP - size.y


func focus_action() -> void:
	if learn_button.disabled:
		_scroll.grab_focus()
	else:
		learn_button.grab_focus()


func scroll_from_focus(event: InputEvent) -> bool:
	var focus := get_viewport().gui_get_focus_owner()
	if focus != learn_button and focus != _scroll:
		return false
	if event.is_action_pressed("ui_page_up", true):
		_scroll.scroll_vertical -= int(_scroll.size.y)
	elif event.is_action_pressed("ui_page_down", true):
		_scroll.scroll_vertical += int(_scroll.size.y)
	elif focus == _scroll and event.is_action_pressed("ui_up", true):
		_scroll.scroll_vertical -= UiTheme.FONT_SIZE
	elif focus == _scroll and event.is_action_pressed("ui_down", true):
		_scroll.scroll_vertical += UiTheme.FONT_SIZE
	else:
		return false
	return true
