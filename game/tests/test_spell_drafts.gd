extends GutTest
## D-175: rozepsaný kód v grimoáru nezmizí při přepnutí slotu, zavření ani uložení hry; Uložit rovnou exportuje .cpp.

var editor: SpellEditor


func before_each() -> void:
	GameState.reset()
	GameState.spell_drafts = {}
	editor = SpellEditor.new()
	add_child_autofree(editor)
	editor.open(1)


func after_each() -> void:
	if is_instance_valid(editor) and editor.visible:
		editor.close()
	get_tree().paused = false
	GameState.spell_drafts = {}


const HALF := "void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 3);\n    // rozepsané\n}\n"


func test_switching_slots_keeps_unsaved_code() -> void:
	editor.code_panel.editor.text = HALF
	editor.code_panel.editor.text_changed.emit()
	editor.select_slot(0)
	assert_ne(editor.code_panel.get_code(), HALF)
	editor.select_slot(1)
	assert_eq(editor.code_panel.get_code(), HALF)
	assert_string_contains(editor._info.text, "neuložen")


func test_closing_and_reopening_keeps_unsaved_code_and_name() -> void:
	editor.code_panel.editor.text = HALF
	editor.code_panel.editor.text_changed.emit()
	editor._name_edit.text = "Rozpracovaná ohnivka"
	editor._name_edit.text_changed.emit(editor._name_edit.text)
	editor.close()
	editor.open(1)
	assert_eq(editor.code_panel.get_code(), HALF)
	assert_eq(editor._name_edit.text, "Rozpracovaná ohnivka")


func test_draft_survives_save_game_round_trip() -> void:
	editor.code_panel.editor.text = HALF
	editor.code_panel.editor.text_changed.emit()
	editor.close()
	var data := GameState.snapshot()
	assert_true(data.has("spell_drafts"))
	GameState.spell_drafts = {}
	GameState.spell_drafts = GameState.drafts_from(data)
	editor.open(1)
	assert_eq(editor.code_panel.get_code(), HALF)


func test_save_clears_draft_and_exports_cpp() -> void:
	editor.code_panel.editor.text = HALF
	editor.code_panel.editor.text_changed.emit()
	assert_true(editor.save())
	assert_false(GameState.spell_drafts.has("1"))
	assert_eq(GameState.grimoire[1].code, HALF)
	assert_string_contains(editor._info.text, "grimoar.cpp")
	assert_true(FileAccess.get_file_as_string(GrimoireExport.DIR + "grimoar.cpp").contains("rozepsané"))
	editor.select_slot(0)
	editor.select_slot(1)
	assert_eq(editor.code_panel.get_code(), HALF)
	assert_false(editor._info.text.contains("neuložen"))


func test_unchanged_code_is_not_a_draft_and_revert_drops_draft() -> void:
	editor.code_panel.editor.text_changed.emit()
	assert_false(GameState.spell_drafts.has("1"))
	editor.code_panel.editor.text = HALF
	editor.code_panel.editor.text_changed.emit()
	editor.revert_draft()
	assert_false(GameState.spell_drafts.has("1"))
	assert_ne(editor.code_panel.get_code(), HALF)


func test_no_separate_export_button_but_folder_button() -> void:
	var texts: Array = editor.find_children("*", "Button", true, false).map(func(b): return b.text)
	assert_false(texts.has("Export do .cpp"))
	assert_true(texts.any(func(t): return str(t).contains("Složka .cpp")))
