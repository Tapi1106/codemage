extends Node
## Hlavní herní scéna: svět v nízkém rozlišení + UI v nativním rozlišení.

@export var map_path := "res://data/maps/test_map.txt"
@export var music := "village"
## Nálada scény (D-021): „zlatá hodina“ ve dne, noc v aréně bosse.
@export var ambient_energy := 0.26
@export var ambient_color := Color("#7a6e98")
@export var sun_energy := 0.95
@export var sun_color := Color("#ffd29a")
@export var fog_color := Color("#a8643c")
@export var fog_density := 0.035
@export var sun_angle := Vector3(-32, -48, 0)
@export var torch_energy := 0.0    ## 0 = podle denní doby
@export var region := 1
## Boss arény: {boss_id, display_name, sprite_name, max_hp, phases, scale} – prázdné = Strážce Typů (Region 1)
@export var boss_config: Dictionary = {}
var cinematic: BossIntro    ## D-190: běžící cinematic příchodu bosse
var _objective_refresh := Callable()   ## lambda napojená na Quests.quest_changed – odpojí se v _exit_tree
var objective_arrow: ObjectiveArrow   ## D-194: šipka k hlavnímu cíli
var danger_overlay: DangerOverlay     ## D-195: rudé okraje a tlukot srdce
## Brány v pořadí, v jakém jsou na mapě (řádek po řádku): {scene, spawn, requires}
@export var portals: Array = []
## Prolog: "prologue" = scénu řídí TutorialSystem (DESIGN_ONBOARDING §3).
@export var tutorial := ""

var root3d: Node3D
## Cesta scény regionu (u jednoho světa = region, ve kterém hráč stojí; klíč uložených truhel, pečetí…)
var scene_path := ""
## D-223: celá hra v jedné mapě – region dodává postavy a úkoly, terén se kreslí z world.txt
var world_mode := false
var sector: Dictionary = {}
var sector_index := -1
var sector_origin := Vector3.ZERO
var terrain: WorldTerrain
var _switching_sector := false
var _arrived_by_road := false
const WildSpawner = preload("res://scripts/world/wild_spawner.gd")
const TownLife = preload("res://scripts/world/town_life.gd")
const WorkLife = preload("res://scripts/world/work_life.gd")
const LocalMap = preload("res://scripts/ui/local_map.gd")
const QuestNavigation = preload("res://scripts/ui/quest_navigation.gd")
const RegionMap = preload("res://scripts/ui/region_map.gd")
const RegionTravel = preload("res://scripts/world/region_travel.gd")
const TravelObelisk = preload("res://scripts/world/travel_obelisk.gd")

var world: GridWorld
var player: Player
var camera: FollowCamera
var ui: CanvasLayer
var hud: Hud
var spell_editor: SpellEditor
var enemies: Array = []
var wild_spawner: WildSpawner            ## monstra v krajině mimo regiony (D-270)
var boss: Boss
var hack_system: HackSystem
var hack_editor: HackEditor
var boss_bar: ProgressBar
var _entry_spawn: Vector3
var _safe_point: Vector3          ## D-242: poslední klidné místo – tam se hráč vrátí po smrti
var _safe_check := 0.0
const WorkshopGolem = preload("res://scripts/world/workshop_golem.gd")
const RegionBackdrop = preload("res://scripts/world/region_backdrop.gd")
const WorldExpedition = preload("res://scripts/world/world_expedition.gd")
const RegionAdventure = preload("res://scripts/world/region_adventure.gd")
const SideEncounter = preload("res://scripts/world/side_encounter.gd")
const FieldSite = preload("res://scripts/world/field_site.gd")
const FieldErrand = preload("res://scripts/world/field_errand.gd")
const BrokenThing = preload("res://scripts/world/broken_thing.gd")
const SunkenWalkway = preload("res://scripts/world/sunken_walkway.gd")
const WispTrail = preload("res://scripts/world/wisp_trail.gd")
var _wisp_points: Dictionary = {}
const HuntTrail = preload("res://scripts/world/hunt_trail.gd")
var hunt_trail: Node3D
var region_adventure: Node3D
var expedition: Node3D
const ExplorationSeal = preload("res://scripts/world/exploration_seal.gd")

var death_screen: GameWindow
var _death_tip: Label
var _death_summary: Label
var _combat_events: Array[String] = []
var guardian_guide: GameWindow   ## návod k prvnímu bossovi (jen při prvním příchodu)
var dialog: DialogBox
var quest_editor: QuestEditor
var journal: Journal
var guide_book: GuideBook
var gear_shop: GearShop
var inventory: InventoryUI
var character_menu: GameWindow
const LootPickup = preload("res://scripts/world/loot_pickup.gd")
const CharacterMenu = preload("res://scripts/ui/character_menu.gd")
var smithy: SmithyUI
const FIRST_ARENA := "res://scenes/main/boss_r1.tscn"
const FIRST_ARENA_REWARD := "arena_reward_inside:boss_r1"
const FIRST_ARENA_CLEARED := "arena_reward:boss_r1"
const VICTORY_FILM_DELAY := 1.35   ## film po porážce bosse začne až po vítězném nápisu
const FirstPersonHands = preload("res://scripts/ui/first_person_hands.gd")
var _first_person_hands: Control
var build_editor: BuildEditor
var knowledge_tree: KnowledgeTree
var skill_tree_ui: SkillTreeUI
var notice_board: NoticeBoardUI
var master_mode_ui: MasterModeUI
var pause_menu: PauseMenu
var windows: Array = []
var _minimap: Control
var _quest_navigation: RefCounted
var _quest_scrolls: Control
const QuestScrolls = preload("res://scripts/ui/quest_scrolls.gd")
var region_map: GameWindow
var _cursor_captured := false
var _sun: DirectionalLight3D
var _environment: Environment
var _ambient: AmbientParticles
var _extra_lights: Array[OmniLight3D] = []      ## jen ve vyšší kvalitě


