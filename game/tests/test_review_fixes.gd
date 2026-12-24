extends GutTest
## D-194: opravy z revize hry – bezpečný příchod, průhledné hradby, krátký záznam zpráv, stálé jmenovky,
## šipka k cíli, pokrok regionu, hledání v příručce, rychlá zkouška kouzla.


func test_map_enemies_never_wait_next_to_the_entry() -> void:
	var game := preload("res://scenes/main/swamp.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var entry: Vector3 = game._entry_spawn
	var near: Vector3 = game.away_from_entry(entry + Vector3(1.0, 0, 0.5))
	assert_gte(Vector2(near.x - entry.x, near.z - entry.z).length(), 6.0 - 0.01)
	assert_true(game.world.is_walkable(Vector2i(floori(near.x), floori(near.z))))
	var far := entry + Vector3(15, 0, 0)
	assert_eq(game.away_from_entry(far), far, "vzdálené nepřátele nechá na místě")
	for e in game.enemies:
		var flat := Vector2(e.global_position.x - entry.x, e.global_position.z - entry.z)
		assert_gte(flat.length(), 6.0 - 0.5, str(e.name))


func test_respawn_point_follows_the_last_calm_place() -> void:
	# D-242: po smrti se hráč vrací na poslední klidné místo, ne tam, kudy do kraje vstoupil
	var game := preload("res://scenes/main/swamp.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	for e in get_tree().get_nodes_in_group("enemies"):
		e.free()
	var entry: Vector3 = game._entry_spawn
	assert_eq(game._safe_point, entry, "na začátku je klidné místo vstup")
	var calm: Vector3 = game.away_from_entry(entry + Vector3(0.5, 0, 0))
	game.player.position = game.world.grounded(calm) + Vector3(0, 0.05, 0)
	await wait_physics_frames(6)
	game._remember_safe_point()
	assert_almost_eq(game._safe_point, game.player.position, Vector3.ONE * 0.01, "bez nepřátel se místo zapamatuje")
	var remembered: Vector3 = game._safe_point
	var foe: Enemy = game.spawn_enemy("slime", game.player.position + Vector3(2, 0, 0))
	game.player.position = game.world.grounded(entry) + Vector3(0, 0.05, 0)
	await wait_physics_frames(6)
	foe.global_position = game.player.global_position + Vector3(2, 0, 0)
	game._remember_safe_point()
	assert_eq(game._safe_point, remembered, "u nepřítele se klidné místo nemění")


func test_walls_and_gates_fade_around_the_player() -> void:
	var game := preload("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var walls := 0
	for mi in game.world.find_children("*", "GeometryInstance3D", true, false):
		var mat = (mi as GeometryInstance3D).material_override
		if mat is ShaderMaterial and mat.get_shader_parameter("prop_surface") == 7:
			walls += 1
			assert_true(mat.get_shader_parameter("occlusion_fade"), "hradba se kolem hráče prosvítí")
	assert_gt(walls, 0)


func test_message_log_fits_text_and_fades() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var hud: Hud = game.hud
	hud.log_message("Kodex: Proměnné")
	assert_true(hud._log.visible)
	assert_true(hud._log.scroll_following)
	assert_lt(hud._log.size.y, 120.0, "panel není vyšší, než je potřeba")
	assert_false(hud._log_timer.is_stopped())
	hud._fade_log()
	await wait_seconds(1.0)
	assert_false(hud._log.visible, "zpráva po chvíli zmizí")


func test_name_tags_keep_screen_size() -> void:
	var tag := NameTag.new()
	add_child_autofree(tag)
	assert_true(tag.fixed_size)
	assert_true(tag.marker.fixed_size)
	assert_almost_eq(tag.pixel_size * NameTag.TYPICAL_DEPTH, NameTag.NAME_SCALE, 0.00001)
	assert_gt(NameTag.NAME_SCALE, 0.0045, "jméno je čitelné, ne 10 px")


func test_objective_arrow_points_along_route() -> void:
	assert_almost_eq(ObjectiveArrow.screen_angle(Vector2(0, -1), 0.0), 0.0, 0.001, "dopředu = nahoru")
	assert_almost_eq(ObjectiveArrow.screen_angle(Vector2(1, 0), 0.0), PI / 2.0, 0.001, "doprava")
	assert_almost_eq(ObjectiveArrow.screen_angle(Vector2(1, 0), PI / 2.0), PI, 0.001, "po otočení kamery míří dolů")
	var route := {"points": PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(2, 0), Vector2(3, 0), Vector2(4, 0), Vector2(5, 0)]), "marker": Vector2(5, 0)}
	assert_eq(ObjectiveArrow.waypoint(route, Vector2(1.1, 0.2)), Vector2(4, 0))
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	assert_not_null(game.objective_arrow)


func test_objective_arrow_stays_inside_right_column() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 720)
	add_child_autofree(viewport)
	var game := preload("res://scenes/main/village.tscn").instantiate()
	viewport.add_child(game)
	await wait_process_frames(4)
	for view in [Vector2i(1280, 720), Vector2i(1920, 1080), Vector2i(800, 900)]:
		viewport.size = view
		await wait_process_frames(4)
		var arrow: Rect2 = game.objective_arrow.get_global_rect()
		var map_rect: Rect2 = game._minimap.get_global_rect()
		var objective: Control = game.hud.find_child("MainObjective", true, false)
		assert_true(game.objective_arrow.is_visible_in_tree())
		assert_true(objective.get_global_rect().encloses(arrow))
		assert_almost_eq(objective.get_global_rect().end.x, map_rect.end.x, 0.1)
		assert_lte(map_rect.end.y, objective.get_global_rect().position.y)


