extends Node
## Hudba a zvukové efekty (assety z tools/art/audio.py). Hudba se smyčkuje, SFX mají pool přehrávačů.

const DIR := "res://assets/audio/"
## Místní náhrady skladeb pro tento počítač se do repozitáře ani exportu nepřidávají.
## Pokud náhrada chybí, použije se hudba v repozitáři nebo vestavěná záloha.
const LOCAL_MUSIC_DIR := "res://assets/music_local/"
const MUSIC_DIR := "res://assets/music/"               ## hudba oblastí v repu
const SFX_POOL := 10

var music_volume_db := -8.0
var sfx_volume_db := -4.0
var current_music := ""
var current_ambience := ""
var _music: AudioStreamPlayer            ## právě hrající hudba (při prolínání se střídají dva přehrávače)
var _music_out: AudioStreamPlayer        ## D-195: doznívající předchozí skladba
var _ambient: AudioStreamPlayer          ## D-195: zvuková kulisa regionu (smyčka)
var _music_tween: Tween
var _amb_tween: Tween
var ducked := false                      ## D-195: hudba ztišená (rozhovor, editor kódu, okna)
var film_hold := false                   ## běží filmový předěl: hudba a kulisa stojí (Cinematics)
var _hold_tween: Tween
var _duck_check := 0.0
var _pool: Array[AudioStreamPlayer] = []
var _pool3d: Array[AudioStreamPlayer3D] = []
var _next3d := 0
const SFX_POOL_3D := 10
const CROSSFADE := 1.6
const DUCK_DB := -7.0
const AMBIENT_DB := -14.0
## D-195: kulisa podle hudby regionu
const AMBIENCE := {"village": "village", "forest": "forest", "mountains": "mountains", "swamp": "swamp",
	"realm": "city", "council": "city", "tower": "mountains", "abyss": "abyss", "core": "abyss", "workshop": "forge"}
var _next := 0
var _cache: Dictionary = {}
var _step_variant := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	get_tree().node_added.connect(_on_node_added)
	_music = _make_music_player()
	_music_out = _make_music_player()
	_ambient = _make_music_player()
	for i in SFX_POOL:
		var p := AudioStreamPlayer.new()
		p.volume_db = sfx_volume_db
		add_child(p)
		_pool.append(p)
	for i in SFX_POOL_3D:
		var p3 := AudioStreamPlayer3D.new()
		p3.unit_size = 7.0
		p3.max_distance = 45.0
		p3.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		p3.panning_strength = 1.0
		add_child(p3)
		_pool3d.append(p3)


## D-195: cvaknutí všech tlačítek v UI (napojí se samo na každé nové tlačítko).
func _on_node_added(node: Node) -> void:
	if node is BaseButton and not node.has_meta("silent"):
		(node as BaseButton).pressed.connect(func(): play_sfx("ui_click", -10.0, randf_range(0.95, 1.05)))


func _make_music_player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.volume_db = music_volume_db
	p.finished.connect(func(): p.play())
	add_child(p)
	return p


## Hlasitost hudby včetně ztlumení.
func music_level_db() -> float:
	return music_volume_db + (DUCK_DB if ducked else 0.0)


## D-195: ztišení hudby (rozhovor, grimoár, úkol…), plynulé.
func set_ducked(on: bool) -> void:
	if ducked == on:
		return
	ducked = on
	if film_hold:
		return
	if _music and _music.playing and not (_music_tween and _music_tween.is_running()):
		create_tween().tween_property(_music, "volume_db", music_level_db(), 0.4)


func _process(delta: float) -> void:
	_duck_check -= delta
	if _duck_check > 0.0:
		return
	_duck_check = 0.2
	var game := get_tree().get_first_node_in_group("game_root")
	var busy := false
	if game:
		# rozhovor, grimoár a herní okna; cinematic bosse a hackování v boji hudbu neztiší
		for key in ["dialog", "spell_editor"]:
			var node = game.get(key)
			if node is CanvasItem and (node as CanvasItem).visible:
				busy = true
		var windows = game.get("windows")
		if windows is Array:
			for w in windows:
				if is_instance_valid(w) and w is CanvasItem and w.visible:
					busy = true
	set_ducked(busy)


func _stream(stream_name: String) -> AudioStream:
	if not _cache.has(stream_name):
		var path := DIR + stream_name + ".wav"
		_cache[stream_name] = load(path) if ResourceLoader.exists(path) else null
	return _cache[stream_name]


## Stream hudby: nejdřív soubor z LOCAL_MUSIC_DIR, pak MUSIC_DIR (v repu), jinak vestavěný music_<stopa>.wav.
func music_stream(track: String) -> AudioStream:
	var key := "local_" + track
	if not _cache.has(key):
		_cache[key] = null
		for path: String in _music_candidates(track):
			if ResourceLoader.exists(path):
				var st: AudioStream = load(path)
				if st is AudioStreamOggVorbis or st is AudioStreamMP3:
					st.loop = true
				_cache[key] = st
				break
	return _cache[key] if _cache[key] != null else _stream("music_" + track)