func _ready() -> void:
	add_to_group("game_root")
	LanguageTools.ensure(GameState.coding_language)
	# spuštění scény napřímo (bez hlavního menu / testy): založ novou hru
	GameState.ensure_starter_gear()
	scene_path = scene_file_path
	if map_path.get_file() == "world.txt" and WorldTerrain.load_data():
		_enter_world_sector()
	GameState.region = region
	if scene_path != "":
		GameState.region_scene = scene_path
	root3d = Node3D.new()
	root3d.name = "World3D"
	add_child(root3d)
	_build_environment(root3d)

	world = GridWorld.new()
	world.name = "Grid"
	world.hide_gate_model = scene_path == FIRST_ARENA
	if map_path.get_file() in ["compiler_gate.txt", "memory_forge.txt"]:
		world.ground_tint = Color("#b5a69c")
	world.torch_energy = torch_energy if torch_energy > 0.0 else (0.9 if sun_energy >= 0.8 else 1.7)
	var village_before_trial := not world_mode and map_path == "res://data/maps/village.txt" and not Quests.check("quest_done:r1_boss")
	if world_mode:
		world.data_only = true
		var ox := int(sector_origin.x)
		var oz := int(sector_origin.z)
		world.outside_height = func(x: float, z: float): return WorldTerrain.height(x + ox, z + oz)
		world.streamed_tile = func(x: int, z: int): return WorldTerrain.tile_at(x + ox, z + oz)
		var reach := int(WorldTerrain.meta.get("territory", 110))
		world.view_rect = Rect2i(-reach, -reach, int(sector.size[0]) + reach * 2, int(sector.size[1]) + reach * 2)
		world.set_meta(&"world_origin", Vector2i(ox, oz))
		world.set_meta(&"scene_path", scene_path)
	Quests.use_world_sites(world_mode)
	if world_mode:
		world.load_world_crop(map_path, int(sector_origin.x), int(sector_origin.z))
	else:
		world.load_file("res://data/maps/village_core.txt" if village_before_trial else map_path)
	root3d.add_child(world)
	if world_mode:
		terrain = WorldTerrain.kept if is_instance_valid(WorldTerrain.kept) else WorldTerrain.new()
		WorldTerrain.kept = null
		terrain.position = -sector_origin
		terrain.torch_energy = world.torch_energy
		root3d.add_child(terrain)
	if region == 5 and not map_path.get_file().begins_with("boss_"):
		_light_swamp_crossings()
	var surroundings := "village_core" if village_before_trial else map_path.get_file().get_basename()
	if not world_mode:
		RegionBackdrop.add(root3d, world.map_size, surroundings, fog_color, world)

	player = Player.new()
	player.name = "Player"
	var requested: Vector3 = GameState.pending_spawn if GameState.pending_spawn != null else world.player_start
	var gate_arrival := GameState.pending_gate_arrival
	GameState.pending_gate_arrival = false
	player.position = world.safe_spawn(requested) + Vector3(0, 0.05, 0)
	if world_mode:
		player.position = world.nearest_walkable(requested) + Vector3(0, 0.05, 0)      # stará uložená pozice může být ve zdi či řece
	_entry_spawn = player.position
	_safe_point = player.position
	root3d.add_child(player)
	if world_mode:
		terrain.target = player
		terrain.ensure_around(player.position + sector_origin, 2)
	# D-181: atmosféra regionu (světlušky, popel, prach…) kolem hráče
	_apply_ambient()
	if not GameState.pending_stats.is_empty():
		player.hp = clampi(int(GameState.pending_stats.hp), 1, player.max_hp)
		player.mana = GameState.pending_stats.mana
	GameState.pending_spawn = null
	GameState.pending_stats = {}

	camera = FollowCamera.new()
	camera.name = "Camera"
	camera.target = player
	root3d.add_child(camera)
	camera.current = true
	var entrance := RegionTravel.entrance_direction(world, player.position) if gate_arrival else Vector3.ZERO
	camera.face_inward(entrance)
	if world_mode:
		camera.far = 900.0
		if GameState.pending_camera_yaw != null:
			camera.yaw_degrees = float(GameState.pending_camera_yaw)
			_arrived_by_road = true
		GameState.pending_camera_yaw = null
	camera.snap_to_target(entrance * 1.5)
	player.set_camera(camera)
	player.world = world
	Audio.play_music(_scene_music())

	for sp in world.spawns:
		var spot := monster_spot(sp.pos) if sp.kind != "dummy" else sp.pos as Vector3
		if spot != Vector3.INF:
			spawn_enemy(sp.kind, spot, sp.get("variant", ""))
	if not village_before_trial:
		_place_field_quests()
	if not village_before_trial:
		_place_town_life()
	_place_entrance_landmark()
	_place_side_encounters(village_before_trial)
	var adventure_key := map_path.get_file().get_basename()
	if adventure_key in RegionAdventure.DATA:
		region_adventure = RegionAdventure.new()
		region_adventure.game = self
		region_adventure.region_key = adventure_key
		root3d.add_child(region_adventure)
	if adventure_key in WorldExpedition.MAPS:
		expedition = WorldExpedition.new()
		expedition.game = self
		expedition.map_key = adventure_key
		root3d.add_child(expedition)
	WorldExpedition.grant_legacy_relics.call_deferred()
	if map_path.get_file() == "forest.txt":
		_light_forest_route()
	for n in world.npcs:
		if n.get("shared_contact", false):
			continue
		var npc := NpcFigure.new()
		npc.sprite_name = n.sprite
		npc.display_name = n.get("display_name", "")
		npc.npc_type = n.get("type", "")
		npc.position = n.pos
		root3d.add_child(npc)
	for c in world.chests:
		spawn_chest(c.kind, c.pos, c.get("objective", ""))
	var chest_rewards: Dictionary = GameState.pending_chest_loot.get(GameState.region_scene, {})
	for id in chest_rewards:
		LootPickup.spawn_chest_reward(root3d, player, id, chest_rewards[id])
	for it in world.interactables:
		if it.kind == "sunken_walkway":
			var walk := SunkenWalkway.new()
			walk.game = self
			walk.position = it.pos
			root3d.add_child(walk)
			continue
		if it.kind == "wisp_den" or it.kind == "wisp_nest":
			_wisp_points[it.kind] = it.pos
			continue
		if it.kind == "broken":
			var thing := BrokenThing.new()
			thing.kind = it.what
			thing.game = self
			thing.position = it.pos
			root3d.add_child(thing)
			continue
		if it.kind == "workshop_golem":
			var construct := WorkshopGolem.new()
			construct.position = it.pos
			root3d.add_child(construct)
			continue
		if it.kind == "hunt_sign":
			if not is_instance_valid(hunt_trail):
				hunt_trail = HuntTrail.new()
				hunt_trail.game = self
				root3d.add_child(hunt_trail)
			hunt_trail.add_sign(it.sign, it.pos)
			continue
		if it.kind in GridWorld.EXPLORATION_SEALS.values():
			var seal := ExplorationSeal.new()
			seal.game = self
			seal.kind = it.kind
			seal.position = it.pos
			root3d.add_child(seal)
			continue
		var ip := InteractPoint.new()
		ip.kind = it.kind
		ip.position = it.pos
		root3d.add_child(ip)
	if _wisp_points.has("wisp_den") and _wisp_points.has("wisp_nest"):
		var trail := WispTrail.new()
		trail.game = self
		trail.world = world
		trail.den = _wisp_points.wisp_den
		trail.nest = _wisp_points.wisp_nest
		root3d.add_child(trail)
	for i in world.portals.size():
		if world.portals[i] == null:
			continue
		var cfg: Dictionary = portals[i] if i < portals.size() else {}
		if world_mode and str(cfg.get("scene", "")).get_file().get_basename() in RegionTravel.MAPS:
			continue   # do sousedního regionu se jde po silnici, průchod hlídá stráž
		var revisit: bool = cfg.get("scene", "") == FIRST_ARENA and FIRST_ARENA_REWARD in GameState.flags
		if scene_path == FIRST_ARENA or (Quests.check(cfg.get("hide_after", "")) and not revisit):
			continue
		var p := Portal.new()
		p.position = world.portals[i]
		p.target_scene = cfg.get("scene", "")
		p.region_gate = scene_path.get_file().get_basename() in RegionTravel.MAPS and p.target_scene.get_file().get_basename() in RegionTravel.MAPS
		if p.region_gate:
			p.road_player = player
			p.road_direction = -1.0 if p.position.x < world.map_size.x * 0.5 else 1.0
		p.target_spawn = RegionTravel.arrival(p.target_scene, scene_path, cfg.get("spawn", Vector3.ZERO), p.region_gate)
		p.requires = "" if revisit else cfg.get("requires", "")
		p.label = RegionTravel.label_for(p.target_scene)
		p.trial_portal = p.target_scene.get_file().begins_with("boss_")
		root3d.add_child(p)
	if world_mode:
		_place_wild_places()
		wild_spawner = WildSpawner.new()
		wild_spawner.game = self
		add_child(wild_spawner)
		var work := WorkLife.new()        # D-277: lidé při práci a veslice, v souřadnicích světa
		work.name = "WorkLife"
		work.game = self
		work.position = -sector_origin
		root3d.add_child(work)
	if world.waystone != Vector3.INF:
		var stone := TravelObelisk.new()
		stone.position = world.waystone
		root3d.add_child(stone)
	_restore_arena_rewards()
	var first_arena_cleared := scene_path == FIRST_ARENA and FIRST_ARENA_CLEARED in GameState.flags
	if first_arena_cleared:
		_show_first_arena_victory()
	elif world.boss_spawn != Vector3.INF:
		boss = Boss.new()
		boss.name = "Boss"
		boss.position = world.boss_spawn + Vector3(0, 0.05, 0)
		for key in ["boss_id", "display_name", "sprite_name", "max_hp", "phases", "sprite_scale"]:
			if boss_config.has(key):
				boss.set(key, boss_config[key])
		root3d.add_child(boss)

	var vignette_layer := CanvasLayer.new()
	vignette_layer.layer = 0
	add_child(vignette_layer)
	var vignette := ColorRect.new()
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var vm := ShaderMaterial.new()
	vm.shader = load("res://shaders/vignette.gdshader")
	vignette.material = vm
	vignette_layer.add_child(vignette)

	ui = CanvasLayer.new()
	ui.name = "UI"
	ui.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(ui)
	danger_overlay = DangerOverlay.new()
	ui.add_child(danger_overlay)
	danger_overlay.bind(player)
	_first_person_hands = FirstPersonHands.new()
	_first_person_hands.player = player
	ui.add_child(_first_person_hands)
	_set_camera_perspective(Settings.first_person)
	hud = Hud.new()
	hud.name = "Hud"
	hud.map_available = tutorial.is_empty()
	ui.add_child(hud)
	hud.bind_player(player)
	hud.character_stats_requested.connect(_open_character_stats)
	hud.camera_perspective_requested.connect(_toggle_camera_perspective)
	spell_editor = SpellEditor.new()
	spell_editor.name = "SpellEditor"
	ui.add_child(spell_editor)

	hack_system = HackSystem.new()
	hack_system.name = "HackSystem"
	hack_system.process_mode = Node.PROCESS_MODE_ALWAYS
	hack_system.player = player
	add_child(hack_system)
	hack_editor = HackEditor.new()
	hack_editor.name = "HackEditor"
	hack_editor.hack_system = hack_system
	ui.add_child(hack_editor)
	hack_system.editor = hack_editor
	hack_system.session_ended.connect(func(r): if r.has("message") and r.get("outcome", "") != "broken": hud.log_message(str(r.message), "warning"))
	_build_windows()
	_build_death_screen()
	player.died.connect(_show_death_screen)
	player.damaged.connect(_on_combat_damage)
	var sections := {"journal": journal, "character": character_menu, "skills": skill_tree_ui, "knowledge": knowledge_tree}
	if hud.map_available:
		_quest_navigation = QuestNavigation.new(world, player, self)
		region_map = RegionMap.new(world, player, region, _quest_navigation)
		ui.add_child(region_map)
		journal.trackable = func(id): return _quest_navigation.routes().any(func(route): return route.id == id)
		journal.tracked_id = func(): return _quest_navigation.selected_id
		windows.append(region_map)
		sections.map = region_map
		var sidebar := VBoxContainer.new()
		sidebar.name = "HudMap"
		sidebar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		sidebar.add_theme_constant_override("separation", 6)
		hud.add_child(sidebar)

		var location := Label.new()
		location.name = "LocationName"
		location.text = RegionTravel.label_for(scene_path)
		if location.text.is_empty() and scene_path.get_file().begins_with("boss_"):
			location.text = boss.display_name if boss else ""
		location.add_theme_stylebox_override("normal", Hud.hud_frame())
		location.add_theme_color_override("font_color", UiTheme.ACCENT)
		location.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		location.mouse_filter = Control.MOUSE_FILTER_PASS
		location.visible = not location.text.is_empty()
		sidebar.add_child(location)

		var mini := LocalMap.new()
		mini.size_flags_vertical = Control.SIZE_EXPAND_FILL
		mini.custom_minimum_size.y = 42
		sidebar.add_child(mini)
		mini.bind(world, player, _quest_navigation)
		mini.resized.connect(mini.refresh)

		var tasks := VBoxContainer.new()
		tasks.name = "HudQuests"
		tasks.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tasks.add_theme_constant_override("separation", int(Hud.COLUMN_GAP))
		hud.add_child(tasks)

		var objective_card := PanelContainer.new()
		objective_card.name = "MainObjective"
		objective_card.mouse_filter = Control.MOUSE_FILTER_IGNORE
		objective_card.add_theme_stylebox_override("panel", Hud.hud_frame())
		tasks.add_child(objective_card)
		var objective_row := HBoxContainer.new()
		objective_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		objective_row.add_theme_constant_override("separation", 6)
		objective_card.add_child(objective_row)
		var objective := Label.new()
		objective.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		objective.max_lines_visible = 3
		objective.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		objective.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		objective.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		objective.mouse_filter = Control.MOUSE_FILTER_PASS
		objective_row.add_child(objective)
		objective_arrow = ObjectiveArrow.new()
		objective_arrow.navigation = _quest_navigation
		objective_arrow.player = player
		objective_arrow.camera = camera
		objective_arrow.hide()
		objective_row.add_child(objective_arrow)

		var region_name := location.text
		var refresh_objective := func(_id := "", _state := ""):
			# D-194: pokrok regionu u jména ukazuje, kolik úkolů zbývá do strážce.
			var progress := Quests.region_progress(region) if region > 0 else Vector2i.ZERO
			if progress.y > 0 and not region_name.is_empty():
				location.text = "%s  %d/%d" % [region_name, progress.x, progress.y]
				location.tooltip_text = ("%s · hotové úkoly %d z %d" if Loc.language == "cs" else "%s · %d of %d quests done") % [region_name, progress.x, progress.y]
			var route: Dictionary = _quest_navigation.main_route()
			objective.text = "" if route.is_empty() else ("Hlavní: " if Loc.language == "cs" else "Main: ") + str(route.detail)
			objective_card.visible = mini.visible and not route.is_empty()
			objective.tooltip_text = "" if route.is_empty() else str(route.title) + " · " + str(route.detail)
		_objective_refresh = refresh_objective
		Quests.quest_changed.connect(_objective_refresh)
		refresh_objective.call()
		region_map.route_selected.connect(mini.refresh)
		_minimap = mini
		Quests.quest_changed.connect(_refresh_quest_map)
		Quests.quest_changed.connect(_quest_sound)

		var shortcuts := hud.shortcut_hint()
		shortcuts.reparent(tasks, false)
		shortcuts.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		shortcuts.max_lines_visible = 2
		shortcuts.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		var scrolls := QuestScrolls.new()
		_quest_scrolls = scrolls
		scrolls.size_flags_vertical = Control.SIZE_EXPAND_FILL
		tasks.add_child(scrolls)
		var fit_scrolls := func():
			var map_rect: Rect2 = hud.layout.map
			var quest_rect: Rect2 = hud.layout.quest
			Hud.place(sidebar, Control.PRESET_TOP_LEFT, map_rect.position, map_rect.size)
			var task_top := quest_rect.position.y if mini.visible else map_rect.position.y
			location.visible = mini.visible and not location.text.is_empty()
			objective_card.visible = mini.visible and not objective.text.is_empty()
			var task_rect := Rect2(quest_rect.position.x, task_top, quest_rect.size.x, quest_rect.end.y - task_top)
			if not mini.visible:
				task_rect = hud.clear_of_boss(task_rect)
			Hud.place(tasks, Control.PRESET_TOP_LEFT, task_rect.position, task_rect.size)
			objective.add_theme_font_size_override("font_size", hud.layout.quest_font)
			objective_arrow.set_display_size(hud.layout.quest_font)
			scrolls.set_label_size(hud.layout.quest_font)
		hud.layout_changed.connect(fit_scrolls)
		mini.visibility_changed.connect(fit_scrolls)
		fit_scrolls.call()
	sections.guide = guide_book
	SectionBar.link(sections)
	if boss:
		boss.announce.connect(hud.log_message)
		boss.shield_absorbed.connect(_on_boss_shield)
		boss.stunned.connect(func(_s, r): hud.show_banner(_stun_banner(r), Color("#ffd15c")))
		camera.secondary_target = boss
		camera.secondary_weight = 0.68
		camera.distance = 15.0
		_build_boss_bar()
		boss.defeated.connect(_on_boss_defeated)
		if BossIntro.wanted(self):
			_start_boss_intro()
		else:
			_after_boss_intro()
		if scene_path.get_file().begins_with("boss_") and "arena_reward:" + scene_path.get_file().get_basename() in GameState.flags:
			_recover_completed_arena.call_deferred()
	if tutorial != "":
		Tutorial.attach(self)
		if Tutorial.panel and Tutorial.game == self:
			Tutorial.panel.window_visibility_changed.connect(_refresh_hud_windows)
	elif region == 1 and scene_path.ends_with("village.tscn"):
		Knowledge.refresh_board()      # nové výzvy při každém návratu do vesnice (DESIGN_ONBOARDING §7)
	for window in windows + [dialog, spell_editor, hack_editor]:
		window.visibility_changed.connect(_refresh_hud_windows)
	if world_mode and _arrived_by_road:
		hud.show_banner(RegionTravel.label_for(scene_path), Color("#ffe4aa"))   # vstup do dalšího kraje
	_arrival_films.call_deferred()


