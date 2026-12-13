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
var _music: AudioStreamPlayer
var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _cache: Dictionary = {}
var _step_variant := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music = AudioStreamPlayer.new()
	_music.volume_db = music_volume_db
	_music.finished.connect(func(): _music.play())
	add_child(_music)
	for i in SFX_POOL:
		var p := AudioStreamPlayer.new()
		p.volume_db = sfx_volume_db
		add_child(p)
		_pool.append(p)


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
	if DisplayServer.get_name() == "headless":
		return
	_music.stream = music_stream(track)
	if _music.stream:
		_music.play()


func stop_music() -> void:
	current_music = ""
	_music.stop()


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