func _music_candidates(track: String) -> Array:
	var out: Array = []
	for dir in [LOCAL_MUSIC_DIR, MUSIC_DIR]:
		for ext in [".ogg", ".mp3", ".wav"]:
			out.append(str(dir) + track + str(ext))
	return out


## Existuje pro stopu vlastní soubor (místní nebo v repu)?
func has_music(track: String) -> bool:
	for path: String in _music_candidates(track):
		if ResourceLoader.exists(path):
			return true
	return false


func play_music(track: String) -> void:
	if track == current_music or track == "":
		return
	current_music = track
	play_ambience(str(AMBIENCE.get(track, "")))
	if DisplayServer.get_name() == "headless":
		return
	var stream := music_stream(track)
	if stream == null:
		return
	# D-195: plynulé prolnutí místo střihu – stará skladba dozní, nová nastoupí
	var old := _music
	_music = _music_out
	_music_out = old
	if _music_tween:
		_music_tween.kill()
	_music.stream = stream
	_music.volume_db = -40.0
	_music.play()
	_music_tween = create_tween().set_parallel(true)
	_music_tween.tween_property(_music, "volume_db", music_level_db(), CROSSFADE).set_trans(Tween.TRANS_SINE)
	if _music_out.playing:
		_music_tween.tween_property(_music_out, "volume_db", -40.0, CROSSFADE).set_trans(Tween.TRANS_SINE)
		_music_tween.chain().tween_callback(_music_out.stop)


func stop_music() -> void:
	current_music = ""
	_music.stop()
	_music_out.stop()
	play_ambience("")


## Filmový předěl: hudba a kulisa plynule utichnou a stojí, po filmu pokračují tam, kde přestaly.
func hold_for_film(on: bool, seconds := 0.4) -> void:
	if film_hold == on:
		return
	film_hold = on
	if _hold_tween:
		_hold_tween.kill()
	if on:
		if _music_tween:
			_music_tween.kill()
		if _amb_tween:
			_amb_tween.kill()
		_hold_tween = create_tween().set_parallel(true)
		for p: AudioStreamPlayer in [_music, _music_out, _ambient]:
			_hold_tween.tween_property(p, "volume_db", -40.0, seconds)
		_hold_tween.chain().tween_callback(func():
			for p: AudioStreamPlayer in [_music, _music_out, _ambient]:
				p.stream_paused = true)
		return
	_music_out.stop()
	for p: AudioStreamPlayer in [_music, _ambient]:
		p.stream_paused = false
	if current_ambience.is_empty():   # kulisa předchozího kraje zrovna dozněla pod filmem
		_ambient.stop()
	_hold_tween = create_tween().set_parallel(true)
	_hold_tween.tween_property(_music, "volume_db", music_level_db(), seconds * 2.0).set_trans(Tween.TRANS_SINE)
	_hold_tween.tween_property(_ambient, "volume_db", sfx_volume_db + AMBIENT_DB, seconds * 2.0).set_trans(Tween.TRANS_SINE)


## D-195: zvuková kulisa regionu (ptáci, vítr, žáby…) – smyčka pod hudbou, prolíná se.
func play_ambience(ambience: String) -> void:
	if ambience == current_ambience:
		return
	current_ambience = ambience
	if DisplayServer.get_name() == "headless":
		return
	if _amb_tween:
		_amb_tween.kill()
	var path := DIR + "amb_" + ambience + ".ogg"
	if ambience.is_empty() or not ResourceLoader.exists(path):
		_amb_tween = create_tween()
		_amb_tween.tween_property(_ambient, "volume_db", -40.0, CROSSFADE)
		_amb_tween.tween_callback(_ambient.stop)
		return
	var stream: AudioStreamOggVorbis = load(path)
	stream.loop = true
	_ambient.stream = stream
	_ambient.volume_db = -40.0
	_ambient.play()
	_amb_tween = create_tween()
	_amb_tween.tween_property(_ambient, "volume_db", sfx_volume_db + AMBIENT_DB, CROSSFADE * 1.5)


## D-195: prostorový zvuk (nepřátelé, zásahy, kouzla) – slyšet, odkud přichází.
func play_sfx_at(sfx: String, at: Vector3, volume_db := 0.0, pitch := 1.0) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var s := _stream("sfx_" + sfx)
	if s == null:
		return
	var p := _pool3d[_next3d]
	_next3d = (_next3d + 1) % SFX_POOL_3D
	p.stream = s
	p.global_position = at
	p.volume_db = sfx_volume_db + volume_db + 4.0
	p.pitch_scale = pitch
	p.play()


func play_sfx(sfx: String, volume_db := 0.0, pitch := 1.0) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var s := _stream("sfx_" + sfx) if not sfx.begins_with("step_") else _stream(sfx)
	if s == null:
		return
	var p := _pool[_next]
	_next = (_next + 1) % SFX_POOL
	p.stream = s
	p.volume_db = sfx_volume_db + volume_db
	p.pitch_scale = pitch
	p.play()


## Krok podle povrchu: grass | stone | wood | dirt (3 varianty, mírně proměnlivá výška).
func footstep(surface: String) -> void:
	_step_variant = (_step_variant + 1) % 3
	play_sfx("step_%s_%d" % [surface, _step_variant], -6.0, 0.95 + 0.05 * _step_variant)