func _light_forest_route() -> void:
	for entry in [[Vector3(8.5, 2.4, 42.5), Color("#ffc18a")], [Vector3(94.5, 2.4, 58.2), Color("#ffd199")], [Vector3(114.5, 2.6, 62.4), Color("#ffc083")]]:
		var light := OmniLight3D.new()
		light.position = entry[0]
		light.light_color = entry[1]
		light.light_energy = 0.8
		light.omni_range = 5.5
		light.visible = Settings.graphics_quality > Settings.Graphics.PERFORMANCE
		root3d.add_child(light)
		_extra_lights.append(light)


func _place_entrance_landmark() -> void:
	var model := RegionTravel.entrance_landmark(scene_path)
	if model.is_empty():
		return
	var entries := world.portals.filter(func(point): return point != null and (point.x < 8.0 or point.x > world.map_size.x - 8.0))
	if entries.is_empty() or (region >= 10 and not entries.any(func(gate): return gate.distance_to(world.player_start) < 6.0)):
		entries.append(world.player_start)
	for gate: Vector3 in entries:
		_place_gate_landmark(model, gate)


func _place_gate_landmark(model: String, gate: Vector3) -> void:
	var cell := Vector2i(floori(gate.x), floori(gate.z))
	var inward := 1 if gate.x < world.map_size.x * 0.5 else -1
	for offset: Vector2i in [Vector2i(2, 2), Vector2i(2, -2), Vector2i(3, 3), Vector2i(3, -3), Vector2i(4, 3), Vector2i(4, -3), Vector2i(1, 3), Vector2i(1, -3)]:
		offset *= Vector2i(inward, inward)
		var site := cell + offset
		if world.cell_char(site.x, site.y) not in [".", ",", "d", "m", "_", "s"]:
			continue
		var point := world.grounded(Vector3(site.x + 0.5, 0, site.y + 0.5))
		if world.npcs.any(func(n): return n.pos.distance_to(point) < 2.0) or world.waystone.distance_to(point) < 2.0:
			continue
		var landmark := Visual.model(model)
		landmark.name = "EntranceLandmark"
		if model in ["city_arcade", "forge_chimney", "mountain_cairn"]:
			landmark.rotation_degrees.y = -90.0 * inward
		landmark.position = point
		if region >= 10:
			_build_gateway_landmark(landmark, inward)
		if region == 5:
			_add_swamp_lantern(landmark, Vector3(0, 1.35, 0))
		root3d.add_child(landmark)
		break


