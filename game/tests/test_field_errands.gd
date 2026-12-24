extends GutTest
## D-269: druhy polních úkolů, které mají jen příběhy dalších jazyků (field_errand.gd), a vůdce lovu.

const FieldSite = preload("res://scripts/world/field_site.gd")
const FieldErrand = preload("res://scripts/world/field_errand.gd")
const ID := "test_errand"

var game: Node


func before_each() -> void:
	GameState.new_game()
	GameState.flags.append("prologue_done")
	Quests.states["r1_boss"] = "done"   # teprve potom se načte celá mapa vesnice s okolím
	game = preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)


func after_each() -> void:
	Quests.load_defs()
	GameState.new_game()


func _place(action: String, more: Dictionary, script: GDScript = FieldErrand) -> Node3D:
	var place: Dictionary = Quests.defs["field_01_1_1"]
	var quest := {"id": ID, "type": "field", "action": action, "region": 1, "map": place.map, "giver": "test_giver", "giver_cs": "Kdosi",
		"giver_en": "Somebody", "sprite": "npc_villager", "contact": place.contact, "site": place.site, "prerequisites": [],
		"rewards": {"xp": 10, "gold": 5}, "title_cs": "Zkouška", "title_en": "Test", "story_cs": "Zkus to.", "story_en": "Try it.",
		"thanks": {"cs": "Dík za pomoc.", "en": "Thanks for the help."}}
	quest.merge(more)
	Quests.defs[ID] = quest
	Quests.order.append(ID)
	Quests.states[ID] = "inactive"
	var site: Node3D = script.new()
	site.quest = quest
	site.game = game
	site.position = game.world.grounded(FieldSite.center(quest.site))
	game.root3d.add_child(site)
	return site


func test_gathering_every_piece_brings_the_player_back() -> void:
	var notes := [{"cs": "První stopa.", "en": "First clue."}, {"cs": "Druhá stopa.", "en": "Second clue."}, {"cs": "Třetí stopa.", "en": "Third clue."}]
	var site := _place("gather", {"object": "crate", "count": 3, "notes": notes, "prompt": {"cs": "Sebrat bednu", "en": "Pick up the crate"}})
	assert_eq(site._pieces.size(), 0, "věci leží až po přijetí úkolu")
	Quests.start(ID)
	assert_eq(site._pieces.size(), 3)
	var cells := {}
	for piece in site._pieces:
		var cell := Vector2i(floori(piece.global_position.x), floori(piece.global_position.z))
		assert_true(game.world.is_walkable(cell), "k věci se dá dojít")
		cells[cell] = true
	assert_eq(cells.size(), 3, "každá leží jinde")
	assert_string_contains(site._pieces[0].prompt(), "Sebrat bednu (0/3)")
	for i in 3:
		assert_eq(Quests.state(ID), "active")
		site._pieces[0].interact(game)
	assert_eq(Quests.state(ID), "ready")
	assert_eq(Quests.pick_node("test_giver").cs, "Dík za pomoc.")


func test_gathering_continues_after_loading() -> void:
	Quests.progress[ID] = 2
	var site := _place("gather", {"object": "crate", "count": 3, "prompt": {"cs": "Sebrat", "en": "Pick up"}})
	Quests.states[ID] = "active"
	site._refresh(ID, "active")
	assert_eq(site._pieces.size(), 1)


func test_defence_sends_waves_until_the_last_one() -> void:
	var site := _place("defend", {"object": "lantern_post", "waves": [{"enemy": "slime", "count": 2}, {"enemy": "bug", "count": 1}],
		"prompt": {"cs": "Bránit", "en": "Defend"}})
	assert_eq(site.prompt(), "")
	Quests.start(ID)
	assert_string_contains(site.prompt(), "Bránit (0/2)")
	site.interact(game)
	assert_eq(site._living().size(), 2)
	assert_eq(site.prompt(), "", "během vlny se další nespustí")
	for foe in site._living().duplicate():
		foe.take_hit(9999, 0, null)
	assert_eq(int(Quests.progress[ID]), 1)
	assert_eq(Quests.state(ID), "active")
	await wait_seconds(FieldErrand.WAVE_PAUSE + 0.4)
	assert_eq(site._living().size(), 1, "další vlna přijde sama")
	site._living()[0].take_hit(9999, 0, null)
	assert_eq(Quests.state(ID), "ready")


func test_hunt_leader_has_a_name_and_more_life() -> void:
	var site := _place("hunt", {"enemy": "wolf", "guards": 3, "champion": {"cs": "Šedivák", "en": "Greymane", "strength": 2.0}}, FieldSite)
	var before: int = game.enemies.size()
	Quests.start(ID)
	var pack: Array = game.enemies.slice(before)
	assert_eq(pack.size(), 3)
	assert_eq(pack[2].config.name, "Šedivák")
	assert_eq(pack[2].max_hp, pack[0].max_hp * 2)
	assert_ne(pack[0].config.name, "Šedivák")
	assert_not_null(site)


func test_riddle_wrong_answer_only_gives_a_hint() -> void:
	_place("riddle", {"person": {"cs": "Mlynář", "en": "Miller", "sprite": "npc_villager"}, "riddle": {"code": "cout << 7 / 2;", "answers": ["4", "3", "3.5"],
		"correct": 1, "question": {"cs": "Co to vypíše?", "en": "What does it print?"}, "hint": {"cs": "Čísla jsou celá.", "en": "The numbers are whole."},
		"why": {"cs": "Zlomek zmizí.", "en": "The fraction is gone."}}})
	var npc := Quests.RIDDLE + ID
	assert_true(Quests.pick_node(npc).is_empty(), "před přijetím úkolu se neptá")
	Quests.start(ID)
	var ask := Quests.pick_node(npc)
	assert_string_contains(ask.cs, "cout << 7 / 2;")
	Quests.run_actions(ask.choices[0].action)
	assert_eq(Quests.state(ID), "active")
	assert_eq(Quests.node_by_id(npc, ask.choices[0].next).cs, "Čísla jsou celá.")
	Quests.run_actions(ask.choices[1].action)
	assert_eq(Quests.state(ID), "done")
	assert_string_contains(Quests.node_by_id(npc, ask.choices[1].next).cs, "Dík za pomoc.")


func test_guild_relic_returns_mana_on_a_weak_spot() -> void:
	var relic := ItemData.make_guild_relic({"cs": "Lampa", "en": "Lamp", "slot": "helmet", "tier": "legendary"})
	assert_eq(relic.display_name, "Lampa")
	assert_false(relic.relic_hint().is_empty())
	assert_eq(ItemData.from_dict(relic.to_dict()).relic, ItemData.GUILD_RELIC)
	Equipment.equipped["helmet"] = relic
	game.player.mana = 1.0
	Equipment._precise_cd = 0.0
	Equipment._relic_cd = 0.0
	Equipment.on_precise_hit(game.player)
	assert_eq(game.player.mana, 4.0)
	Equipment.reset()
