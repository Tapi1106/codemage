class_name SmoothFrames
extends CanvasLayer
## Drží hru plynulou i na slabé grafice (D-264). Když grafická karta nestíhá, zmenší rozlišení 3D obrazu a při rezervě
## ho vrátí až na hodnotu zvolené kvality. Texty, okna a mapa zůstávají ostré. Volitelně ukazuje počet snímků.

const LOWEST := 0.45
const TARGET_FPS := 60.0        ## víc snímků nestojí za horší obraz ani na rychlejším monitoru
const CHECK_SECONDS := 1.0
const LONGEST_WAIT := 64.0

var adapt := true
var _label: Label
var _started := Time.get_ticks_usec()      ## skutečný čas; herní se při hackování zastaví
var _frames := 0
var _gpu := 0.0
var _wait := 4.0                ## za jak dlouho se smí zkusit vyšší rozlišení; po neúspěchu se prodlužuje
var _since_change := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 90
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	_label = Label.new()
	_label.name = "Fps"
	_label.position = Vector2(8, 4)
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	_label.add_theme_constant_override("outline_size", 6)
	_label.add_theme_color_override("font_outline_color", Color.BLACK)
	_label.hide()
	add_child(_label)


func show_counter(on: bool) -> void:
	_label.visible = on


func _process(_delta: float) -> void:
	var viewport := get_viewport()
	_frames += 1
	_gpu += RenderingServer.viewport_get_measured_render_time_gpu(viewport.get_viewport_rid())
	var seconds := (Time.get_ticks_usec() - _started) / 1000000.0
	if seconds < CHECK_SECONDS:
		return
	var fps := _frames / seconds
	var gpu := _gpu / _frames
	_since_change += seconds
	_started = Time.get_ticks_usec()
	_frames = 0
	_gpu = 0.0
	var scale := viewport.scaling_3d_scale
	if adapt and viewport.get_camera_3d():
		var wanted := next_scale(scale, GraphicsDetail.value("scale"), gpu, fps, target_fps())
		if wanted < scale:
			_wait = minf(_wait * 2.0, LONGEST_WAIT) if _since_change < 5.0 else 4.0
			_since_change = 0.0
			viewport.scaling_3d_scale = wanted
		elif wanted > scale and _since_change > _wait:
			_since_change = 0.0
			viewport.scaling_3d_scale = wanted
	if _label.visible:
		_label.text = "%d FPS · %.1f ms · 3D %d %%" % [roundi(fps), gpu, roundi(viewport.scaling_3d_scale * 100.0)]


static func target_fps() -> float:
	var target := TARGET_FPS
	var refresh := DisplayServer.screen_get_refresh_rate()
	if refresh > 0.0:
		target = minf(target, refresh)
	return minf(target, Engine.max_fps) if Engine.max_fps > 0 else target


## Další rozlišení 3D obrazu (podíl okna) podle času grafické karty v ms. Snižuje, jen když hra opravdu nestíhá
## kvůli grafice – při pomalém procesoru by horší obraz nepomohl.
static func next_scale(scale: float, top: float, gpu_ms: float, fps: float, target: float) -> float:
	var budget := 1000.0 / target
	if gpu_ms > budget * 0.85 and fps < target * 0.95:
		return clampf(snappedf(scale * sqrt(budget * 0.75 / gpu_ms) - 0.025, 0.05), minf(LOWEST, top), scale)
	var higher := minf(scale + 0.05, top)
	if gpu_ms > 0.0 and gpu_ms * pow(higher / scale, 2.0) < budget * 0.7:
		return higher
	return scale