func _build_gateway_landmark(landmark: Node3D, inward: int) -> void:
	match region:
		10, 13:
			var forge := OmniLight3D.new()
			forge.position = Vector3(0, 0.85, 0)
			forge.light_color = Color("#ff9a48")
			forge.light_energy = 2.8
			forge.omni_range = 5.2
			landmark.add_child(forge)
			landmark.add_child(Visual.model("event_forge_blocks"))
		12:
			# Jeřáb s břemenem je vidět nad vozem od brány.
			var crane := Visual.model("event_crane")
			crane.position = Vector3(0, 0, 0.55)
			crane.rotation.y = 0.0 if inward > 0 else PI
			landmark.add_child(crane)
			landmark.add_child(Visual.model("event_cargo"))
		14:
			landmark.add_child(Visual.model("event_court_steps"))
		11, 15, 16, 17:
			var crest := Visual.model("banner_2", false)
			crest.position = Vector3(0.6 * inward, 0, 0.6)
			landmark.add_child(crest)


## Lucerny tam, kde cesta vede těsně podél vody nebo přes most.
func _light_swamp_crossings() -> void:
	var lamps: Array[Vector2i] = []
	for z in world.map_size.y:
		for x in world.map_size.x:
			var shore := Vector2i(x, z)
			if world.cell_char(x, z) not in [".", ",", "d", "m"]:
				continue
			var around := ""
			for dz in range(-1, 2):
				for dx in range(-1, 2):
					around += world.cell_char(x + dx, z + dz)
			if not (("=" in around and "~" in around) or "B" in around):
				continue
			if lamps.any(func(other: Vector2i): return other.distance_to(shore) < 9.0):
				continue
			lamps.append(shore)
			_add_swamp_lantern(world, world.grounded(Vector3(x + 0.5, 0, z + 0.5), 1.35))


func _add_swamp_lantern(parent: Node3D, at: Vector3) -> void:
	var lantern := Visual.model("event_lantern")
	lantern.position = at - Vector3.UP * 1.35     # počátek modelu je na zemi, světlo 1,35 nad ní
	parent.add_child(lantern)
	var glow := OmniLight3D.new()
	glow.position = at
	glow.light_color = Color("#ffd086")
	glow.light_energy = 1.8
	glow.omni_range = 4.3
	parent.add_child(glow)


func _place_side_encounters(village_before_trial: bool) -> void:
	var map_name := map_path.get_file().get_basename()
	if (map_name != "village" or village_before_trial) and map_name != "warehouses":
		return
	var origin := Vector2i(floori(world.player_start.x), floori(world.player_start.z))
	var best := Vector2i(-1, -1)
	var distance := INF
	for z in range(origin.y - 20, origin.y + 21):
		for x in range(origin.x - 20, origin.x + 21):
			var cell := Vector2i(x, z)
			var steps := origin.distance_to(cell)
			if steps < 5 or steps >= distance or world.cell_char(x, z) not in ["=", "c", "s", "p", "."]:
				continue
			var open := true
			for dx in range(-2, 3):
				for dz in range(5):
					open = open and world.is_walkable(cell + Vector2i(dx, dz))
			if map_name == "warehouses":
				for dx in range(1, 7):
					open = open and world.is_walkable(cell + Vector2i(dx, 0))
			if open:
				best = cell
				distance = steps
	if best.x < 0:
		return
	if map_name == "village":
		_add_side_encounter("merchant", best)
	else:
		_add_side_encounter("chain", best)
		_add_side_encounter("cargo", best + Vector2i(6, 0))


func _add_side_encounter(kind: String, cell: Vector2i) -> void:
	var encounter := SideEncounter.new()
	encounter.game = self
	encounter.kind = kind
	encounter.position = world.grounded(Vector3(cell.x + 0.5, 0.0, cell.y + 0.5))
	root3d.add_child(encounter)


func _place_field_quests() -> void:
	var contacts := {}
	for q in Quests.field_by_map.get(map_path.get_file().get_basename(), []):
		if not contacts.has(q.giver):
			contacts[q.giver] = true
			world.npcs.append({"pos": world.grounded(FieldSite.center(q.contact)), "sprite": q.sprite, "type": q.giver,
				"display_name": Loc.pick(q, "giver"), "shared_contact": q.get("shared_contact", false)})
		var site: Node3D = FieldErrand.new() if FieldErrand.handles(q.action) else FieldSite.new()
		site.quest = q
		site.game = self
		site.position = world.grounded(FieldSite.center(q.site))
		root3d.add_child(site)


## D-273: obyvatelé a obchodníci měst.
func _place_town_life() -> void:
	var town: Dictionary = TownLife.data().maps.get(map_path.get_file().get_basename(), {})
	var homes: Array = town.get("folk", []).duplicate()
	if world_mode:                        # lidé z osad podél cest; data mají v souřadnicích světa
		for who: Dictionary in WorkLife.data().walkers:
			homes.append({"cell": [who.cell[0] - sector_origin.x, who.cell[1] - sector_origin.z], "job": who.job, "town": "osada"})
	if homes.is_empty():
		return
	for vendor: Dictionary in town.get("vendors", []):
		var npc := NpcFigure.new()
		npc.npc_type = Market.PREFIX + str(vendor.kind)
		npc.sprite_name = Market.KINDS[vendor.kind].sprite
		npc.display_name = Market.title(npc.npc_type)
		npc.position = world.grounded(FieldSite.center(vendor.cell))
		root3d.add_child(npc)
		world.npcs.append({"pos": npc.position, "sprite": npc.sprite_name, "type": npc.npc_type, "display_name": npc.display_name, "shared_contact": true})
	var life := TownLife.new()
	life.name = "TownLife"
	life.game = self
	life.homes = homes
	root3d.add_child(life)


func field_path_changed(cell: Vector2i) -> void:
	if is_instance_valid(_quest_navigation):
		_quest_navigation.update_tile(cell)


func _refresh_quest_map(id := "", state := "") -> void:
	if not is_instance_valid(_quest_navigation):
		return
	_quest_navigation.invalidate(id, state)
	_minimap.refresh()
	region_map.refresh_map()


func _refresh_hud_windows() -> void:
	var clear_view := not any_window_open()
	hud.visible = not (spell_editor.visible or quest_editor.visible or hack_editor.is_open())
	if clear_view and camera.first_person != Settings.first_person:
		_set_camera_perspective(Settings.first_person)
	_first_person_hands.visible = camera.first_person and clear_view and not player.is_dead
	_refresh_cursor()
	if is_instance_valid(_minimap):
		_minimap.visible = clear_view and not player.has_meta("adventure_save_position") and (not is_instance_valid(boss) or not boss.is_alive())
	if is_instance_valid(_quest_scrolls):
		_quest_scrolls.visible = clear_view and not player.has_meta("adventure_save_position") and (not is_instance_valid(boss) or not boss.is_alive())
	if is_instance_valid(Tutorial.panel) and Tutorial.game == self:
		Tutorial.panel.set_scroll_available(clear_view)


func _on_reward_message(text: String) -> void:
	hud.log_message(text, "print")


func _on_codex_unlocked(id: String) -> void:
	hud.log_message(("Kodex: " if Loc.language == "cs" else "Codex: ") + Codex.title(id), "info")


func _exit_tree() -> void:
	if _objective_refresh.is_valid() and Quests.quest_changed.is_connected(_objective_refresh):
		Quests.quest_changed.disconnect(_objective_refresh)
	if _cursor_captured:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	Tutorial.detach(self)


