extends GutTest
## D-181: grafické vylepšení – barevný tón, jmenovky se značkou úkolu, NPC se otáčí k hráči,
## ikony elementů ve slotech, atmosféra regionů, prach pod nohama.


func test_light_grade_keeps_brightness_but_lowers_saturation() -> void:
	var forge := Color(1, 0.6, 0.4)
	var grey := LightGrade.toward_grey(forge, 0.5)
	assert_almost_eq(grey.get_luminance(), forge.get_luminance(), 0.03, "jas zůstává")
	assert_lt(grey.s, forge.s, "sytost klesne")
	var g := LightGrade.new(Color(0.6, 0.38, 0.3), Color(1, 0.6, 0.4), Color(0.35, 0.15, 0.1))
	assert_lt(g.sun.s, forge.s, "slunce v Kovárně už není rudé")
	assert_lt(g.fog.s, Color(0.35, 0.15, 0.1).s)


func test_name_tag_fades_with_distance() -> void:
	assert_eq(NameTag.fade_for(2.0), 1.0)
	assert_eq(NameTag.fade_for(NameTag.FAR + 1.0), 0.0)
	assert_between(NameTag.fade_for((NameTag.NEAR + NameTag.FAR) * 0.5), 0.1, 0.9)
	# výška jmenovky nad hlavou se do vzdálenosti nepočítá
	assert_almost_eq(NameTag.ground_distance(Vector3(0, 0, 0), Vector3(3, 2.3, 0)), 3.0, 0.001)
	assert_eq(NameTag.fade_for(NameTag.ground_distance(Vector3.ZERO, Vector3(NameTag.NEAR, 2.3, 0))), 1.0)


func test_mana_regen_preview_includes_mana_flow() -> void:
	var had_flow := "arcane_flow" in GameState.skills
	if not had_flow:
		GameState.skills.append("arcane_flow")
	var editor := BuildEditor.new()
	var preview := {"cost": 0, "available": 3, "points": {}, "final": BuildSystem.final_stats({}), "errors": [], "ok": true}
	preview.final.regen = 5.0
	var unit := "6,0 many/s" if Loc.language == "cs" else "6.0 mana/s"
	assert_string_contains(editor.format_table(preview), unit)
	editor.free()
	if not had_flow:
		GameState.skills.erase("arcane_flow")


func test_loot_uses_item_shape_and_animates_with_rarity_glow() -> void:
	var appearance = load("res://scripts/world/loot_appearance.gd").new()
	var wand := ItemData.create("wand", "mythic", false, 1, ItemData.WandStyle.CROWN)
	appearance.setup("xp", wand)
	add_child_autofree(appearance)
	var model := appearance.get_node("ItemModel") as MeshInstance3D
	var glow := appearance.get_node("RarityGlow") as Sprite3D
	assert_eq(glow.modulate, Color(Color("#ffda65"), 0.75))
	var initial := model.position.y
	var angle := model.rotation.y
	appearance._process(0.35)
	assert_gt(model.position.y, initial)
	assert_gt(model.rotation.y, angle)
	assert_eq(glow.position.y, model.position.y)

	var armor = load("res://scripts/world/loot_appearance.gd").new()
	armor.setup("xp", ItemData.create("armor", "mythic", false))
	add_child_autofree(armor)
	assert_ne(model.mesh.get_aabb().size, armor.get_node("ItemModel").mesh.get_aabb().size)


func test_water_has_shallow_edges_and_lies_below_the_bank() -> void:
	var grid := GridWorld.new()
	add_child_autofree(grid)
	grid.load_text(".....\n.~~~.\n.~~~.\n.~~~.\n.....")
	var surface := grid.get_node("Ground_water") as MeshInstance3D
	var material := surface.material_override as ShaderMaterial
	assert_eq(material.shader.resource_path, "res://shaders/river_surface.gdshader")
	var uvs: PackedVector2Array = surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
	assert_true(Vector2.ZERO in uvs)
	assert_true(uvs.has(Vector2(1.0, 0.0)))
	assert_almost_eq(surface.mesh.get_aabb().size.y, 0.0, 0.001)
	assert_lt(surface.mesh.get_aabb().position.y, 0.0)
	var bank := grid.get_node("Ground_path") as MeshInstance3D
	assert_eq(bank.material_override.get_shader_parameter("occlusion_fade"), false)