func test_region_progress_counts_quests_needed_for_guardian() -> void:
	GameState.new_game()
	var p := Quests.region_progress(1)
	assert_gt(p.y, 0)
	assert_eq(p.x, 0)
	var first := str(Quests.defs.r1_main.requires[0])
	Quests.states[first] = "done"
	assert_eq(Quests.region_progress(1).x, 1)
	assert_eq(Quests.region_progress(99), Vector2i.ZERO)


func test_accept_text_reads_naturally() -> void:
	var source := FileAccess.get_file_as_string("res://scripts/ui/quest_navigation.gd")
	assert_false(source.contains("Přijmout u: "))
	assert_string_contains(source, "jdi za postavou")


func test_guide_has_contents_list_and_search() -> void:
	var book := GuideBook.new()
	add_child_autofree(book)
	book.open()
	assert_true(book._tabs is VBoxContainer, "kapitoly jsou seznam vlevo")
	var found := book.search("grimoár")
	assert_gt(found, 0)
	var text := ""
	for label in book._page.find_children("*", "Label", true, false):
		text += (label as Label).text + "\n"
	assert_string_contains(text.to_lower(), "grimoár")
	assert_string_contains(text, " > ", "u nálezu je kapitola")
	book.search("")
	book.close()


func test_grimoire_quick_test_reports_hits() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1920, 1080)
	add_child_autofree(viewport)
	var editor := SpellEditor.new()
	viewport.add_child(editor)
	await wait_process_frames(2)
	editor.open(0)
	editor.code_panel.set_code("void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 5); }")
	var text := editor.quick_test()
	assert_string_contains(text, "zásah")
	assert_eq(editor.summary_text(), text)
	editor.close()


func test_main_menu_has_art_and_narrow_panel() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1920, 1080)
	add_child_autofree(viewport)
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	viewport.add_child(menu)
	await wait_process_frames(2)
	assert_not_null((menu.get_node("MenuArt") as TextureRect).texture)
	var panel: Control = menu.get_node("MenuPanel")
	var bounds := panel.get_global_transform() * Rect2(Vector2.ZERO, panel.size)
	assert_lt(bounds.end.x, 960.0, "panel je vlevo a pozadí je vidět")
	menu.pages.open("saves")
	await wait_process_frames(3)
	bounds = panel.get_global_transform() * Rect2(Vector2.ZERO, panel.size)
	assert_gt(bounds.size.x, 1000.0, "s otevřenými pozicemi se panel rozšíří")


func test_hud_empty_slot_and_readable_hint() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var hud: Hud = game.hud
	assert_eq(hud._slots[1].title.text, "volný slot")
	assert_gte(hud._hint.get_theme_font_size("font_size"), 22)