func _refresh_cursor() -> void:
	if get_tree().current_scene != self or DisplayServer.get_name() == "headless":
		return
	var capture := get_window().has_focus() and not any_window_open() and not Input.is_key_pressed(KEY_CTRL)
	if capture == _cursor_captured:
		return
	_cursor_captured = capture
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if capture else Input.MOUSE_MODE_VISIBLE
	if capture:
		player.mouse_look = true


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.keycode == KEY_CTRL:
		_refresh_cursor()
	if _cursor_captured and not any_window_open() and not get_tree().paused:
		if event is InputEventMouseMotion and (camera.first_person or not is_zero_approx(event.screen_relative.x)):
			player.mouse_look = true
			camera.look_with_mouse(event.screen_relative.x, event.screen_relative.y)
		elif event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.25):
			player.mouse_look = false


## D-158: výsledek úkolu se ukáže ve světě – nad zadavatelem vyskočí scénka a zajiskří to.
func _on_showcase(giver: String, text: String, ok: bool) -> void:
	hud.log_message(text, "print")
	var who: Node3D = null
	for n in get_tree().get_nodes_in_group("npcs"):
		if n.get("npc_type") == giver:
			who = n
			break
	if who == null:
		for n in get_tree().get_nodes_in_group("interactable"):
			if n.get("kind") == giver:
				who = n
				break
	var at: Vector3 = (who.global_position if who else player.global_position) + Vector3(0, 2.6, 0)
	SpellEffects.float_text(root3d, at, text if text.length() <= 46 else text.substr(0, 44) + "…", Color("#ffe8a8") if ok else Color("#ff9a8a"), 40, 4.0)
	Fx.burst(root3d, at - Vector3(0, 0.6, 0), 4 if ok else 1, 24)
	Audio.play_sfx("level_up" if ok else "error", -6.0)


func _build_windows() -> void:
	dialog = DialogBox.new()
	ui.add_child(dialog)
	quest_editor = QuestEditor.new()
	quest_editor.showcase_shown.connect(_on_showcase)
	quest_editor.badges_earned.connect(func(text: String): hud.log_message(text, "print"))
	journal = Journal.new()
	guide_book = GuideBook.new()
	gear_shop = GearShop.new()
	dialog.shop_requested.connect(gear_shop.open_for)
	inventory = InventoryUI.new(true)
	smithy = SmithyUI.new()
	pause_menu = PauseMenu.new()
	pause_menu.guide_requested.connect(guide_book.open)
	build_editor = BuildEditor.new(true)
	character_menu = CharacterMenu.new(inventory, build_editor)
	knowledge_tree = KnowledgeTree.new()
	skill_tree_ui = SkillTreeUI.new()
	skill_tree_ui.reactions_requested.connect(guide_book.open_at.bind("Mixing spells"))
	notice_board = NoticeBoardUI.new()
	notice_board.quest_editor = quest_editor
	master_mode_ui = MasterModeUI.new()
	master_mode_ui.quest_editor = quest_editor
	for w in [quest_editor, journal, guide_book, gear_shop, character_menu, smithy, pause_menu, knowledge_tree, skill_tree_ui, notice_board, master_mode_ui]:
		ui.add_child(w)
		windows.append(w)
	Quests.request_ui.connect(_on_request_ui)
	Quests.reward_message.connect(_on_reward_message)
	Equipment.message.connect(hud.log_message)
	GameState.codex_unlocked.connect(_on_codex_unlocked)
	Codex.open_requested.connect(_open_codex)
	GameState.level_up.connect(_on_level_up)
	player.caster.cast_result.connect(_on_cast_result)


## Návod k prvnímu bossovi (při prvním příchodu do arény): štít, hack, odraz a omráčení. Boss mezitím čeká.
## Stejný text je v Příručce (Boj s bossy).
func _show_guardian_guide() -> void:
	var cs := Loc.language == "cs"
	var w := GameWindow.new("Jak porazit Strážce Typů" if cs else "How to beat the Type Guardian", "book", Vector2(800, 370))
	w.name = "GuardianGuide"
	w.pauses = false
	var hack := Controls.key_caption("hack")
	var language := CodeLanguage.current()
	var target := "[code]%s[/code]" % language.profile.hack_target
	var reflection := "[code]%s[/code]" % language.profile.hack_reflection
	var lines := [
		"První střela je cvičná a nezraní tě. Až poletí, stiskni [b]%s[/b]." % hack,
		"V editoru najdi řádek %s. Určuje, koho střela zasáhne. Zkus ji vrátit Strážci." % target,
	] if cs else [
		"The first bolt is for practice and cannot hurt you. While it flies, press [b]%s[/b]." % hack,
		"Find the line %s. It selects the target. Try sending the bolt back at the Guardian." % target,
	]
	var text := RichTextLabel.new()
	text.bbcode_enabled = true
	text.fit_content = true
	text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	text.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	text.add_theme_color_override("default_color", w.ink())
	text.text = "\n\n".join(PackedStringArray(lines))
	w.body.add_child(text)
	var hint := Button.new()
	hint.text = "Ukázat přesnou úpravu" if cs else "Show the exact change"
	hint.pressed.connect(func():
		text.append_text("\n\n" + (("Změň %s na %s." if cs else "Change %s to %s.") % [target, reflection]))
		hint.hide())
	w.body.add_child(hint)
	var ok := Button.new()
	ok.text = "Rozumím, do boje!" if cs else "Got it, let's fight!"
	ok.pressed.connect(func():
		boss.practice_next_cast = true
		w.close())
	w.body.add_child(ok)
	boss.hold = true
	w.visibility_changed.connect(func():
		if not w.visible:
			boss.hold = false
			if not GameState.flags.has("guardian_guide_seen"):
				GameState.flags.append("guardian_guide_seen"))
	ui.add_child(w)
	windows.append(w)
	guardian_guide = w
	w.open.call_deferred()


func _build_death_screen() -> void:
	var cs := Loc.language == "cs"
	death_screen = GameWindow.new("Padl jsi" if cs else "You fell", "book", Vector2(680, 290))
	death_screen.dismissible = false
	death_screen.body.add_child(death_screen.label(
		"Vrať se na místo, kde jsi vstoupil do oblasti." if cs else "Return to where you entered this area."))
	_death_summary = death_screen.label("")
	_death_summary.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	death_screen.body.add_child(_death_summary)
	_death_tip = death_screen.label("", 20)
	_death_tip.add_theme_color_override("font_color", Color("#a9e3ce"))
	death_screen.body.add_child(_death_tip)
	death_screen.resized.connect(_fit_death_screen)
	death_screen.panel.minimum_size_changed.connect(_fit_death_screen, CONNECT_DEFERRED)
	var retry := Button.new()
	retry.text = "Oživit se" if cs else "Respawn"
	death_screen.body.add_child(retry)
	retry.pressed.connect(_respawn)
	death_screen.visibility_changed.connect(func():
		if death_screen.visible:
			retry.grab_focus())
	ui.add_child(death_screen)
	windows.append(death_screen)


func _record_combat_event(event: String) -> void:
	if not _combat_events.is_empty() and _combat_events.back() == event:
		return
	_combat_events.append(event)
	if _combat_events.size() > 3:
		_combat_events.pop_front()


func _on_combat_damage(amount: int, source: Node) -> void:
	var cs := Loc.language == "cs"
	var attacker := ""
	if source is Boss:
		attacker = source.display_name
	elif source is Enemy:
		attacker = str(source.config.get("name", ""))
	if attacker.is_empty():
		_record_combat_event(("Ztráta %d HP." if cs else "Lost %d HP.") % amount)
	else:
		_record_combat_event(("%s ti ubral %d HP." if cs else "%s dealt %d damage.") % [attacker, amount])


func _on_boss_shield(blocked: bool) -> void:
	var cs := Loc.language == "cs"
	if blocked:
		_record_combat_event("Bossův štít pohltil celé kouzlo." if cs else "The boss shield absorbed your spell.")
	else:
		_record_combat_event("Bossův štít zeslabil tvé kouzlo." if cs else "The boss shield weakened your spell.")


func _show_death_screen() -> void:
	_death_summary.visible = not _combat_events.is_empty()
	_death_summary.text = ("Poslední události v boji" if Loc.language == "cs" else "Recent combat events")
	for event in _combat_events:
		_death_summary.text += "\n• " + event
	_death_tip.text = boss.defeat_tip() if is_instance_valid(boss) else ""
	_death_tip.visible = not _death_tip.text.is_empty()
	death_screen.open()
	_fit_death_screen.call_deferred()


func _fit_death_screen() -> void:
	var room := (get_viewport().get_visible_rect().size - Vector2(32, 32)).max(Vector2.ONE)
	var target := death_screen.win_size.max(death_screen.panel.get_combined_minimum_size())
	Hud.place(death_screen.panel, Control.PRESET_CENTER, -target * 0.5, target)
	death_screen.panel.pivot_offset = target * 0.5
	death_screen.panel.scale = Vector2.ONE * minf(1.0, minf(room.x / target.x, room.y / target.y))


