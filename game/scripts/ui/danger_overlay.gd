class_name DangerOverlay
extends TextureRect
## D-195: zpětná vazba zranění – krátký rudý záblesk okrajů při zásahu a při nízkých životech
## pulzující rudé okraje s tlukotem srdce.

const LOW := 0.3            ## pod tímto podílem životů začne tlukot srdce
var player: Node
var level := 0.0            ## 0..1 – síla pulzování (podle chybějících životů)
var _flash := 0.0
var _beat := 0.0
var _time := 0.0


func _init() -> void:
	name = "DangerOverlay"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_SCALE
	var g := Gradient.new()
	g.set_color(0, Color(0.55, 0.0, 0.02, 0.0))
	g.set_color(1, Color(0.55, 0.0, 0.02, 0.85))
	g.add_point(0.62, Color(0.55, 0.0, 0.02, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.08, 1.08)
	tex.width = 256
	tex.height = 256
	texture = tex
	hide()
	modulate.a = 0.0


func bind(p: Node) -> void:
	player = p
	if p.has_signal("damaged"):
		p.damaged.connect(func(_amount, _source): hurt())


## Zásah: krátký záblesk a zvuk.
func hurt() -> void:
	_flash = 0.55
	Audio.play_sfx("hurt", -5.0, randf_range(0.92, 1.08))


static func danger_for(hp: int, max_hp: int) -> float:
	if max_hp <= 0 or hp <= 0:
		return 0.0
	var frac := float(hp) / float(max_hp)
	return clampf((LOW - frac) / LOW, 0.0, 1.0) if frac < LOW else 0.0


func _process(delta: float) -> void:
	_time += delta
	level = danger_for(int(player.get("hp")), int(player.get("max_hp"))) if is_instance_valid(player) else 0.0
	_flash = maxf(0.0, _flash - delta * 1.6)
	var pulse := 0.0
	if level > 0.0 and not get_tree().paused:
		var rate := lerpf(1.0, 1.7, level)   # rychlejší tep, čím méně životů
		pulse = (0.35 + 0.35 * level) * (0.6 + 0.4 * absf(sin(_time * PI * rate)))
		_beat -= delta
		if _beat <= 0.0:
			_beat = 1.0 / rate
			Audio.play_sfx("heartbeat", lerpf(-12.0, -3.0, level))
	modulate.a = maxf(pulse, _flash)
	visible = modulate.a > 0.0