## D-196: brány stojí v ose zdi (průchod napříč zdí) – Citadela měla zavřené brány otočené podél zdi.
func test_gates_line_up_with_walls() -> void:
	GameState.new_game()
	Quests.states["r1_boss"] = "done"   # velká vesnice s branami až po Strážci
	for scene in ["citadel", "city", "village", "compiler_gate"]:
		var game = load("res://scenes/main/%s.tscn" % scene).instantiate()
		add_child_autofree(game)
		await wait_process_frames(1)
		var world: GridWorld = game.world
		var checked := 0
		for node in world.get_children():
			if not (node is Node3D) or node is CollisionObject3D or node.find_children("*", "MeshInstance3D", true, false).is_empty():
				continue
			var x := floori(node.position.x)
			var z := floori(node.position.z)
			var ch := world.cell_char(x, z)
			if ch not in ["E", "P", ""] or not is_equal_approx(node.position.x, x + 0.5):
				continue
			var wall_ns := GridWorld.WALLISH.contains(world.cell_char(x, z - 1)) and GridWorld.WALLISH.contains(world.cell_char(x, z + 1))
			var wall_we := GridWorld.WALLISH.contains(world.cell_char(x - 1, z)) or GridWorld.WALLISH.contains(world.cell_char(x + 1, z))
			if wall_ns and not wall_we:
				assert_almost_eq(node.rotation_degrees.y, 90.0, 0.1, "%s %d,%d: zeď vede sever–jih" % [scene, x, z])
			elif wall_we:
				assert_almost_eq(node.rotation_degrees.y, 0.0, 0.1, "%s %d,%d: zeď vede západ–východ" % [scene, x, z])
			checked += 1
		assert_gt(checked, 0, scene)
		game.free()



func test_damaged_save_does_not_replace_active_state() -> void:
	var slot := 399
	var path := GameState.save_path(slot)
	var old_gold := GameState.gold
	GameState.gold = 123
	assert_true(GameState.save_game(slot))
	GameState.gold = 124
	assert_true(GameState.save_game(slot), "Existující pozice jde bezpečně nahradit")
	assert_false(GameState.save_slot_info(slot).damaged)
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string("{}")
	file.close()
	assert_true(GameState.save_slot_info(slot).damaged)
	assert_false(GameState.load_data(slot))
	assert_eq(GameState.gold, 124)
	GameState.gold = old_gold
	DirAccess.remove_absolute(path)


func test_native_project_rejects_all_names_before_writing() -> void:
	var id := "test_audit_invalid_" + str(Time.get_ticks_usec())
	var sources := CompilerBackend.write_project(id, {"main.cpp": "int main() {}", "AUX.h": ""})
	assert_true(sources.is_empty())
	assert_false(FileAccess.file_exists(Settings.data_root() + "projects/" + id + "/main.cpp"))
	assert_true(CompilerBackend.project_file_allowed("notes-2.hpp"))
	assert_true(CompilerBackend.project_file_allowed("CMakeLists.txt"))


func test_closed_native_worker_cannot_write_into_next_editor() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	var template := "int sample() { return 1; }"
	var task := {"entry": "sample", "template": template, "tests": [{"args": [], "expect": 1}]}
	editor.open_function("A", "", task, template)
	var gate := Semaphore.new()
	editor._build_thread = Thread.new()
	assert_eq(editor._build_thread.start(func():
		gate.wait()
		return {"passed": true}), OK)
	editor._build_code = "stale code"
	editor.close()
	editor.open_function("B", "", task, template)
	gate.post()
	for i in 30:
		if not Quests.native_job_pending():
			break
		await wait_process_frames(1)
	assert_false(Quests.native_job_pending())
	assert_eq(editor.current_code().strip_edges(), template)
	assert_true(editor.last_result.is_empty())
	editor.close()