func _respawn() -> void:
	if not player.is_dead:
		return
	GameState.pending_stats = {}
	GameState.change_region(scene_path, _safe_point, true)


func _open_codex(id: String) -> void:
	journal.open()
	journal.show_codex(id)


## D-195: vlastní zvuky přijetí a splnění úkolu (dřív jen obecné zvuky).
func _quest_sound(_id: String, state: String) -> void:
	if state == "active":
		Audio.play_sfx("quest_accept", -4.0)
	elif state == "done":
		Audio.play_sfx("quest_done", -3.0)


## Nápis po odražení nebo rozbití kouzla bosse.
static func _stun_banner(reason: String) -> String:
	if Loc.language == "cs":
		return "Odraženo!" if reason == "odraz" else "Kouzlo rozbito!"
	return "Reflected!" if reason == "odraz" else "Spell broken!"


func _on_level_up(lv: int) -> void:
	Equipment.fire_event(Equipment.RingEvent.LEVEL_UP, player)
	var cs := Loc.language == "cs"
	hud.show_banner(("Úroveň %d!" if cs else "Level %d!") % lv, Color("#9bd45c"))
	var points := [lv, int(Balance.build.points_per_level), int(Skills.data.points_per_level)]
	hud.log_message(("Nová úroveň %d: +1 bod do statistik, +%d body pro build(), +%d body dovedností (N)." if cs
		else "Level %d: +1 stat point, +%d points for build(), +%d skill points (N).") % points, "print")
	Audio.play_sfx("level_up")


func _on_cast_result(_slot: int, r: Dictionary) -> void:
	if r.get("reason", "") == "mana":
		_record_combat_event("Na další kouzlo nestačila mana." if Loc.language == "cs" else "You ran out of mana for your spell.")
	if r.ok and r.has("type") and r.type != "reflex":
		hud.log_message("%s ×%s" % [SpellRules.type_name(r.type), str(snappedf(r.multiplier, 0.01)).replace(".", ",")], "info")


func _on_request_ui(kind: String, arg: String) -> void:
	match kind:
		"open_quest": quest_editor.open_quest(arg)
		"retake_quest": quest_editor.open_retake(arg)
		"track_quest":
			if is_instance_valid(region_map):
				_quest_navigation.selected_id = arg
				region_map.open()
				region_map.route_selected.emit()
		"open_smithy": smithy.open_smithy()
		"open_altar": build_editor.open_altar()


func _open_character_stats() -> void:
	if not any_window_open() and not get_tree().paused:
		build_editor.open_altar()


func any_window_open() -> bool:
	if is_instance_valid(cinematic) and not cinematic.done:
		return true
	if is_instance_valid(Tutorial.panel) and Tutorial.game == self and Tutorial.panel.window_visible():
		return true
	if dialog.visible or spell_editor.visible or hack_editor.is_open():
		return true
	for w in windows:
		if w.visible:
			return true
	return false


func nearest_interactable() -> Node3D:
	var best: Node3D = null
	var best_d := 2.2
	for n in get_tree().get_nodes_in_group("interactable"):
		var d: float = n.global_position.distance_to(player.global_position)
		if d < best_d and not n.prompt().is_empty():
			best_d = d
			best = n
	return best


func _process(_delta: float) -> void:
	_safe_check -= _delta
	if _safe_check <= 0.0:
		_safe_check = 1.0
		_remember_safe_point()
	if world_mode and not _switching_sector and not player.is_dead and not player.has_meta("adventure_save_position"):
		var index := WorldTerrain.sector_index_at(player.global_position.x + sector_origin.x,
			player.global_position.z + sector_origin.z, sector_index)
		if index != sector_index:
			_switch_sector(index)
	if camera.first_person and not any_window_open() and not get_tree().paused:
		for device in Input.get_connected_joypads():
			var stick := Vector2(Input.get_joy_axis(device, JOY_AXIS_RIGHT_X), Input.get_joy_axis(device, JOY_AXIS_RIGHT_Y))
			if stick.length() > 0.22:
				camera.look_with_mouse(stick.x * _delta * 650.0, stick.y * _delta * 650.0)
				break
	if not any_window_open() and not get_tree().paused and not player.is_dead and camera.turn_with_keys(_delta):
		player.mouse_look = true
	if player.is_dead:
		_first_person_hands.hide()
	_refresh_cursor()
	if is_instance_valid(boss) and boss.is_alive() and is_instance_valid(hack_system):
		var shot := hack_system.nearest_hackable()
		var cs := Loc.language == "cs"
		if shot:
			var key := Controls.key_caption("hack")
			var hint := ("[%s] Hacknout střelu" if cs else "[%s] Hack projectile") % key
			if shot.is_charging():
				hint = ("Nabíjení · [%s] Hacknout" if cs else "Charging · [%s] Hack") % key
			hud.set_combat_tip(hint)
		else:
			hud.set_combat_tip(("[%s] Úskok" if cs else "[%s] Dodge") % Controls.key_caption("dash"))
	elif is_instance_valid(hack_system):      # hacknutelná střela monstra (D-275)
		var bolt := hack_system.nearest_hackable()
		hud.set_combat_tip("" if bolt == null else ("[%s] Hacknout střelu" if Loc.language == "cs" else "[%s] Hack projectile") % Controls.key_caption("hack"))
	var n := nearest_interactable() if not any_window_open() else null
	hud.set_prompt(n.prompt() if n else "")


func _unhandled_input(event: InputEvent) -> void:
	if any_window_open() or get_tree().paused:
		return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F7 and Equipment.has_relic("wisp_lantern"):
		WorldExpedition.light_lantern(player, expedition)
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("toggle_perspective"):
		_toggle_camera_perspective()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("interact"):
		var n := nearest_interactable()
		if n:
			get_viewport().set_input_as_handled()
			n.interact(self)
	elif event.is_action_pressed("guide_book") and not event.is_echo():
		guide_book.open()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("quest_log"):
		journal.open()
	elif event.is_action_pressed("character_stats"):
		_open_character_stats()
	elif event.is_action_pressed("inventory"):
		inventory.open()
	elif event.is_action_pressed("knowledge"):
		knowledge_tree.open()
	elif event.is_action_pressed("skills"):
		skill_tree_ui.open()
	elif region_map and event.is_action_pressed("toggle_map") and not event.is_echo():
		region_map.open()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("potion_health") or event.is_action_pressed("potion_mana"):
		if not player.is_dead:
			hud.log_message(player.drink("health" if event.is_action_pressed("potion_health") else "mana"))
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("pause"):
		pause_menu.open()
	elif event.is_action_pressed("quick_save") or event.is_action_pressed("quick_load"):
		get_viewport().set_input_as_handled()
		GameState.quick_key(self, event.is_action_pressed("quick_save"))


## D-190: cinematic příchodu bosse; návod ke Strážci až po něm. Filmový předěl bosse (Cinematics) hraje
## před ním a herní nástup pak běží zkráceně. Bez filmu (nebo už viděného) vše jako dosud.
func _start_boss_intro() -> void:
	var trigger := "boss:" + boss.boss_id
	var film := Cinematics.has_pending(trigger)
	await Cinematics.play_trigger(trigger)
	if film and (not is_inside_tree() or not is_instance_valid(boss)):
		return
	cinematic = BossIntro.new()
	cinematic.setup(self, film)
	cinematic.finished.connect(_after_boss_intro)
	add_child(cinematic)


## Filmový předěl po vítězství nad bossem – chvíli po pádu, ať dozní jeho poslední animace.
func _victory_film(boss_id: String) -> void:
	var trigger := "boss_defeated:" + boss_id
	if Cinematics.has_pending(trigger):
		await get_tree().create_timer(VICTORY_FILM_DELAY, true, false, true).timeout
	if is_inside_tree() and not GameState._region_change_pending:
		await Cinematics.play_trigger(trigger)


## Začátek druhého dějství: film při prvním příchodu do jeho oblastí (jen v aktuální scéně, ne v testech).
func _arrival_films() -> void:
	var current := get_tree().current_scene
	if region >= 10 and (current == self or current == null):
		Cinematics.play_trigger("act2")


func _after_boss_intro() -> void:
	if boss and boss.boss_id == "type_guardian" and not GameState.flags.has("guardian_guide_seen"):
		_show_guardian_guide()


## D-190: v aréně hraje vlastní skladba bosse (boss_<id>.ogg), jinak hudba scény.
func _scene_music() -> String:
	var map_name := map_path.get_file().get_basename()
	if map_name.begins_with("boss_") and not ("arena_reward:" + map_name in GameState.flags):
		var track := "boss_" + str(boss_config.get("boss_id", "type_guardian"))
		if Audio.has_music(track):
			return track
	return music


