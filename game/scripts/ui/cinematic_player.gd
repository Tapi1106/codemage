extends CanvasLayer
## Filmové předěly přes celou obrazovku (Cinematics, docs/CINEMATICS.md). Hra po dobu filmu stojí, film běží;
## hudba hry utichne a po filmu pokračuje. Ze hry do filmu a zpět vede krátká zatmívačka (zásada 17).
## Obraz se zvětší se zachováním poměru stran, titulky jsou podle jazyka hry v pruhu pod obrazem
## (když se tam nevejdou, tak dole v obraze na tmavém podkladu). Film přeskočí klávesa, tlačítko myši
## nebo gamepadu – ne však hned v první chvíli, aby ho nepřeskočil dvojklik, kterým se spustil.

signal finished

const FADE := 0.45            ## zatmívačka ze hry do černé a na konci z černé zpět do hry
const REVEAL := 0.35          ## odkrytí filmu z černé a zatmění na jeho konci
const SKIP_GUARD := 0.6       ## tak dlouho po začátku filmu stisk nic nepřeskočí
const STALL := 2.0            ## video, které se do té doby nerozběhne, se přeskočí (hra nesmí zamrznout)
const OVERRUN := 5.0          ## pojistka: o kolik smí film přetáhnout délku ze seznamu
const FRAME := Vector2(1920, 816)   ## formát videí (tools/cinematics/build.py)
const CAPTION_SIZE := 28
const HINT_SIZE := 18

var films: Array = []         ## [{id, path, duration, captions, …}] – hrají po sobě
var skipped: Array[String] = []
var _backdrop: ColorRect
var _video: VideoStreamPlayer
var _caption: Label
var _caption_back: ColorRect
var _hint: Label
var _shade: ColorRect
var _film: Dictionary = {}
var _t := 0.0
var _ended := true
var _active := true
var _was_paused := false
var _time_scale := 1.0


func _ready() -> void:
	name = "CinematicPlayer"
	layer = 110
	process_mode = Node.PROCESS_MODE_ALWAYS
	_backdrop = _rect(Color(0, 0, 0, 0))
	_backdrop.mouse_filter = Control.MOUSE_FILTER_STOP   # na hru ani menu pod filmem se neklikne
	_video = VideoStreamPlayer.new()
	_video.name = "Video"
	_video.expand = true
	_video.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_video.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_video.hide()
	_video.finished.connect(func(): _ended = true)
	add_child(_video)
	_caption_back = _rect(Color(0.02, 0.01, 0.04, 0.6))
	_caption_back.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_caption_back.hide()
	_caption = _label(CAPTION_SIZE, Color("#f4ecd8"))
	_caption.name = "Caption"
	_caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint = _label(HINT_SIZE, Color(1, 1, 1, 1))
	_hint.name = "SkipHint"
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.text = "Libovolná klávesa nebo tlačítko – přeskočit" if Loc.language == "cs" else "Any key or button – skip"
	_hint.modulate.a = 0.0
	_shade = _rect(Color.BLACK)
	_shade.modulate.a = 0.0
	# Okna hry by klávesu dostala dřív než přehrávač a mohla se pod filmem zavřít. Vstup proto jde jen sem.
	get_window().window_input.connect(_on_input)
	get_viewport().set_disable_input(true)
	_run()


func _exit_tree() -> void:
	_release_input()


func _release_input() -> void:
	if _active:
		_active = false
		get_window().window_input.disconnect(_on_input)
		get_viewport().set_disable_input(false)


func _rect(color: Color) -> ColorRect:
	var r := ColorRect.new()
	r.color = color
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(r)
	r.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return r