func test_forge_warning_uses_islands_for_safe_area() -> void:
	var game := preload("res://scenes/main/memory_forge.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(1)
	var expedition = game.expedition
	expedition._markers.seal.interact(game)
	var fight = expedition._fight
	assert_true(fight.flooded)
	fight._warn()
	assert_eq(fight.get_children().filter(func(node): return str(node.name).begins_with("ForgeTelegraph_")).size(), 9)
	game.player.global_position = fight._pads[0].global_position
	var hp: int = game.player.hp
	fight._resolve()
	assert_eq(game.player.hp, hp, "Ostrůvek musí být bezpečný")
	expedition._leave_forge(false)



func test_grimoire_switches_slot_with_keyboard() -> void:
	var editor := SpellEditor.new()
	add_child_autofree(editor)
	var old_tier := GameState.wand_tier
	GameState.wand_tier = "uncommon"
	editor.open(0)
	var key := InputEventKey.new()
	key.pressed = true
	key.ctrl_pressed = true
	key.keycode = KEY_PAGEDOWN
	editor._input(key)
	assert_eq(editor._slot, 1)
	assert_eq(editor._slot_buttons[1].focus_mode, Control.FOCUS_ALL)
	editor.close()
	GameState.wand_tier = old_tier


func test_wide_bridge_has_rails_only_toward_water() -> void:
	# D-246: lávka 3×2 nad vodou – uvnitř ani na konci u břehu žádné zábradlí, podél vody souvislé.
	var world := GridWorld.new()
	world.load_text("~~~~~\n.BBB.\n.BBB.\n~~~~~\n..@..")
	add_child_autofree(world)
	assert_eq(world.bridge_rail_sides(2, 1), [Vector2i(0, -1)], "prostřední pole má zábradlí jen k vodě na severu")
	assert_eq(world.bridge_rail_sides(1, 2), [Vector2i(0, 1)], "u břehu na západě zábradlí chybí, k vodě na jihu je")
	var rails := world.find_children("*", "Node3D", true, false).filter(func(n): return n.scene_file_path.ends_with("bridge_rail.glb"))
	var decks := world.find_children("*", "Node3D", true, false).filter(func(n): return n.scene_file_path.ends_with("bridge_deck.glb"))
	assert_eq(decks.size(), 6)
	assert_eq(rails.size(), 6, "zábradlí jen po obvodu k vodě: 3 na severu a 3 na jihu")
	var holed := GridWorld.new()
	holed.load_text(".....\n.BBB.\n.B~B.\n.BBB.\n..@..")
	add_child_autofree(holed)
	assert_eq(holed.bridge_rail_sides(2, 1), [], "díra v lávce nemá kolem sebe zábradlí")
	assert_eq(holed.find_children("*", "Node3D", true, false).filter(func(n): return n.scene_file_path.ends_with("bridge_rail.glb")).size(), 0)
	var single := GridWorld.new()
	single.load_text("..~..\n..B..\n..~..\n..@..")
	add_child_autofree(single)
	assert_eq(single.bridge_rail_sides(2, 1).size(), 2, "jednopolový most přes potok má zábradlí na obou stranách")
	var stair := GridWorld.new()
	stair.load_text("..~..\n.BBB.\n.....\n..@..")
	add_child_autofree(stair)
	assert_eq(stair.bridge_rail_sides(2, 1), [], "osamělý kus zábradlí u malé tůně chybí")


func test_player_wades_across_water_slowly() -> void:
	# D-247: voda už nezastaví, jen zpomalí.
	var world := GridWorld.new()
	world.load_text(".....\n.....\n~~~~~\n.....\n..@..")
	add_child_autofree(world)
	var p := Player.new()
	p.world = world
	p.position = world.player_start + Vector3.UP * 0.05
	add_child_autofree(p)
	await wait_physics_frames(3)
	var waded := false
	Input.action_press("move_up")
	for i in 240:
		await wait_physics_frames(1)
		waded = waded or p.is_wading()
		if p.position.z <= 1.5:
			break
	Input.action_release("move_up")
	assert_true(waded, "hráč šel vodou")
	assert_lt(p.position.z, 1.6, "a dostal se na druhý břeh")


func test_trees_do_not_grow_beside_roads() -> void:
	# D-252: strom těsně u cesty (i úhlopříčně) se nevysází – koruna by visela do cesty; o pole dál zůstává.
	var world := GridWorld.new()
	world.load_text("T.T..T\n.====.\nT....T\n.....T\n..@...")
	add_child_autofree(world)
	assert_eq(world.tree_count, 1, "zůstane jen strom (5,3) o pole dál od cesty")
	assert_true(GridWorld.tree_crowds_road(world.cell_char, 0, 0), "úhlopříčný soused cesty")
	assert_false(GridWorld.tree_crowds_road(world.cell_char, 5, 3))