func _toggle_camera_perspective() -> void:
	if any_window_open() or get_tree().paused:
		return
	Settings.first_person = not camera.first_person
	_set_camera_perspective(Settings.first_person)
	Settings.save_settings()


func _set_camera_perspective(enabled: bool) -> void:
	camera.set_first_person(enabled)
	player.set_first_person(enabled)
	_first_person_hands.visible = enabled and not player.is_dead
	if is_instance_valid(hud):
		hud.show_camera_perspective(enabled)


func spawn_chest(kind: String, pos: Vector3, objective := "") -> Chest:
	var c := Chest.new()
	c.kind = kind
	c.objective = objective
	c.position = pos
	root3d.add_child(c)
	return c


func _on_boss_defeated(b: Boss) -> void:
	_refresh_hud_windows()
	hud.get_node("BossBar").hide()
	if scene_path == FIRST_ARENA:
		if FIRST_ARENA_CLEARED not in GameState.flags:
			GameState.flags.append(FIRST_ARENA_CLEARED)
			GameState.flags.append(FIRST_ARENA_REWARD)
			var bonus := Skills.roll_scroll("boss")
			if not bonus.is_empty():
				GameState.flags.append("arena_scroll:boss_r1:" + bonus)
		Quests.on_boss_defeated(b.boss_id)
		_show_first_arena_victory()
		hud.show_banner("Vítězství · truhla a portál jsou připravené" if Loc.language == "cs"
			else "Victory · the chest and exit portal are ready", Color("#f1cf8a"))
		if self == get_tree().current_scene:
			GameState.autosave()
		_victory_film(b.boss_id)
		return
	if self == get_tree().current_scene and scene_path.get_file().begins_with("boss_"):
		var arena := scene_path.get_file().get_basename()
		var reward := "arena_reward:" + arena
		if reward not in GameState.flags:
			GameState.flags.append(reward)
			var bonus := Skills.roll_scroll("boss")
			if not bonus.is_empty():
				GameState.flags.append("arena_scroll:" + arena + ":" + bonus)
		Quests.on_boss_defeated(b.boss_id)
		hud.show_banner("Vítězství · návrat k portálu" if Loc.language == "cs" else "Victory · returning to the portal", Color("#f1cf8a"))
		var film := Cinematics.has_pending("boss_defeated:" + b.boss_id)
		await _victory_film(b.boss_id)
		if not is_inside_tree():
			return
		if not film:
			await get_tree().create_timer(1.35, true, false, true).timeout
		_return_from_arena()
		return
	Quests.on_boss_defeated(b.boss_id)
	_victory_film(b.boss_id)
	spawn_chest("boss", b.global_position + Vector3(0, 0, 1.5))
	LootPickup.spawn(root3d, b.global_position + Vector3.UP * 0.55, player, 18 + region * 6, null, 12 + region * 3)
	var scroll := Skills.roll_scroll("boss")
	if scroll != "":
		ScrollPickup.spawn(root3d, b.global_position + Vector3(1.2, 0.5, 0.6), player, scroll, false)


func _return_from_arena() -> void:
	if portals.is_empty():
		return
	var destination: Dictionary = portals[0]
	GameState.change_region(destination.scene, RegionTravel.arrival(destination.scene, scene_path, destination.spawn), true)


func _recover_completed_arena() -> void:
	await get_tree().process_frame
	if self == get_tree().current_scene:
		_return_from_arena()


func _show_first_arena_victory() -> void:
	var destination: Dictionary = portals[0]
	var exit_portal := Portal.new()
	exit_portal.position = world.portals[0]
	exit_portal.target_scene = destination.scene
	exit_portal.target_spawn = RegionTravel.arrival(destination.scene, FIRST_ARENA, destination.spawn)
	exit_portal.trial_portal = true
	exit_portal.label = "Návrat do vesnice" if Loc.language == "cs" else "Return to the village"
	exit_portal.add_child(Visual.model("trial_portal", false))
	root3d.add_child(exit_portal)
	if FIRST_ARENA_REWARD not in GameState.flags:
		return
	var point := world.boss_spawn + Vector3(0, 0, 2)
	spawn_chest("boss", point)
	_spawn_arena_bonus("boss_r1", point + Vector3.RIGHT * 1.4)


func _restore_arena_rewards() -> void:
	for gate in portals:
		var arena: String = gate.scene.get_file().get_basename()
		if not GameState.flags.has("arena_reward:" + arena) or (arena == "boss_r1" and FIRST_ARENA_REWARD in GameState.flags):
			continue
		var point := RegionTravel.arrival(scene_path, gate.scene, world.player_start)
		var chest_pos := point + Vector3.RIGHT * 0.40
		spawn_chest("boss", chest_pos)
		_spawn_arena_bonus(arena, point)


func _spawn_arena_bonus(arena: String, point: Vector3) -> void:
	var claim := "arena_xp:" + arena
	if claim not in GameState.flags:
		LootPickup.spawn(root3d, point + Vector3.UP * 0.55, player, 18 + region * 6, null, 12 + region * 3, claim)
	for kind in ["element", "wisdom"]:
		var scroll_claim: String = "arena_scroll:" + arena + ":" + kind
		if scroll_claim in GameState.flags:
			ScrollPickup.spawn(root3d, point + Vector3(-0.4, 0.33, 0.3), player, kind, false, scroll_claim)


func _build_boss_bar() -> void:
	var panel := PanelContainer.new()
	panel.name = "BossBar"
	panel.add_theme_stylebox_override("panel", Hud.hud_frame(10))
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	panel.add_child(box)
	var label := Label.new()
	label.name = "BossName"
	label.text = "%s · 100 %% HP" % boss.display_name
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.max_lines_visible = 2
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_color_override("font_color", UiTheme.ACCENT)
	label.add_theme_color_override("font_shadow_color", Color.BLACK)
	label.add_theme_constant_override("shadow_offset_x", 2)
	label.add_theme_constant_override("shadow_offset_y", 2)
	box.add_child(label)
	boss_bar = ProgressBar.new()
	boss_bar.show_percentage = false
	boss_bar.custom_minimum_size.y = 14
	boss_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_bar.add_theme_stylebox_override("background", Hud.vital_track())
	boss_bar.max_value = boss.max_hp
	boss_bar.value = boss.hp
	boss_bar.add_theme_stylebox_override("fill", Hud.vital_fill(UiTheme.HP))
	box.add_child(boss_bar)
	hud.add_child(panel)
	var fit_bar := func():
		var rect: Rect2 = hud.layout.boss
		Hud.place(panel, Control.PRESET_TOP_LEFT, rect.position, Vector2(rect.size.x, 0))
	hud.layout_changed.connect(fit_bar)
	hud._fit_layout()      # i rada vpravo nahoře se musí vyhnout nové liště
	boss.health_changed.connect(func(hp, mx):
		boss_bar.max_value = mx
		boss_bar.value = hp
		var percent := ceili(100.0 * float(hp) / maxf(1.0, float(mx)))
		var status := ""
		if boss.is_stunned() and hp > 0:
			status = ("  ·  ŠTÍT DOLE · ÚTOČ!" if Loc.language == "cs" else "  ·  SHIELD DOWN · ATTACK!") if boss.boss_id == "type_guardian" \
				else ("  ·  Omráčen" if Loc.language == "cs" else "  ·  Stunned")
		label.text = "%s · %d %% HP%s" % [boss.display_name, percent, status])
	boss.stunned.connect(func(_duration, _reason):
		if boss.boss_id == "type_guardian":
			label.text = ("%s · ŠTÍT DOLE · ÚTOČ!" if Loc.language == "cs" else "%s · SHIELD DOWN · ATTACK!") % boss.display_name
			label.add_theme_color_override("font_color", Color("#7dffc2")))
	boss.shield_restored.connect(func():
		label.add_theme_color_override("font_color", UiTheme.ACCENT)
		label.text = "%s · %d %% HP" % [boss.display_name, ceili(100.0 * float(boss.hp) / boss.max_hp)])

## D-242: dřív se hráč po smrti vracel tam, kudy do kraje vstoupil (po načtení pozice uprostřed boje znovu do
## boje, ve světě až na hranici kraje). Teď se vrátí na poslední klidné místo: stál na zemi, na průchozím poli a
## v okruhu SAFE_RADIUS nebyl živý nepřítel. V aréně bosse platí dál místo vstupu. Nově postavení nepřátelé se
## od tohoto místa odsunou (away_from_entry), protože se stane místem příchodu.
const SAFE_RADIUS := 16.0

