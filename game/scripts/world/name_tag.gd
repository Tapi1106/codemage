class_name NameTag
extends Label3D
## D-181: jmenovka nad NPC. Menší než dřív, s tmavým obrysem, a ukáže se jen v blízkosti hráče
## (dřív se obří jména překrývala přes celou obrazovku). Nad NPC s úkolem svítí „!“ (nabídka)
## nebo „?“ (odevzdání) – ty jsou vidět i z dálky, aby hráč věděl, kam jít.

const NEAR := 3.5          ## do této vzdálenosti je jméno plně vidět
const FAR := 6.5           ## od této vzdálenosti je jméno skryté
const MARK_NEAR := 11.0
const MARK_FAR := 17.0
const TYPICAL_DEPTH := 10.5  ## vzdálenost kamery od hráče ve 3. osobě
## Velikost jména na obrazovce (D-238): s 0,0045 mělo písmo asi 10 px a na světlé zdi se ztrácelo.
const NAME_SCALE := 0.011
const MARK_GOLD := Color("#ffd34d")
const MARK_BLUE := Color("#8fd8ff")

var npc_type := ""
var marker: Label3D
var mark := ""
var coin: Sprite3D
var _check := 0.0
var _time := 0.0


func _init() -> void:
	name = "NameLabel"
	billboard = BaseMaterial3D.BILLBOARD_ENABLED
	# D-194: stálá velikost na obrazovce – jméno blízko kamery už není obří a vzdálené drobné
	# (pixel_size odpovídá dřívější velikosti při běžné vzdálenosti kamery ~10,5 m)
	fixed_size = true
	pixel_size = NAME_SCALE / TYPICAL_DEPTH
	font_size = 32
	outline_size = 16
	modulate = Color("#ffe8a8")
	outline_modulate = Color(0.06, 0.04, 0.03, 0.95)
	position = Vector3(0, 2.3, 0)


func _ready() -> void:
	marker = Label3D.new()
	marker.name = "QuestMark"
	marker.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	marker.fixed_size = true
	marker.pixel_size = 0.009 / TYPICAL_DEPTH
	marker.font_size = 48
	marker.outline_size = 14
	marker.outline_modulate = Color(0.12, 0.06, 0.0, 1.0)
	marker.position = Vector3(0, 0.42, 0)
	marker.visible = false
	add_child(marker)
	if npc_type.begins_with(Market.PREFIX):     # mince nad obchodníkem je vidět z dálky jako značka úkolu
		coin = Sprite3D.new()
		coin.texture = Market.goods_icon("coin")
		coin.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		coin.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST
		coin.fixed_size = true
		coin.pixel_size = 0.009 / TYPICAL_DEPTH
		coin.position = Vector3(0, 0.5, 0)
		add_child(coin)
	if not Quests.quest_changed.is_connected(_on_quest_changed):
		Quests.quest_changed.connect(_on_quest_changed)
	refresh_mark()


func _on_quest_changed(_id: String, _state: String) -> void:
	refresh_mark()


## Znak nad hlavou podle stavu questů (statické, testovatelné bez scény).
static func mark_for(npc: String) -> String:
	if npc == "" or npc.begins_with(Market.PREFIX):
		return ""
	for id in Quests.order:
		var q: Dictionary = Quests.defs[id]
		if q.get("giver", "") == npc and Quests.state(id) == "ready":
			return "?"
	var node := Quests.pick_node(npc)
	var node_id := str(node.get("id", ""))
	if node_id.begins_with("ready_"):
		return "?"
	if node_id.begins_with("offer_"):
		return "!"
	for choice in node.get("choices", []):
		if "start_quest:" in str(choice.get("action", "")):
			return "!"
	return ""


func refresh_mark() -> void:
	if marker == null:
		return
	mark = mark_for(npc_type)
	marker.text = mark
	marker.modulate = MARK_GOLD if mark == "!" else MARK_BLUE
	marker.visible = mark != ""


## Vodorovná vzdálenost hráče od NPC (jmenovka visí 2,3 m nad zemí; 3D vzdálenost od chodidel hráče
## ji ztlumila už u NPC 3–4 m daleko).
static func ground_distance(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x, a.z).distance_to(Vector2(b.x, b.z))


## 0..1 – jak moc je jméno vidět ve vzdálenosti d od hráče.
static func fade_for(d: float) -> float:
	return clampf((FAR - d) / (FAR - NEAR), 0.0, 1.0)


func _process(delta: float) -> void:
	_time += delta
	_check -= delta
	if _check <= 0.0:
		_check = 0.25
		var player := get_tree().get_first_node_in_group("player") as Node3D
		var distance := ground_distance(player.global_position, global_position) if player else 0.0
		var alpha := fade_for(distance)
		modulate.a = alpha
		outline_modulate.a = 0.95 * alpha
		if marker:
			var mark_alpha := 1.0 - smoothstep(MARK_NEAR, MARK_FAR, distance)
			marker.modulate.a = mark_alpha
			marker.outline_modulate.a = mark_alpha
			if coin:
				coin.modulate.a = mark_alpha
	if marker and marker.visible:
		marker.position.y = 0.42 + sin(_time * 3.0) * 0.06