func _label(font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", Color(0.04, 0.02, 0.06, 0.95))
	l.add_theme_constant_override("outline_size", maxi(6, font_size / 5))
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l


## Celá řada filmů: zatmění hry, filmy po sobě, návrat do hry. finished přijde ještě v černé,
## takže hra může rovnou pokračovat (třeba změnit oblast) a odkryje se až potom.
func _run() -> void:
	var tree := get_tree()
	_was_paused = tree.paused
	_time_scale = Engine.time_scale
	tree.paused = true
	Engine.time_scale = 1.0
	Audio.hold_for_film(true, FADE)
	await _fade(1.0, FADE)
	_backdrop.color = Color.BLACK
	for film: Dictionary in films:
		await _play(film)
	_backdrop.hide()
	tree.paused = _was_paused
	Engine.time_scale = _time_scale
	Audio.hold_for_film(false, FADE)
	_release_input()
	finished.emit()
	# hra hned po filmu často mění oblast – černá zůstane, dokud se nová scéna nenačte
	await tree.process_frame
	var waited := 0.0
	while GameState._region_change_pending and waited < 20.0:
		waited += get_process_delta_time()
		await tree.process_frame
	await _fade(0.0, FADE)
	queue_free()


func _fade(alpha: float, seconds: float) -> void:
	var tween := create_tween()
	tween.tween_property(_shade, "modulate:a", alpha, seconds)
	await tween.finished


## Jeden film: odkrytí z černé, přehrání (nebo přeskočení), zatmění. Chybějící video se přeskočí.
func _play(film: Dictionary) -> void:
	var path := str(film.get("path", ""))
	if not FileAccess.file_exists(path):
		return
	var stream := VideoStreamTheora.new()   # videa leží vedle hry, ne v jejím balíčku
	stream.file = path
	_film = film
	_t = 0.0
	_ended = false
	_video.stream = stream
	_video.volume_db = volume_db()
	_video.show()
	_video.play()
	_fit()
	var reveal := create_tween()
	reveal.tween_property(_shade, "modulate:a", 0.0, REVEAL)
	while not _ended:
		await get_tree().process_frame
	reveal.kill()
	_show_caption("")
	await _fade(1.0, REVEAL)
	_video.stop()
	_video.hide()
	_film = {}


## Hlasitost filmu podle nastavení hry: film má hudbu i zvuky, řídí ho hlasitější z obou posuvníků.
static func volume_db() -> float:
	return linear_to_db(maxf(0.001, maxf(Settings.music, Settings.sfx))) - 4.0


## Titulek v čase pos (s) v daném jazyce; mimo titulky prázdný text.
static func caption_at(captions: Array, pos: float, language: String) -> String:
	for c in captions:
		if c is Dictionary and pos >= float(c.get("from", 0.0)) and pos < float(c.get("to", 0.0)):
			return str(c.get(language, c.get("cs", "")))
	return ""


func skip() -> void:
	if _ended or _t < SKIP_GUARD:
		return
	skipped.append(str(_film.get("id", "")))
	_ended = true


func _on_input(event: InputEvent) -> void:
	var press := false
	if event is InputEventKey:
		press = event.pressed and not event.echo
	elif event is InputEventMouseButton:
		press = event.pressed and event.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]
	elif event is InputEventJoypadButton:
		press = event.pressed
	if press:
		skip()


func _process(delta: float) -> void:
	_fit()
	if _ended:
		_hint.modulate.a = move_toward(_hint.modulate.a, 0.0, delta * 3.0)
		return
	_t += delta
	var duration := float(_film.get("duration", 0.0))
	if (_t > STALL and not _video.is_playing()) or (duration > 0.0 and _t > duration + OVERRUN):
		_ended = true
		return
	var pos := _video.stream_position if _video.stream_position > 0.0 else _t
	_show_caption(caption_at(_film.get("captions", []), pos, Loc.language))
	_hint.modulate.a = move_toward(_hint.modulate.a, 0.55 if _t >= SKIP_GUARD else 0.0, delta * 2.0)


func _show_caption(text: String) -> void:
	if _caption.text != text:
		_caption.text = text
	_caption.visible = not text.is_empty()


## Obraz se vejde do okna se zachováním poměru stran; titulek do pruhu pod ním, jinak dolů do obrazu.
func _fit() -> void:
	var view := get_viewport().get_visible_rect().size
	var frame := FRAME
	var texture := _video.get_video_texture()
	if texture and texture.get_width() > 0 and texture.get_height() > 0:
		frame = Vector2(texture.get_size())
	var zoom := minf(view.x / frame.x, view.y / frame.y)
	_video.size = (frame * zoom).floor()
	_video.position = ((view - _video.size) * 0.5).floor()
	var width := minf(view.x - 64.0, 1100.0)
	_caption.size = Vector2(width, 0.0)
	var height := _caption.get_minimum_size().y
	var bottom := _video.position.y + _video.size.y
	var bar := view.y - bottom
	var inside := bar < height + 20.0
	var y := bottom - height - 28.0 if inside else bottom + (bar - height) * 0.5
	_caption.position = Vector2((view.x - width) * 0.5, y)
	_caption_back.visible = inside and _caption.visible
	_caption_back.position = _caption.position - Vector2(16, 6)
	_caption_back.size = Vector2(width + 32.0, height + 12.0)
	_hint.size = Vector2(view.x - 48.0, HINT_SIZE + 8.0)
	_hint.position = Vector2(24.0, view.y - _hint.size.y - 12.0)
