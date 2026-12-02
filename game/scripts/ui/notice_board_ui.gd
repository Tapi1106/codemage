class_name NoticeBoardUI
extends GameWindow
## Nástěnka ve vesnici (DESIGN_ONBOARDING §7): krátké opakovací výzvy ze starších pojmů.
## Obnovují se při každém návratu do vesnice; hra preferuje pojmy, které hráč dlouho nepoužil nebo v nich chyboval.

const HuntTrail = preload("res://scripts/world/hunt_trail.gd")

var quest_editor: QuestEditor
var _hunt_button: Button
var _list: VBoxContainer
var _duel_button: Button


func _init() -> void:
	super("Nástěnka – výzvy" if Loc.language == "cs" else "Noticeboard – challenges", "parchment", Vector2(1100, 640))
	body.add_child(label("Každá výzva je krátká úloha na pojmy, které už znáš. Splněná výzva se počítá do Stromu Znalostí (+15 XP, +1 runa)." if Loc.language == "cs" else "Short challenges on concepts you know."))
	_hunt_button = Button.new()
	_hunt_button.pressed.connect(_accept_hunt)
	body.add_child(_hunt_button)
	_duel_button = Button.new()
	_duel_button.text = ("Kódový souboj s učitelem (%d s, +%d zl.)" if Loc.language == "cs" else "Code duel with the teacher (%d s, +%d gold)") % [int(Knowledge.DUEL_SECONDS), Knowledge.DUEL_GOLD]
	_duel_button.pressed.connect(start_duel)
	body.add_child(_duel_button)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 10)
	body.add_child(_list)


func _on_open() -> void:
	refresh()


func _accept_hunt() -> void:
	if not GameState.flags.has(HuntTrail.ACTIVE):
		GameState.flags.append(HuntTrail.ACTIVE)
		GameState.autosave()
	refresh()


func refresh() -> void:
	var cs := Loc.language == "cs"
	_hunt_button.visible = not GameState.flags.has(HuntTrail.COMPLETE)
	_hunt_button.disabled = GameState.flags.has(HuntTrail.ACTIVE)
	var prompt := "Přijmout lov: Stříbrný vlk" if cs else "Accept hunt: Silver Wolf"
	var active := "Lov přijat. Hledej značku v Lese Podmínek (M)." if cs else "Hunt accepted. Look for the trail in the Forest (M)."
	_hunt_button.text = active if _hunt_button.disabled else prompt
	for c in _list.get_children():
		c.queue_free()
	if Knowledge.board.is_empty():
		_list.add_child(label("Nástěnka je prázdná. Nové výzvy přibydou, až se vrátíš do vesnice." if Loc.language == "cs" else "Empty for now."))
		return
	for ch in Knowledge.board:
		var row := HBoxContainer.new()
		var l := label("%s  —  %s" % [ch.title, ", ".join(ch.concepts.map(func(c): return Knowledge.name_of(c)))])
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		var b := Button.new()
		b.text = "Přijmout" if Loc.language == "cs" else "Accept"
		b.pressed.connect(start.bind(ch))
		row.add_child(b)
		_list.add_child(row)


func start_duel() -> void:
	var ch := Knowledge.make_duel()
	if ch.is_empty():
		return
	close()
	quest_editor.open_challenge(ch)


func start(ch: Dictionary) -> void:
	close()
	quest_editor.open_challenge(ch)
