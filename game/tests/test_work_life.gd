extends GutTest
## D-277: lidé při práci, veslice na trase, chodci v osadách a plavec ponořený po pás.

const WorkLife = preload("res://scripts/world/work_life.gd")
const TownLife = preload("res://scripts/world/town_life.gd")


class Swimmer extends Player:
	var direction := Vector2.ZERO

	func read_input() -> Vector2:
		return direction


func before_all() -> void:
	WorldTerrain.load_data()


func _world_text() -> PackedStringArray:
	return FileAccess.get_file_as_string("res://data/maps/world.txt").replace("\r", "").split("\n")


func test_every_trade_has_a_name_words_and_a_moving_picture() -> void:
	var jobs := {}
	for who: Dictionary in WorkLife.data().workers:
		jobs[who.job] = true
	assert_gt(jobs.size(), 25, "řemesel je hodně druhů")
	jobs["rower"] = true
	for job: String in jobs:
		assert_true(WorkLife.NAMES.has(job), job)
		assert_gt(WorkLife.data().talk[job].size(), 1, job)
		var frames: SpriteFrames = WorkLife.frames_of(job)[0]
		assert_true(frames.has_animation("work_side"), job)
		assert_gt(frames.get_frame_count("work_side"), 7, job + " se opravdu hýbe")
		assert_lt(int(WorkLife.frames_of(job)[1]), frames.get_frame_count("work_side"), job)


func test_workers_stand_on_free_ground_and_apart() -> void:
	var rows := _world_text()
	var blocks := GridWorld._blocks
	var spots := {}
	for who: Dictionary in WorkLife.data().workers + WorkLife.data().walkers:
		var at: Array = who.get("at", who.get("cell"))
		var cell := Vector2i(int(at[0]), int(at[1]))
		var ch := rows[cell.y][cell.x]
		assert_false(blocks.has(ch) or ch in " ~", "%s stojí na volné zemi (%s)" % [who.job, cell])
		assert_false(spots.has(cell), "dva lidé na jednom místě %s" % cell)
		spots[cell] = true


func test_big_cities_are_much_busier_than_villages() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/world.json"))
	var count := {}
	for sector: Dictionary in meta.sectors:
		var area := Rect2(sector.origin[0], sector.origin[1], sector.size[0], sector.size[1])
		count[sector.name] = WorkLife.data().workers.filter(func(w): return area.has_point(Vector2(w.at[0], w.at[1]))).size()
	for city in ["city", "citadel", "headers_city"]:
		assert_gt(count[city], 80, city)
		assert_gt(TownLife.data().maps[city].folk.size(), 150, city)
	assert_between(count.village, 6, 20)
	for hamlet: Array in meta.hamlets:
		var here := Vector2(hamlet[0], hamlet[1])
		assert_between(WorkLife.data().walkers.filter(func(w): return here.distance_to(Vector2(w.cell[0], w.cell[1])) < 40.0).size(), 3, 6)


func test_rowed_boats_stay_on_the_water_and_move() -> void:
	var rows := _world_text()
	var boats: Array = WorkLife.data().boats
	assert_gt(boats.size(), 9)
	for index in boats.size():
		var travelled := 0.0
		var last: Vector3 = RowedBoat.pose_at(boats[index], index, 0.0)[0]
		for second in range(1, 260):
			var pose := RowedBoat.pose_at(boats[index], index, float(second))
			var step := Vector2(pose[0].x - last.x, pose[0].z - last.z).length()
			assert_lt(step, 2.0, "veslice neskáče")
			travelled += step
			last = pose[0]
			for tip: float in [-2.3, 0.0, 2.3]:
				var p: Vector3 = pose[0] + Vector3(0, 0, tip).rotated(Vector3.UP, pose[1])
				assert_eq(rows[floori(p.z)][floori(p.x)], "~", "veslice %d v čase %d" % [index, second])
		assert_gt(travelled, 40.0, "veslice %d pluje" % index)


func test_only_people_near_the_player_exist() -> void:
	GameState.region = 4
	GameState.pending_world_sector = "city"
	var game: Node = load("res://scenes/main/world.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(3)
	game.player.set_physics_process(false)
	var life: Node3D = game.root3d.get_node("WorkLife")
	var spot: Array = WorkLife.data().workers.filter(func(w): return w.job == "cook")[0].at
	game.player.global_position = Vector3(spot[0] + 2.0, 0.0, spot[1] + 2.0) - game.sector_origin
	for i in 40:
		life._process(0.1)
	assert_gt(life.people.size(), 3)
	assert_lte(life.people.size(), WorkLife.LIMIT[Settings.graphics_quality])
	for index in life.people:
		assert_false(life.people[index].is_processing(), "stojící lidé nic nepočítají")
		assert_true(life.people[index].sprite.is_playing())
	life.people.values()[0].interact(game)
	game.player.global_position = Vector3(-500, 0, -500)
	life._update()
	assert_true(life.people.is_empty(), "daleko od hráče nikdo není")


func test_swimmer_is_in_the_water_up_to_the_waist() -> void:
	var w := GridWorld.new()
	w.streamed_height = func(_x: int, _z: int): return 3.0
	w.streamed_tile = func(_x: int, _z: int): return "."
	w.load_text("...........\n...........\n~~~~~~~~~~~\n~~~~~~~~~~~\n~~~~~~~~~~~\n~~~~~~~~~~~\n~~~~~~~~~~~\n~~~~~~~~~~~\n...........\n...........")
	add_child_autofree(w)
	var p := Swimmer.new()
	p.world = w
	p.position = Vector3(5.5, 3.3, 5.0)
	add_child_autofree(p)
	await wait_physics_frames(90)
	assert_true(p.is_swimming())
	var soaked: float = w.water_surface(p.position.x, p.position.z) - p.position.y - p._visual_root.position.y
	assert_almost_eq(soaked, Player.WAIST, 0.05, "voda sahá do půli těla")
	assert_true(str(p.sprite.animation).begins_with("tread_"), "na místě šlape vodu")
	assert_eq(p.caster.cast_slot(0).reason, "swimming", "ve vodě nekouzlí")
	p.direction = Vector2.UP
	await wait_physics_frames(5)
	assert_true(str(p.sprite.animation).begins_with("swim_"), "a dopředu plave")
	for i in 400:
		await wait_physics_frames(1)
		if p.position.z < 0.8:
			break
	await wait_process_frames(40)
	assert_almost_eq(p._visual_root.position.y, 0.0, 0.01, "na břehu zase stojí na zemi")
	assert_true(str(p.sprite.animation).begins_with("walk_"), "a jde")
	assert_ne(p.caster.cast_slot(0).reason, "swimming", "na souši zase může kouzlit")