func test_quest_marks_offer_and_turn_in() -> void:
	GameState.reset()
	Quests.reset()
	var field_id := ""
	for id in Quests.order:
		var q: Dictionary = Quests.defs[id]
		if q.get("type", "") == "field" and q.has("giver"):
			field_id = id
			break
	assert_ne(field_id, "", "existuje terénní úkol se zadavatelem")
	var giver: String = Quests.defs[field_id].giver
	Quests.states[field_id] = "ready"
	assert_eq(NameTag.mark_for(giver), "?", "splněný úkol → ? nad zadavatelem")
	Quests.reset()
	assert_eq(NameTag.mark_for(""), "")


func test_npcs_in_village_have_small_name_tags() -> void:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_physics_frames(3)
	var tags := 0
	for n in get_tree().get_nodes_in_group("npcs"):
		var l := n.get_node_or_null("NameLabel")
		if l is NameTag:
			tags += 1
			assert_lt(l.font_size * l.pixel_size, 0.2, "jmenovka je menší než dřív (0,24 m)")
			assert_not_null(l.get_node_or_null("QuestMark"))
	assert_gt(tags, 3)


func test_npc_faces_player_in_screen_space() -> void:
	var cam := Basis()   # kamera kouká podél −Z, vpravo je +X
	assert_eq(NpcFigure.facing_from(Vector3(2, 0, 0), cam), ["side", false])
	assert_eq(NpcFigure.facing_from(Vector3(-2, 0, 0), cam), ["side", true])
	assert_eq(NpcFigure.facing_from(Vector3(0, 0, 2), cam), ["down", false], "hráč blíž ke kameře → NPC kouká dolů")
	assert_eq(NpcFigure.facing_from(Vector3(0, 0, -2), cam), ["up", false])


func test_npc_turns_to_nearby_player() -> void:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_physics_frames(3)
	var npc: NpcFigure = get_tree().get_nodes_in_group("npcs")[0]
	var cam := get_viewport().get_camera_3d()
	v.player.global_position = npc.global_position + cam.global_basis.x * 2.0
	await wait_seconds(0.35)
	assert_eq(npc.facing, "side")
	assert_false(npc.sprite.flip_h, "hráč vpravo → NPC kouká doprava")


func test_slot_icons_follow_spell_element() -> void:
	assert_eq(Hud.slot_icon(null, true), Hud.ICON_LOCKED)
	assert_eq(Hud.slot_icon(SpellData.new(), false), Hud.ICON_EMPTY)
	var fire := SpellData.new()
	fire.code = "void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 10); }"
	assert_true(fire.compile(GameState.feature_flags()))
	assert_eq(int(fire.analysis.get("element", -1)), 1)
	assert_eq(Hud.slot_icon(fire, false), Hud.ELEMENT_ICON[1])
	var atlas: Texture2D = UiTheme.ui_texture("element_icons", 1)
	assert_gte(atlas.get_width(), (Hud.ICON_LOCKED + 1) * 16, "atlas má i zámek a nové elementy")


func test_every_region_has_atmosphere() -> void:
	for map in ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower", "core", "memory_forge"]:
		var key := AmbientParticles.style_for(map)
		assert_true(AmbientParticles.STYLES.has(key), map + " má atmosféru")
	var holder := Node3D.new()
	add_child_autofree(holder)
	var p := AmbientParticles.create("forest", holder)
	if Settings.graphics_quality == Settings.Graphics.PERFORMANCE:
		assert_null(p)
	else:
		assert_not_null(p)
		holder.add_child(p)
		assert_eq(p.style, "fireflies")
		assert_false(p.local_coords, "částice zůstávají ve světě, i když hráč jde dál")


func test_landing_kicks_up_dust() -> void:
	var holder := Node3D.new()
	add_child_autofree(holder)
	var puff := DustPuff.spawn(holder, Vector3.ZERO, "dirt", true)
	assert_not_null(puff)
	assert_true(puff.one_shot)
	assert_eq(DustPuff.spawn(null, Vector3.ZERO, "dirt"), null)


func test_waystone_light_matches_region() -> void:
	var w := GridWorld.new()
	w.load_file("res://data/maps/memory_forge.txt")
	assert_eq(w.waystone_color, Color("#ffa055"))
	w.free()