func _remember_safe_point() -> void:
	if not is_instance_valid(player) or player.is_dead or not player.is_on_floor() or is_instance_valid(boss):
		return
	var cell := Vector2i(floori(player.position.x), floori(player.position.z))
	if not world.is_walkable(cell):
		return
	for enemy in get_tree().get_nodes_in_group("enemies"):
		if enemy is Node3D and enemy.has_method("is_alive") and enemy.is_alive() \
				and enemy.global_position.distance_to(player.global_position) < SAFE_RADIUS:
			return
	_safe_point = player.position


## D-194: nepřítel z mapy nesmí stát hned u místa příchodu (v bažině hráč dostával zásahy dřív, než se pohnul).
const ENTRY_SAFE_RADIUS := 6.0

func away_from_entry(pos: Vector3) -> Vector3:
	var flat := Vector3(pos.x - _entry_spawn.x, 0.0, pos.z - _entry_spawn.z)
	if flat.length() >= ENTRY_SAFE_RADIUS:
		return pos
	var dir := flat.normalized() if flat.length() > 0.1 else Vector3.FORWARD
	for turn in [0.0, 0.6, -0.6, 1.2, -1.2, 2.0, -2.0, PI]:
		var d := dir.rotated(Vector3.UP, turn)
		for step in range(int(ENTRY_SAFE_RADIUS * 2), 25):
			var c := _entry_spawn + d * (step * 0.5)
			if world.is_walkable(Vector2i(floori(c.x), floori(c.z))):
				return Vector3(c.x, pos.y, c.z)
	return pos


## Místo pro monstrum z mapy: dál od příchodu a mimo město (D-272). INF = celé okolí je město, nepostaví se.
func monster_spot(pos: Vector3) -> Vector3:
	return world.outside_town(away_from_entry(pos))


func spawn_enemy(kind: String, pos: Vector3, variant := "") -> Enemy:
	var e := Enemy.new()
	e.kind = kind
	e.variant = variant
	e.name = "%s_%d" % [kind, enemies.size()]
	if world.has_relief() and world.cell_char(floori(pos.x), floori(pos.z)) != " ":
		pos = world.grounded(pos)
	e.position = pos + Vector3(0, 0.05, 0)
	world.get_parent().add_child(e)
	enemies.append(e)
	return e


func _build_environment(parent: Node3D) -> void:
	var env := Environment.new()
	var grade := LightGrade.new(ambient_color, sun_color, fog_color)
	var map_name := map_path.get_file().get_basename()
	env.background_mode = Environment.BG_COLOR
	env.background_color = grade.fog
	# Kobky, podzemní síně a arény používají mlhu i jako pozadí.
	if not map_name.begins_with("boss_") and map_name not in ["abyss", "core", "council_hall"]:
		var sky_material := ProceduralSkyMaterial.new()
		if map_name == "swamp":
			sky_material.sky_top_color = grade.fog.darkened(0.35)
			sky_material.sky_horizon_color = grade.fog.lightened(0.06)
			env.fog_sky_affect = 0.45
		else:
			sky_material.sky_top_color = Color("#496c89").lerp(grade.fog, 0.10)
			sky_material.sky_horizon_color = grade.fog.lerp(grade.sun, 0.28)
			env.fog_sky_affect = 0.12
		sky_material.sky_curve = 0.16
		sky_material.ground_horizon_color = sky_material.sky_horizon_color
		sky_material.ground_bottom_color = grade.fog
		var sky := Sky.new()
		sky.sky_material = sky_material
		sky.radiance_size = Sky.RADIANCE_SIZE_32
		sky.process_mode = Sky.PROCESS_MODE_QUALITY
		env.sky = sky
		env.background_mode = Environment.BG_SKY
		# Obloha slouží jako pozadí i v režimu Výkon. Materiály si zachovají původní osvětlení.
		env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = grade.ambient
	env.ambient_light_energy = ambient_energy
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 0.92
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_light_color = grade.fog
	# D-181: přízemní mlha v bažině a propasti (výšková mlha jen u země)
	if map_name in ["swamp", "abyss", "boss_r5", "boss_r6"]:
		env.fog_height = 0.6
		env.fog_height_density = 0.15 if map_name == "swamp" else 0.35
	env.fog_density = fog_density
	if world_mode:
		# D-223: řidší mlha – z cest je vidět celý kraj (hrady, lesy, hory); hustota podle nálady regionu
		env.fog_density = clampf(fog_density * 0.22, 0.0035, 0.011)
	env.glow_intensity = 0.45
	env.glow_bloom = 0.04
	env.glow_hdr_threshold = 1.0
	env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.05
	env.adjustment_contrast = 1.10
	var we := WorldEnvironment.new()
	we.environment = env
	parent.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.name = "Sun"
	sun.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	sun.rotation_degrees = sun_angle
	sun.light_color = grade.sun
	sun.light_energy = sun_energy
	sun.shadow_opacity = 0.85
	sun.shadow_blur = 1.5
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 30.0
	parent.add_child(sun)
	_sun = sun
	_environment = env
	Settings.graphics_changed.connect(_apply_graphics)
	_apply_graphics()


func _apply_graphics() -> void:
	var rich := Settings.graphics_quality > Settings.Graphics.PERFORMANCE
	_sun.shadow_enabled = rich
	_environment.glow_enabled = rich
	for light in _extra_lights:
		light.visible = rich
	_apply_ambient()
	if is_instance_valid(terrain):
		terrain.apply_detail()
	if is_inside_tree():
		Visual.refit(get_tree())


## Částice ovzduší kolem hráče; v režimu Výkon nejsou.
func _apply_ambient() -> void:
	if not is_instance_valid(_ambient) and is_instance_valid(player):
		_ambient = AmbientParticles.create(map_path.get_file().get_basename(), player)
		if _ambient:
			root3d.add_child(_ambient)
	if is_instance_valid(_ambient):
		_ambient.visible = Settings.graphics_quality > Settings.Graphics.PERFORMANCE


# ------------------------------------------------------------------ D-223: jeden svět

## Region podle uloženého / cílového jména: převezme nastavení jeho scény (mapa, hudba, nálada, brány arén).
func _enter_world_sector() -> void:
	world_mode = true
	var wanted := str(GameState.pending_world_sector)
	GameState.pending_world_sector = ""
	sector = WorldTerrain.sector_named(wanted)
	if sector.is_empty():
		sector = WorldTerrain.sector_named(GameState.region_scene.get_file().get_basename())
	if sector.is_empty():
		sector = WorldTerrain.sectors()[0]
	sector_index = WorldTerrain.sectors().find(sector)
	sector_origin = WorldTerrain.origin_of(sector)
	scene_path = str(sector.scene)
	var packed: PackedScene = load(scene_path)
	var state := packed.get_state()
	for i in state.get_node_property_count(0):
		var key := str(state.get_node_property_name(0, i))
		if key in ["map_path", "music", "ambient_energy", "ambient_color", "sun_energy", "sun_color", "fog_color",
				"fog_density", "sun_angle", "torch_energy", "region", "portals", "boss_config"]:
			set(key, state.get_node_property_value(0, i))


## Přechod do sousedního regionu: stejný svět, jen jiné postavy a úkoly. Terén zůstává (WorldTerrain.kept).
func _switch_sector(index: int) -> void:
	var target: Dictionary = WorldTerrain.sectors()[index]
	_switching_sector = true
	var local := player.global_position + sector_origin - WorldTerrain.origin_of(target)
	GameState.pending_camera_yaw = camera.yaw_degrees
	GameState.change_region(str(target.scene), local, true, false, {"hp": player.hp, "mana": player.mana})


## Příroda kolem regionu (D-227): smečky a tábory nepřátel, poklady a vesničané v osadách.
func _place_wild_places() -> void:
	var kinds: Array = world.spawns.filter(func(sp): return sp.kind != "dummy")
	var rnd := RandomNumberGenerator.new()
	for entry: Dictionary in WorldTerrain.meta.get("wild", []):
		if int(entry.sector) != sector_index:
			continue
		var at := Vector3(float(entry.pos[0]) + 0.5, 0.0, float(entry.pos[1]) + 0.5) - sector_origin
		at.y = world.height_at(at.x, at.z)
		rnd.seed = hash(entry.pos)
		match str(entry.type):
			"pack":
				if kinds.is_empty():
					continue
				for k in int(entry.get("count", 3)):
					var pick: Dictionary = kinds[rnd.randi() % kinds.size()]
					var offset := Vector3(rnd.randf_range(-2.5, 2.5), 0, rnd.randf_range(-2.5, 2.5))
					var spot := monster_spot(at + offset)
					if spot != Vector3.INF:
						spawn_enemy(pick.kind, spot, pick.get("variant", ""))
			"treasure":
				spawn_chest(str(entry.get("chest", "wood")), at)
			"npc":
				var npc := NpcFigure.new()
				npc.sprite_name = str(entry.get("sprite", "npc_villager"))
				npc.position = at
				root3d.add_child(npc)
