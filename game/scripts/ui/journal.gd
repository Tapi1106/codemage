class_name Journal
extends GameWindow
## Deník (J): úkoly (aktivní / hotové) a Kodex – herní encyklopedie C++ pojmů.

var _list: VBoxContainer
var _detail: RichTextLabel
var _tab := "quests"
var _codex: Dictionary = {}


func _init() -> void:
	super(Loc.t("ui.journal"), "parchment", Vector2(1400, 820))
	_codex = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/codex.json"))
	var tabs := HBoxContainer.new()
	body.add_child(tabs)
	for t in [["quests", "ui.quests"], ["codex", "ui.codex"]]:
		var b := Button.new()
		b.text = Loc.t(t[1])
		b.pressed.connect(func(): _tab = t[0]; refresh())
		tabs.add_child(b)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(split)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(460, 0)
	split.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)
	_detail = RichTextLabel.new()
	_detail.bbcode_enabled = true
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_detail.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	_detail.add_theme_color_override("default_color", UiTheme.INK)
	split.add_child(_detail)


func _on_open() -> void:
	refresh()


func refresh() -> void:
	for c in _list.get_children():
		c.queue_free()
	_detail.text = ""
	if _tab == "quests":
		for id in Quests.defs:
			var st := Quests.state(id)
			if st == "inactive":
				continue
			var q: Dictionary = Quests.defs[id]
			var b := Button.new()
			var mark: String = {"active": "▸ ", "ready": "! ", "done": "✓ "}.get(st, "")
			b.text = mark + Loc.pick(q, "title")
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.pressed.connect(_show_quest.bind(id))
			_list.add_child(b)
	else:
		for e in _codex.entries:
			if not e.id in GameState.codex:
				continue
			var b := Button.new()
			b.text = Loc.pick(e, "title")
			b.alignment = HORIZONTAL_ALIGNMENT_LEFT
			b.pressed.connect(func(): _detail.text = "[b]%s[/b]\n\n%s" % [Loc.pick(e, "title"), Loc.pick(e, "text")])
			_list.add_child(b)


func _show_quest(id: String) -> void:
	var q: Dictionary = Quests.defs[id]
	var extra := ""
	if q.type == "kill":
		extra = "\n\n%d / %d" % [int(Quests.progress.get(id, 0)), int(q.kill.count)]
	_detail.text = "[b]%s[/b]\n\n%s%s" % [Loc.pick(q, "title"), Loc.pick(q, "desc"), extra]
