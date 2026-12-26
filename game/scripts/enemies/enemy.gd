class_name Enemy
extends CharacterBody3D

const Bestiary = preload("res://scripts/systems/bestiary.gd")
const LootPickup = preload("res://scripts/world/loot_pickup.gd")
## Nepřítel se stavovým automatem idle → chase → attack, slabinou vůči elementu a HP.

signal killed(enemy: Enemy)

enum State { IDLE, CHASE, ATTACK, HURT, DEAD }

## Typy nepřátel. weakness/resist = pořadí enumu Element { Arcane, Fire, Ice, Lightning, Earth } (DESIGN 3.3),
## resist -1 = žádná odolnost.
const BASE_KINDS := {
	"slime": {"sprite": "slime", "hp": 30, "speed": 1.6, "weakness": 2, "resist": 1, "damage": 8, "range": 0.9, "sight": 6.0,
		"cooldown": 1.3, "size": 48, "name": "Glitch Slime", "xp": 10, "windup": 0.38, "lunge": 4.5, "slash": "#9bd45c"},
	"slime_blue": {"sprite": "slime_blue", "hp": 40, "speed": 1.4, "weakness": 1, "resist": 2, "damage": 10, "range": 0.9,
		"sight": 6.0, "cooldown": 1.3, "size": 48, "name": "Modrý Slime", "xp": 14, "windup": 0.42, "lunge": 4.0, "slash": "#6fd0f0"},
	"bug": {"sprite": "bug", "hp": 22, "speed": 2.6, "weakness": 1, "resist": -1, "damage": 6, "range": 0.8, "sight": 7.0,
		"cooldown": 0.9, "size": 64, "name": "Bug", "xp": 12, "side_view": true, "scale": 0.8, "body": 0.5, "windup": 0.26, "lunge": 5.5, "slash": "#e590e6"},
	"wolf": {"sprite": "wolf", "hp": 28, "speed": 3.2, "weakness": 1, "resist": 2, "damage": 7, "range": 1.0, "sight": 8.0,
		"cooldown": 1.0, "size": 64, "name": "Vlk", "xp": 12, "side_view": true, "windup": 0.3, "lunge": 7.0, "slash": "#f7a33b"},
	"skeleton": {"sprite": "skeleton", "hp": 34, "speed": 1.8, "weakness": 4, "resist": 1, "damage": 9, "range": 1.0,
		"sight": 7.0, "cooldown": 1.2, "size": 64, "name": "Kostlivec", "xp": 15, "side_view": true, "body": 0.86, "windup": 0.36, "lunge": 3.5, "slash": "#c2c0d6"},
	"goblin": {"sprite": "goblin", "hp": 26, "speed": 2.4, "weakness": 0, "resist": -1, "damage": 8, "range": 1.0,
		"sight": 7.0, "cooldown": 1.0, "size": 64, "name": "Skřet", "xp": 12, "side_view": true, "body": 0.7, "windup": 0.3, "lunge": 4.5, "slash": "#9bd45c"},
	"bandit": {"sprite": "enemy_bandit", "hp": 38, "speed": 2.2, "weakness": 3, "resist": -1, "damage": 10, "range": 1.0,
		"sight": 7.0, "cooldown": 1.1, "size": 64, "name": "Bandita", "xp": 16, "humanoid": true, "windup": 0.34, "lunge": 4.5, "slash": "#f4f1ea"},
	"dummy": {"sprite": "dummy", "hp": 12, "speed": 0.0, "weakness": -1, "resist": -1, "damage": 0, "range": 0.0,
		"sight": 0.0, "cooldown": 99.0, "size": 48, "name": "Cvičný panák", "xp": 0, "respawn": 3.0, "no_loot": true},
	"golem": {"sprite": "golem", "hp": 80, "speed": 1.0, "weakness": 3, "resist": 4, "damage": 16, "range": 1.4, "sight": 6.0,
		"cooldown": 1.8, "size": 96, "name": "Golem", "xp": 30, "side_view": true, "scale": 1.1, "windup": 0.62, "lunge": 3.0, "slash": "#9bd45c"},
	# D-270: monstra z divočiny. ranged = element střely, still = netoulá se, body = výška těla vůči rámečku
	"boar": {"sprite": "boar", "hp": 34, "speed": 2.4, "weakness": 1, "resist": 4, "damage": 9, "range": 2.2, "sight": 8.0,
		"cooldown": 1.8, "size": 64, "name": "Kanec", "name_en": "Boar", "xp": 14, "side_view": true, "windup": 0.6, "lunge": 11.0, "slash": "#d99a6c", "body": 0.5},
	"spider": {"sprite": "spider", "hp": 26, "speed": 2.9, "weakness": 1, "resist": -1, "damage": 7, "range": 1.0, "sight": 7.0,
		"cooldown": 0.9, "size": 64, "name": "Pavouk", "name_en": "Spider", "xp": 13, "side_view": true, "windup": 0.3, "lunge": 6.5, "slash": "#a95bd1", "body": 0.5},
	"mushroom": {"sprite": "mushroom", "hp": 30, "speed": 1.5, "weakness": 1, "resist": 4, "damage": 8, "range": 1.1, "sight": 6.0,
		"cooldown": 1.4, "size": 64, "name": "Houbák", "name_en": "Shroom", "xp": 12, "side_view": true, "windup": 0.45, "lunge": 3.5, "slash": "#9bd45c", "body": 0.7},
	"treant": {"sprite": "treant", "hp": 60, "speed": 1.0, "weakness": 1, "resist": 4, "damage": 13, "range": 1.4, "sight": 6.0,
		"cooldown": 1.7, "size": 80, "name": "Pařezák", "name_en": "Treant", "xp": 24, "side_view": true, "windup": 0.6, "lunge": 2.5, "slash": "#5aa346", "body": 0.75, "still": true},
	"bat": {"sprite": "bat", "hp": 18, "speed": 3.4, "weakness": 3, "resist": -1, "damage": 6, "range": 0.9, "sight": 8.0,
		"cooldown": 0.9, "size": 64, "name": "Netopýr", "name_en": "Bat", "xp": 10, "side_view": true, "windup": 0.24, "lunge": 6.0, "slash": "#a95bd1", "body": 0.7, "scale": 0.8},
	"scorpion": {"sprite": "scorpion", "hp": 36, "speed": 2.0, "weakness": 2, "resist": 1, "damage": 10, "range": 1.1, "sight": 7.0,
		"cooldown": 1.2, "size": 64, "name": "Štír", "name_en": "Scorpion", "xp": 17, "side_view": true, "windup": 0.42, "lunge": 4.5, "slash": "#9bd45c", "body": 0.5},
	"crab": {"sprite": "crab", "hp": 38, "speed": 1.7, "weakness": 3, "resist": 2, "damage": 9, "range": 1.0, "sight": 6.0,
		"cooldown": 1.3, "size": 64, "name": "Krab", "name_en": "Crab", "xp": 14, "side_view": true, "windup": 0.42, "lunge": 3.5, "slash": "#8fe0c8", "body": 0.5},
	"snake": {"sprite": "snake", "hp": 26, "speed": 1.7, "weakness": 2, "resist": 4, "damage": 7, "range": 5.0, "sight": 8.0,
		"cooldown": 1.9, "size": 64, "name": "Kobra", "name_en": "Cobra", "xp": 15, "side_view": true, "windup": 0.5, "lunge": 0.0, "slash": "#9bd45c", "body": 0.6, "ranged": 5},
	"toad": {"sprite": "toad", "hp": 32, "speed": 1.6, "weakness": 3, "resist": 2, "damage": 8, "range": 1.8, "sight": 6.5,
		"cooldown": 1.4, "size": 64, "name": "Ropušák", "name_en": "Toad", "xp": 12, "side_view": true, "windup": 0.4, "lunge": 2.0, "slash": "#c2353f", "body": 0.5},
	"wisp": {"sprite": "wisp", "hp": 22, "speed": 2.2, "weakness": 4, "resist": 3, "damage": 7, "range": 5.5, "sight": 8.0,
		"cooldown": 1.8, "size": 64, "name": "Bludička", "name_en": "Wisp", "xp": 16, "side_view": true, "windup": 0.45, "lunge": 0.0, "slash": "#6fd0f0", "body": 0.7, "ranged": 2, "scale": 0.85},
	"ghost": {"sprite": "ghost", "hp": 36, "speed": 2.1, "weakness": 3, "resist": 0, "damage": 10, "range": 1.2, "sight": 8.0,
		"cooldown": 1.3, "size": 64, "name": "Přízrak", "name_en": "Ghost", "xp": 20, "side_view": true, "windup": 0.45, "lunge": 5.0, "slash": "#e590e6", "body": 0.85},
	"harpy": {"sprite": "harpy", "hp": 32, "speed": 3.0, "weakness": 3, "resist": 4, "damage": 9, "range": 1.1, "sight": 9.0,
		"cooldown": 1.2, "size": 72, "name": "Harpyje", "name_en": "Harpy", "xp": 18, "side_view": true, "windup": 0.36, "lunge": 8.0, "slash": "#e8b23a", "body": 0.7},
	"imp": {"sprite": "imp", "hp": 28, "speed": 2.3, "weakness": 2, "resist": 1, "damage": 9, "range": 5.5, "sight": 8.5,
		"cooldown": 1.7, "size": 64, "name": "Rarach", "name_en": "Imp", "xp": 18, "side_view": true, "windup": 0.5, "lunge": 0.0, "slash": "#f06e3c", "body": 0.75, "ranged": 1},
	"salamander": {"sprite": "salamander", "hp": 44, "speed": 1.8, "weakness": 2, "resist": 1, "damage": 12, "range": 1.2, "sight": 7.0,
		"cooldown": 1.4, "size": 64, "name": "Lávový ještěr", "name_en": "Lava lizard", "xp": 22, "side_view": true, "windup": 0.45, "lunge": 4.5, "slash": "#f7a33b", "body": 0.4},
	"gargoyle": {"sprite": "gargoyle", "hp": 58, "speed": 1.9, "weakness": 4, "resist": 3, "damage": 13, "range": 1.3, "sight": 7.5,
		"cooldown": 1.5, "size": 88, "name": "Chrlič", "name_en": "Gargoyle", "xp": 26, "side_view": true, "windup": 0.5, "lunge": 6.0, "slash": "#8a86a3", "body": 0.75},
	"yeti": {"sprite": "yeti", "hp": 72, "speed": 1.8, "weakness": 1, "resist": 2, "damage": 15, "range": 1.5, "sight": 7.5,
		"cooldown": 1.7, "size": 88, "name": "Yetti", "name_en": "Yeti", "xp": 30, "side_view": true, "windup": 0.6, "lunge": 5.0, "slash": "#c5f2ff", "body": 0.8},
	"ogre": {"sprite": "ogre", "hp": 78, "speed": 1.4, "weakness": 0, "resist": 4, "damage": 17, "range": 1.6, "sight": 7.0,
		"cooldown": 1.9, "size": 88, "name": "Zlobr", "name_en": "Ogre", "xp": 32, "side_view": true, "windup": 0.68, "lunge": 4.0, "slash": "#d99a6c", "body": 0.75},
	"mimic": {"sprite": "mimic", "hp": 50, "speed": 2.4, "weakness": 1, "resist": -1, "damage": 13, "range": 1.2, "sight": 3.5,
		"cooldown": 1.2, "size": 64, "name": "Mimik", "name_en": "Mimic", "xp": 28, "side_view": true, "windup": 0.36, "lunge": 7.0, "slash": "#e8b23a", "body": 0.6, "still": true, "scale": 0.85},
	"armor": {"sprite": "armor", "hp": 56, "speed": 1.6, "weakness": 3, "resist": 0, "damage": 13, "range": 1.4, "sight": 7.0,
		"cooldown": 1.5, "size": 72, "name": "Oživlé brnění", "name_en": "Living armour", "xp": 26, "side_view": true, "windup": 0.55, "lunge": 4.0, "slash": "#e590e6", "body": 0.75},
	"bear": {"sprite": "bear", "hp": 64, "speed": 2.1, "weakness": 1, "resist": 2, "damage": 14, "range": 1.3, "sight": 7.0,
		"cooldown": 1.6, "size": 80, "name": "Medvěd", "name_en": "Bear", "xp": 26, "side_view": true, "windup": 0.6, "lunge": 6.0, "slash": "#a8603f", "body": 0.55},
	"mantis": {"sprite": "mantis", "hp": 34, "speed": 2.5, "weakness": 1, "resist": 4, "damage": 10, "range": 1.2, "sight": 7.5,
		"cooldown": 1.1, "size": 64, "name": "Kudlanka", "name_en": "Mantis", "xp": 17, "side_view": true, "windup": 0.34, "lunge": 6.0, "slash": "#9bd45c", "body": 0.7},
	"eyeball": {"sprite": "eyeball", "hp": 40, "speed": 1.6, "weakness": 3, "resist": 8, "damage": 11, "range": 6.0, "sight": 9.0,
		"cooldown": 2.0, "size": 64, "name": "Zírač", "name_en": "Gazer", "xp": 26, "side_view": true, "windup": 0.6, "lunge": 0.0, "slash": "#e590e6", "body": 0.8, "ranged": 8},
	# D-274: domácí monstra, každé žije jen ve své oblasti (WildSpawner.NATIVES); kresba i windup v tools/art/natives.py
	"mole": {"sprite": "mole", "hp": 30, "speed": 2.0, "weakness": 2, "resist": 4, "damage": 8, "range": 1.0, "sight": 6.5,
		"cooldown": 1.4, "size": 64, "name": "Krtek kopáč", "name_en": "Digger mole", "xp": 13, "side_view": true, "windup": 0.5, "lunge": 5.0, "slash": "#d99a6c", "body": 0.6},
	"stag": {"sprite": "stag", "hp": 46, "speed": 2.9, "weakness": 1, "resist": 4, "damage": 11, "range": 1.4, "sight": 8.0,
		"cooldown": 1.6, "size": 80, "name": "Mechový jelen", "name_en": "Moss stag", "xp": 18, "side_view": true, "windup": 0.55, "lunge": 8.0, "slash": "#9bd45c", "body": 0.75},
	"ram": {"sprite": "ram", "hp": 56, "speed": 2.4, "weakness": 1, "resist": 2, "damage": 12, "range": 2.4, "sight": 8.0,
		"cooldown": 2.1, "size": 80, "name": "Krystalový beran", "name_en": "Crystal ram", "xp": 22, "side_view": true, "windup": 0.7, "lunge": 12.0, "slash": "#6fd0f0", "body": 0.6},
	"rat_king": {"sprite": "rat_king", "hp": 50, "speed": 3.1, "weakness": 3, "resist": 5, "damage": 13, "range": 1.1, "sight": 8.0,
		"cooldown": 1.1, "size": 72, "name": "Krysí zloděj", "name_en": "Rat thief", "xp": 24, "side_view": true, "windup": 0.4, "lunge": 7.0, "slash": "#ffffff", "body": 0.75},
	"croc": {"sprite": "croc", "hp": 74, "speed": 1.7, "weakness": 2, "resist": 5, "damage": 16, "range": 1.6, "sight": 7.0,
		"cooldown": 1.8, "size": 80, "name": "Bahnivec", "name_en": "Mire croc", "xp": 28, "side_view": true, "windup": 0.6, "lunge": 8.0, "slash": "#9bd45c", "body": 0.45},
	"angler": {"sprite": "angler", "hp": 76, "speed": 2.0, "weakness": 3, "resist": 2, "damage": 15, "range": 6.0, "sight": 9.0,
		"cooldown": 2.0, "size": 80, "name": "Hlubinný ďas", "name_en": "Abyss angler", "xp": 31, "side_view": true, "windup": 0.6, "lunge": 0.0, "slash": "#6fd0f0", "body": 0.75, "ranged": 2},
	"dark_rider": {"sprite": "dark_rider", "hp": 92, "speed": 3.4, "weakness": 7, "resist": 8, "damage": 18, "range": 2.4, "sight": 9.0,
		"cooldown": 2.0, "size": 96, "name": "Černý jezdec", "name_en": "Dark rider", "xp": 36, "side_view": true, "windup": 0.65, "lunge": 12.0, "slash": "#f06e3c", "body": 0.8},
	"tome": {"sprite": "tome", "hp": 86, "speed": 2.4, "weakness": 1, "resist": 0, "damage": 17, "range": 6.0, "sight": 9.0,
		"cooldown": 1.7, "size": 80, "name": "Kousavá kniha", "name_en": "Biting tome", "xp": 38, "side_view": true, "windup": 0.5, "lunge": 0.0, "slash": "#e590e6", "body": 0.7, "ranged": 0},
	"prism": {"sprite": "prism", "hp": 104, "speed": 1.6, "weakness": 4, "resist": 0, "damage": 16, "range": 6.0, "sight": 9.0,
		"cooldown": 2.2, "size": 80, "name": "Hlídač jádra", "name_en": "Core warden", "xp": 42, "side_view": true, "windup": 0.7, "lunge": 0.0, "slash": "#8fe0c8", "body": 0.8, "ranged": 0, "volley": 3},
	"gear_strider": {"sprite": "gear_strider", "hp": 116, "speed": 1.7, "weakness": 3, "resist": 1, "damage": 21, "range": 1.7, "sight": 8.0,
		"cooldown": 1.9, "size": 88, "name": "Kráčející stroj", "name_en": "Gear strider", "xp": 46, "side_view": true, "windup": 0.7, "lunge": 5.0, "slash": "#f7a33b", "body": 0.75},
	"gryphon": {"sprite": "gryphon", "hp": 108, "speed": 3.3, "weakness": 3, "resist": 6, "damage": 20, "range": 1.5, "sight": 9.5,
		"cooldown": 1.6, "size": 96, "name": "Střešní gryf", "name_en": "Roof gryphon", "xp": 50, "side_view": true, "windup": 0.5, "lunge": 10.0, "slash": "#e8b23a", "body": 0.7},
	"crate_golem": {"sprite": "crate_golem", "hp": 134, "speed": 1.5, "weakness": 1, "resist": 4, "damage": 21, "range": 5.5, "sight": 8.0,
		"cooldown": 2.2, "size": 88, "name": "Bednový obr", "name_en": "Crate golem", "xp": 54, "side_view": true, "windup": 0.75, "lunge": 0.0, "slash": "#d99a6c", "body": 0.85, "ranged": 4},
	"forge_brute": {"sprite": "forge_brute", "hp": 146, "speed": 1.8, "weakness": 2, "resist": 1, "damage": 25, "range": 1.8, "sight": 8.0,
		"cooldown": 2.0, "size": 96, "name": "Výheň", "name_en": "Forge brute", "xp": 58, "side_view": true, "windup": 0.75, "lunge": 6.0, "slash": "#f7a33b", "body": 0.8},
	"headsman": {"sprite": "headsman", "hp": 142, "speed": 2.0, "weakness": 7, "resist": 8, "damage": 27, "range": 1.9, "sight": 8.5,
		"cooldown": 2.0, "size": 96, "name": "Kat bez tváře", "name_en": "Faceless headsman", "xp": 62, "side_view": true, "windup": 0.8, "lunge": 7.0, "slash": "#f06e3c", "body": 0.8},
	"saw_hound": {"sprite": "saw_hound", "hp": 134, "speed": 3.7, "weakness": 3, "resist": 4, "damage": 26, "range": 1.4, "sight": 9.5,
		"cooldown": 1.3, "size": 80, "name": "Pilový pes", "name_en": "Saw hound", "xp": 64, "side_view": true, "windup": 0.45, "lunge": 11.0, "slash": "#f7a33b", "body": 0.55},
	"jar_brain": {"sprite": "jar_brain", "hp": 148, "speed": 2.0, "weakness": 4, "resist": 3, "damage": 24, "range": 6.5, "sight": 9.5,
		"cooldown": 2.0, "size": 88, "name": "Mozek ve sklenici", "name_en": "Brain in a jar", "xp": 68, "side_view": true, "windup": 0.65, "lunge": 0.0, "slash": "#6fd0f0", "body": 0.85, "ranged": 3},
	"triwyrm": {"sprite": "triwyrm", "hp": 176, "speed": 1.9, "weakness": 2, "resist": 1, "damage": 22, "range": 5.5, "sight": 9.5,
		"cooldown": 2.4, "size": 104, "name": "Trojhlavá saň", "name_en": "Three-headed wyrm", "xp": 80, "side_view": true, "windup": 0.8, "lunge": 0.0, "slash": "#f06e3c", "body": 0.7, "ranged": 1, "volley": 3},
}
## Všechny druhy: ručně psané výše a ty z data/monsters/species.json (D-279, generuje tools/data/species.py).
static var KINDS: Dictionary = BASE_KINDS.merged(species())
## humanoidní sprity mají animace postav: move → walk, attack → cast
const HUMANOID_ANIMS := {"idle": "idle", "move": "walk", "attack": "cast", "hit": "hit", "death": "death"}

const GRADE_HP := 0.06
const GRADE_DAMAGE := 0.03
const GRADE_XP := 0.08

@export var kind := "slime"

var variant := ""
var story := -1                  ## pořadí oblasti, kde monstrum žije, kvůli kořisti; −1 = mimo divočinu
var grade := 0                   ## pořadí oblasti v příběhu: v divočině jsou stejná monstra čím dál silnější (D-274)
var _variant_label: Label3D
var hp := 30
var max_hp := 30
var health_bar: HealthBar3D   ## D-195
var weakness := 1
var resist := -1
var burn_time := 0.0
var _burn_acc := 0.0
var slow_time := 0.0
var wet_time := 0.0
var poison_stacks := 0           ## D-122: jed se sčítá, každá dávka ubírá poison.dps_per_stack za sekundu
var poison_time := 0.0
var _poison_acc := 0.0
var stun_time := 0.0             ## omráčení / zmrazení – nepřítel se nehýbe ani neútočí
var frozen := false
var _status := ""
var _status_look: StatusLook
var fear_time := 0.0             ## Hrůza (stín): nepřítel utíká
var mark_element := -1           ## značka elementu pro reakce (mixování), platí Skills.MARK_SECONDS
var mark_time := 0.0
var _ice_hits := 0
var _ice_hits_time := 0.0
var _lightning_hits := 0
var last_element := -1
var last_cast_id := 0            ## kouzlo, které nepřítele naposledy zasáhlo (bojové výzvy)
var is_boss := false
var state := State.IDLE
var target: Node3D
var config: Dictionary
var sprite: AnimatedSprite3D
var _attack_cd := 0.0
var _locked_attack := Vector3.ZERO
var _ward_left := 0.0
var _core_trophy := false
var _windup := 0.0               ## D-124: nápřah útoku (hráč má čas uhnout); po něm výpad a sek
var _lunge_time := 0.0
var _lunge_vel := Vector3.ZERO
var _hurt_time := 0.0
var _wander := Vector3.ZERO
var _wander_time := 0.0
var _home := Vector3.ZERO
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	var variation: Dictionary = Bestiary.entry(variant)
	config = KINDS[kind]
	if Loc.language != "cs" and config.has("name_en"):
		config = config.duplicate()
		config.name = config.name_en
	if not variation.is_empty():
		config = config.duplicate()
		config.name = Loc.pick(variation, "name")
		config.hp = roundi(float(config.hp) * (1.05 + float(variation.rank) * 0.13))
		config.xp = int(config.xp) + 2 + int(variation.rank) * 3
		config.weakness = int(variation.weakness)
		config.resist = int(variation.resist)
	if grade > 0:
		config = config.duplicate()
		config.hp = roundi(float(config.hp) * (1.0 + grade * GRADE_HP))
		config.damage = roundi(float(config.damage) * (1.0 + grade * GRADE_DAMAGE))
		config.xp = roundi(float(config.xp) * (1.0 + grade * GRADE_XP))
	max_hp = config.hp
	hp = max_hp
	weakness = config.weakness
	resist = int(config.get("resist", -1))
	collision_layer = 4
	collision_mask = 1 | 4 | 16
	add_to_group("enemies")
	Entities.register(self)
	_home = global_position
	_rng.seed = hash(name)

	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.35
	var frame_height := float(config.size) * Visual.SPRITE_PIXEL * Visual.billboard_y_scale()
	var body_fraction := float(config.get("body", 0.86 if config.get("humanoid", false) else 0.56))
	capsule.height = maxf(0.9, frame_height * float(config.get("scale", 1.0)) * body_fraction)
	shape.shape = capsule
	shape.position.y = capsule.height * 0.5
	floor_snap_length = 0.38
	add_child(shape)

	add_child(Visual.blob_shadow(0.4))

	sprite = AnimatedSprite3D.new()
	var variant_frames: SpriteFrames = Bestiary.frames(variation) if not variation.is_empty() else null
	sprite.sprite_frames = variant_frames if variant_frames else (CharacterFrames.load_frames(config.sprite) if config.get("humanoid", false) else _load_frames(config.sprite))
	Visual.setup_sprite(sprite, int(config.size), 2 if config.get("humanoid", false) else 4, float(config.get("scale", 1.0)))
	sprite.animation_finished.connect(_on_anim_finished)
	add_child(sprite)
	if not variation.is_empty():
		_variant_label = Label3D.new()
		_variant_label.text = config.name
		_variant_label.font = UiTheme.font()
		_variant_label.font_size = 24
		_variant_label.pixel_size = 0.008
		_variant_label.position.y = maxf(1.9, sprite.position.y * 2.0 + 0.3)
		_variant_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_variant_label.outline_size = 7
		_variant_label.hide()
		add_child(_variant_label)
	# D-195: ukazatel životů nad hlavou (po zásahu)
	health_bar = HealthBar3D.new()
	health_bar.position.y = maxf(1.55, sprite.position.y * 2.0 + 0.05)
	if _variant_label:
		_variant_label.position.y += 0.15
	add_child(health_bar)
	_play("idle")


static var _frames_cache: Dictionary = {}      ## v divočině vzniká smečka za smečkou, snímky stačí složit jednou

static func _load_frames(sprite_name: String) -> SpriteFrames:
	if _frames_cache.has(sprite_name):
		return _frames_cache[sprite_name]
	# stejný formát jako postavy, jen jiná složka
	var base := "res://assets/sprites/enemies/%s" % sprite_name
	var texture: Texture2D = load(base + ".png")
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + ".json"))
	var frames := SpriteFrames.new()
	frames.remove_animation("default")
	var fw: int = meta.frame_size[0]
	var fh: int = meta.frame_size[1]
	for anim in meta.animations:
		var info: Dictionary = meta.animations[anim]
		var n: String = anim + "_down"
		frames.add_animation(n)
		frames.set_animation_speed(n, info.fps)
		frames.set_animation_loop(n, info.loop)
		for i in int(info.frames):
			var at := AtlasTexture.new()
			at.atlas = texture
			at.region = Rect2(i * fw, int(info.row) * fh, fw, fh)
			frames.add_frame(n, at)
	_frames_cache[sprite_name] = frames
	return frames


## Druhy divočiny; JSON zná jen desetinná čísla, pořadí elementů a podobné hodnoty se vrací jako celá.
static func species() -> Dictionary:
	var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/monsters/species.json"))
	for row: Dictionary in rows.values():
		for key: String in ["hp", "damage", "xp", "size", "weakness", "resist", "tier", "pack", "ranged", "mix", "volley"]:
			if row.has(key):
				row[key] = int(row[key])
	return rows


func is_alive() -> bool:
	return state != State.DEAD


## D-264: nepřítel, který je daleko od hráče a nic se s ním neděje, stojí a jen občas se podívá, jestli se hráč
## nepřiblížil. V kraji jich bývá přes osmdesát a pohyb všech stál víc než polovinu času hlavního vlákna.
## Dohled nepřátel je nejvýš 15 m, kouzla doletí méně než 30 m.
const SLEEP_DISTANCE := 45.0
const SLEEP_CHECK := 0.35
var _sleep_left := 0.0
var _napping := false


func _asleep(delta: float) -> bool:
	if state != State.IDLE or not is_instance_valid(target):
		_sleep_left = 0.0
		_wake()
		return false
	if _sleep_left > 0.0:
		_sleep_left -= delta
		return true
	if burn_time > 0.0 or poison_time > 0.0 or stun_time > 0.0 or fear_time > 0.0 or slow_time > 0.0 \
			or wet_time > 0.0 or mark_time > 0.0 or _ice_hits_time > 0.0 or _ward_left > 0.0 or _attack_cd > 0.0 \
			or global_position.distance_squared_to(target.global_position) < SLEEP_DISTANCE * SLEEP_DISTANCE:
		_wake()
		return false
	_sleep_left = SLEEP_CHECK * _rng.randf_range(0.8, 1.2)      # rozložit kontroly do různých snímků
	velocity = Vector3.ZERO
	if not _napping:
		_napping = true
		_play("idle")
		sprite.pause()      # i pouhé střídání snímků stojí čas, na tuhle dálku není vidět
	if _variant_label:
		_variant_label.hide()
	return true


func _wake() -> void:
	if _napping:
		_napping = false
		sprite.play()


func _physics_process(delta: float) -> void:
	if state == State.DEAD or _asleep(delta):
		return
	_attack_cd = maxf(0.0, _attack_cd - delta)
	_ward_left = maxf(0.0, _ward_left - delta)
	wet_time = maxf(0.0, wet_time - delta)
	_tick_elements(delta)
	if state == State.DEAD:
		return
	if target == null or not is_instance_valid(target):
		target = get_tree().get_first_node_in_group("player")
	if _variant_label:
		var player := target as Player
		_variant_label.visible = player != null and global_position.distance_squared_to(player.global_position) <= 49.0
	if stun_time > 0.0:
		stun_time -= delta
		velocity = Vector3.ZERO
		if stun_time <= 0.0:
			frozen = false
		_keep_out_of_town()
		move_and_slide()
		return
	if fear_time > 0.0 and target:
		fear_time -= delta
		var away := global_position - target.global_position
		away.y = 0
		velocity = away.normalized() * config.speed * 1.3
		_play("move")
		_keep_out_of_town()
		move_and_slide()
		return
	var to_target := Vector3.ZERO
	var dist := INF
	if target and not target.is_dead:
		to_target = target.global_position - global_position
		to_target.y = 0
		dist = to_target.length()
		if _barred_from_town() and target.world.is_settled(target.global_position.x, target.global_position.z):
			dist = INF      # hráč je ve městě v bezpečí
		if dist > maxf(float(config.range) * 1.5, 1.5) and dist < float(config.sight) * 1.5 \
				and get_tree().has_group("steam_clouds") and _steam_obscures(target.global_position):
			dist = INF
	match state:
		State.HURT:
			_hurt_time -= delta
			velocity = velocity.move_toward(Vector3.ZERO, 20.0 * delta)
			if _hurt_time <= 0.0:
				state = State.IDLE
		State.IDLE:
			_do_wander(delta)
			if dist < sight_range():
				state = State.CHASE
		State.CHASE:
			if dist > sight_range() * 1.5:
				state = State.IDLE
			elif dist <= config.range:
				state = State.ATTACK
			else:
				velocity = to_target.normalized() * config.speed * speed_mult()
				_play("move")
		State.ATTACK:
			velocity = Vector3.ZERO
			if _lunge_time > 0.0:
				_lunge_time -= delta
				velocity = _lunge_vel
			if _windup > 0.0:
				_windup -= delta
				_face(_locked_attack if _locked_attack != Vector3.ZERO else to_target)
				if _windup <= 0.0:
					_strike()
			elif _lunge_time > 0.0:
				pass
			elif dist > config.range * 1.3:
				state = State.CHASE
			elif _attack_cd <= 0.0:
				_begin_attack(to_target)
	velocity.y = 0.0 if is_on_floor() else velocity.y - 20.0 * delta
	if target is Player and target.world != null:
		velocity.y = target.world.buoyancy(global_position, velocity.y)   # v řece plave jako hráč (D-255)
	_keep_out_of_town()
	move_and_slide()


## Do města ani vesnice monstrum nevejde (D-272). Výjimkou jsou souboje, které úkol vyvolá přímo ve městě.
var _town_native := -1

func _barred_from_town() -> bool:
	if not target is Player or target.world == null:
		return false
	if _town_native < 0:
		_town_native = 1 if target.world.is_settled(_home.x, _home.z) else 0
	return _town_native == 0


## Hráč ve městě nebo vesnici je v bezpečí i před útokem, který monstrum začalo venku (platí i pro letící střely).
func spares(victim: Node3D) -> bool:
	return _barred_from_town() and victim == target and target.world.is_settled(victim.global_position.x, victim.global_position.z)


static func protected_by_town(attacker: Variant, victim: Node3D) -> bool:
	return is_instance_valid(attacker) and attacker is Enemy and attacker.spares(victim)


func _keep_out_of_town() -> void:
	if Vector2(velocity.x, velocity.z).length_squared() < 0.01 or not _barred_from_town():
		return
	var world: GridWorld = target.world
	if world.is_settled(global_position.x, global_position.z):      # odhodilo ho to dovnitř → jde ven
		var out := (_home - global_position) * Vector3(1, 0, 1)
		velocity = out.normalized() * float(config.speed) + Vector3(0, velocity.y, 0)
		return
	var step := Vector3(velocity.x, 0, velocity.z).normalized() * 0.7
	if world.is_settled(global_position.x + step.x, global_position.z + step.z):
		velocity.x = 0.0
		velocity.z = 0.0
		_lunge_time = 0.0


## Nápřah: animace útoku začne, sprite zčervená a na zemi se ukáže varování směrem k hráči.
## D-152: v noci tě tma skryje (dohled ×0,7), ale světlo kouzla tě prozradí (×1,8) na pár sekund.
func sight_range() -> float:
	var s := float(config.sight)
	if not GameState.is_night():
		return s
	if target and is_instance_valid(target) and target.has_method("is_glowing") and target.is_glowing():
		return s * 1.8
	return s * 0.7


func _begin_attack(to_target: Vector3) -> void:
	_attack_cd = config.cooldown
	_windup = float(config.get("windup", 0.3))
	_locked_attack = Vector3.ZERO
	var color := Color(1.0, 0.25, 0.2)
	if not variant.is_empty():
		match kind:
			"wolf":
				var dodge: Vector3 = target.recent_dodge_direction() if target is Player else Vector3.ZERO
				_locked_attack = (to_target + dodge * 0.55).normalized()
				color = Color("#ffb85f")
			"golem":
				color = Color("#73edff")
			"skeleton":
				color = Color("#c59bff")
	if config.has("ranged"):
		_locked_attack = to_target.normalized()
	var aim := _locked_attack if _locked_attack != Vector3.ZERO else to_target.normalized()
	_face(aim)
	sprite.play(_anim_name("attack"))
	if is_inside_tree() and to_target.length() > 0.01:
		var reach := float(config.range) + 0.6
		SpellEffects.telegraph(get_parent(), global_position, global_position + aim * reach,
			0.55 + float(config.get("scale", 1.0)) * 0.25, _windup, color)


## Úder: výpad k hráči, sek a poškození – jen když je hráč pořád v dosahu (uhnutí funguje).
func _strike() -> void:
	if target == null or not is_instance_valid(target) or target.is_dead:
		return
	var to := target.global_position - global_position
	to.y = 0.0
	var dir := to.normalized() if to.length() > 0.01 else Vector3.FORWARD
	if _locked_attack != Vector3.ZERO:
		dir = _locked_attack
		_locked_attack = Vector3.ZERO
	if not variant.is_empty() and kind == "skeleton":
		_ward_ally()
	if config.has("ranged"):
		_shoot(dir)
		return
	_lunge_vel = dir * float(config.get("lunge", 3.0))
	_lunge_time = 0.13
	Audio.play_sfx_at("swing", global_position, -4.0, randf_range(0.9, 1.15))
	SpellEffects.slash(get_parent(), global_position + Vector3(0, 0.45, 0) + dir * 0.45, dir,
		Color(str(config.get("slash", "#ffffff"))), 0.7 + float(config.get("scale", 1.0)) * 0.25)
	if target is Player and target.is_jumping() and target.jump_height() >= Player.JUMP_CLEAR:
		SpellEffects.float_text(get_parent(), target.global_position + Vector3(0, 1.6, 0), "Přeskočeno!" if Loc.language == "cs" else "Jumped!", Color("#9ef0ff"))
		return
	if spares(target):
		return
	if to.length() <= float(config.range) * 1.5 and (to.length() < 0.3 or to.normalized().dot(dir) >= 0.8):
		target.take_damage(config.damage, 0, self)


## Střelec (D-270) vystřelí tam, kde hráč stál při nápřahu; střele se dá uhnout, přeskočit i schovat za strom.
func _shoot(dir: Vector3) -> void:
	var from := global_position + Vector3(0, 0.75, 0) + dir * 0.6
	var aim := (target.global_position + Vector3(0, 0.6, 0) - from)
	aim = Vector3(dir.x, clampf(aim.y / maxf(1.0, Vector2(aim.x, aim.z).length()), -0.6, 0.6), dir.z)
	var shots := int(config.get("volley", 1))      # víc střel letí vějířem, mezi nimi se dá proklouznout
	for i in shots:
		if i == shots / 2 and _cast_hackable(from, aim):
			continue
		var shot := Projectile.spawn(get_parent(), self, from, aim.rotated(Vector3.UP, (i - (shots - 1) * 0.5) * 0.3), int(config.damage),
			int(config.ranged), "enemy", float(config.range) * 1.7, MonsterShot.shape_of(kind))
		if story >= 0:
			shot.leaves_zone = i == shots / 2
			shot.mix = int(config.get("mix", -1))
			MonsterMagic.decorate(shot, shot.mix)


## Každá druhá salva nese střelu, která se dá hacknout jako kouzlo bosse (D-275). Naráz letí nejvýš HACKABLE_LIMIT
## takových od všech monster, aby se v boji se smečkou dalo vyznat a překlad kouzel nezdržoval.
const HACKABLE_LIMIT := 2
const HACK_STUN := 3.0
const REFLECT_POWER := 3          ## vrácená střela zasáhne monstrum trojnásobkem
var _salvo := 0

func _cast_hackable(from: Vector3, aim: Vector3) -> bool:
	_salvo += 1
	if _salvo % 2 == 0 or not target is Player or get_tree().get_node_count_in_group("hackable") >= HACKABLE_LIMIT:
		return false
	var known := BossSpellDef.monster_spells(maxi(1, GameState.region))
	var bolt := BossProjectile.new()
	bolt.setup(BossSpellDef.for_monster(known[_rng.randi() % known.size()], int(config.damage), int(config.ranged)), self, target)
	bolt._direction = aim.normalized()
	get_parent().add_child(bolt)
	bolt.global_position = from
	bolt.wear(MonsterShot.shape_of(kind))
	if story >= 0:
		bolt.leaves_zone = true
		bolt.mix = int(config.get("mix", -1))
		MonsterMagic.decorate(bolt, bolt.mix)
	return true


## Hráč střelu hackem zneškodnil. Omráčí jen odraz (D-276).
func on_spell_broken(_reason: String) -> void:
	SpellEffects.float_text(get_parent(), global_position + Vector3(0, 1.6, 0), "Hacknuto!" if Loc.language == "cs" else "Hacked!", Color("#96fbff"), 52)


## Hráč střelu hackem obrátil a ta se vrátila.
func on_spell_reflected(amount: int, element: int) -> void:
	if state == State.DEAD:
		return
	SpellEffects.float_text(get_parent(), global_position + Vector3(0, 1.6, 0), "Odraz!" if Loc.language == "cs" else "Reflected!", Color("#aef9a0"), 52)
	take_hit(amount * REFLECT_POWER, element, target)
	stun(HACK_STUN)


func _steam_obscures(player_pos: Vector3) -> bool:
	var start := SpellHost.to_vec2(global_position)
	var end := SpellHost.to_vec2(player_pos)
	for zone in get_tree().get_nodes_in_group("steam_clouds"):
		var center := SpellHost.to_vec2(zone.global_position)
		if Geometry2D.get_closest_point_to_segment(center, start, end).distance_to(center) < zone.radius:
			return true
	return false


func _ward_ally() -> void:
	var weakest: Enemy
	for candidate in SpellEffects.enemies_near(get_tree(), global_position, 4.5, self):
		if candidate is Enemy and candidate.hp < candidate.max_hp:
			if weakest == null or candidate.hp * weakest.max_hp < weakest.hp * candidate.max_hp:
				weakest = candidate
	if weakest:
		weakest._ward_left = 2.0
		SpellEffects.shockwave(get_parent(), weakest.global_position, 1.0, Color("#c59bff"))


func _face(to_target: Vector3) -> void:
	if not config.get("side_view", false):
		return
	# vpravo a vlevo podle obrazovky: i s otočenou kamerou jde monstrum hlavou napřed
	var camera := get_viewport().get_camera_3d() if is_inside_tree() else null
	var side := to_target.dot(camera.global_basis.x) if camera else to_target.x
	if absf(side) > 0.05:
		sprite.flip_h = side < 0.0


func _do_wander(delta: float) -> void:
	if config.get("still", false):
		velocity.x = 0.0
		velocity.z = 0.0
		_play("idle")
		return
	_wander_time -= delta
	if _wander_time <= 0.0:
		_wander_time = _rng.randf_range(1.0, 2.5)
		if _rng.randf() < 0.5 or global_position.distance_to(_home) > 3.0:
			_wander = (_home - global_position).normalized() * 0.6 if global_position.distance_to(_home) > 3.0 \
				else Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(-1, 1)).normalized() * 0.6
		else:
			_wander = Vector3.ZERO
	velocity.x = _wander.x
	velocity.z = _wander.z
	_play("move" if _wander.length() > 0.1 else "idle")


func _anim_name(anim: String) -> String:
	if config.get("humanoid", false):
		var dir := "down"
		if absf(velocity.x) > absf(velocity.z) * 1.1:
			dir = "side"
			sprite.flip_h = velocity.x < 0.0
		elif velocity.z < -0.1:
			dir = "up"
		return "%s_%s" % [HUMANOID_ANIMS[anim], dir]
	_face(Vector3(velocity.x, 0.0, velocity.z))
	return anim + "_down"


func _play(anim: String) -> void:
	if sprite.animation.begins_with(_anim_name("attack").get_slice("_", 0)) and sprite.is_playing() and anim != "death" and anim != "hit":
		return
	var n := _anim_name(anim)
	if sprite.animation != n:
		sprite.play(n)


func speed_mult() -> float:
	if slow_time <= 0.0:
		return 1.0
	return float(Skills.param("ice_chill", "slow_factor", Balance.elements.ice.slow_factor))


## Násobek poškození elementem: slabina ×2, odolnost ×0,5 (data/balance/elements.json).
func element_multiplier(element: int) -> float:
	if element == weakness:
		return float(Balance.elements.weakness_multiplier)
	if element == resist:
		return float(Balance.elements.resist_multiplier)
	return 1.0


## Hoření, zmrazení a omráčení jsou na monstru vidět, nejen barvou (StatusLook).
func _show_status(status: String) -> void:
	if status == _status:
		return
	_status = status
	if is_instance_valid(_status_look):
		_status_look.queue_free()
	_status_look = StatusLook.make(self, status, health_bar.position.y if health_bar else 1.2) if status != "" else null


func _tick_elements(delta: float) -> void:
	slow_time = maxf(0.0, slow_time - delta)
	mark_time = maxf(0.0, mark_time - delta)
	_ice_hits_time = maxf(0.0, _ice_hits_time - delta)
	if _ice_hits_time <= 0.0:
		_ice_hits = 0
	if sprite:
		var tint := Color.WHITE
		if frozen and stun_time > 0.0:
			tint = Color(0.55, 0.85, 1.6)
		elif stun_time > 0.0:
			tint = Color(1.3, 1.3, 0.7)
		elif _windup > 0.0:
			tint = Color(1.0 + 0.6 * absf(sin(_windup * 30.0)), 0.75, 0.7)
		elif poison_time > 0.0:
			tint = Color(0.75, 1.25, 0.6)
		elif slow_time > 0.0:
			tint = Color(0.7, 0.85, 1.25)
		elif burn_time > 0.0:
			tint = Color(1.25, 0.85, 0.7)
		sprite.modulate = tint
		_show_status("" if stun_time <= 0.0 and burn_time <= 0.0 else ("burn" if stun_time <= 0.0 else ("frozen" if frozen else "stun")))
	if poison_time > 0.0:
		poison_time -= delta
		_poison_acc += float(Balance.elements.poison.dps_per_stack) * poison_stacks * delta
		if _poison_acc >= 1.0:
			var pd := int(_poison_acc)
			_poison_acc -= pd
			hp = maxi(0, hp - pd)
			if hp <= 0:
				_die()
				return
		if poison_time <= 0.0:
			poison_stacks = 0
	if burn_time > 0.0:
		burn_time -= delta
		_burn_acc += (float(Balance.elements.fire.burn_dps) + float(Skills.param("fire_inferno", "burn_dps", 0))) * delta
		if _burn_acc >= 1.0:
			var d := int(_burn_acc)
			_burn_acc -= d
			hp = maxi(0, hp - d)
			if hp <= 0:
				_die()


## Zásah kouzlem: slabina/odolnost, efekt elementu (hoření, zpomalení, jed, odhození…), dovednosti ze Stromu
## a reakce (mixování: cíl se značkou jiného elementu, D-122). secondary = vedlejší zásah (výbuch, oblast, řetěz)
## – nespouští další reakce ani výbuchy.
func take_hit(amount: int, element: int, source: Node, secondary := false) -> int:
	if state == State.DEAD:
		return 0
	last_element = element
	var from_player: bool = source != null and is_instance_valid(source) and source.is_in_group("player")
	var mult := element_multiplier(element) * (Skills.element_power(element) if from_player else 1.0)
	var notes: Array = []
	var el: Dictionary = Balance.elements
	if _ward_left > 0.0:
		mult *= 0.6
	var core_hit := from_player and not secondary and amount > 0 and kind == "golem" and not variant.is_empty() and _windup > 0.0
	if core_hit:
		mult *= 1.5
		notes.append(["Odkryté jádro!" if Loc.language == "cs" else "Exposed core!", Color("#73edff")])
	match element:
		7:
			if kind in el.light.undead:
				mult *= maxf(float(el.light.undead_mult), float(Skills.param("light_purge", "mult", 0.0)))
		8:
			if float(hp) / float(max_hp) < float(Skills.param("shadow_reap", "threshold", el.shadow.execute_below)):
				mult *= float(el.shadow.execute_mult)
	if frozen and stun_time > 0.0 and Skills.has("ice_shatter"):
		mult *= float(Skills.param("ice_shatter", "mult", 2.0))
		notes.append(["Roztříštění!", Color("#bfefff")])
	if poison_stacks > 0 and Skills.has("poison_wither"):
		mult *= float(Skills.param("poison_wither", "mult", 1.0))
	if from_player:
		mult *= float(Skills.param("arcane_epic", "mult", 1.0))
		if Skills.has("arcane_crit") and randf() < float(Skills.param("arcane_crit", "chance", 0.0)):
			mult *= float(Skills.param("arcane_crit", "mult", 2.0))
			notes.append(["Kritický zásah!", Color("#ffd15c")])
	var reaction := {}
	if not secondary and from_player and mark_time > 0.0 and mark_element >= 0 and mark_element != element:
		reaction = Skills.reaction(mark_element, element)
	if not reaction.is_empty():
		mult *= float(reaction.mult) * float(Skills.param("alchemy_master", "mult", 1.0)) * float(Skills.param("alchemy_mix", "mult", 1.0))
		if not GameState.flags.has("first_reaction"):
			GameState.flags.append("first_reaction")
			var g := get_tree().current_scene
			if g and g.get("hud"):
				g.hud.log_message(("První reakce: %s! Zasáhl jsi cíl jedním elementem a do 4 s jiným. Zkus i jiné dvojice (Strom dovedností N ukáže všechny)." if Loc.language == "cs"
					else "First reaction: %s! You hit a target with one element and another within 4 s. Try other pairs (Skill tree N lists them all).") % Skills.txt(reaction.name), "print")
	var dmg := maxi(1, int(round(amount * mult))) if amount > 0 else 0
	Audio.play_sfx_at("hit", global_position, -3.0, 1.2 if mult > 1.0 else (0.85 if mult < 1.0 else 1.0))
	_apply_element_status(element, secondary)
	# značka pro reakce: po reakci zmizí (nebo ji nahradí nový element s Řetězovou reakcí)
	if not reaction.is_empty():
		mark_element = element if Skills.has("alchemy_chain") else -1
		mark_time = Skills.MARK_SECONDS if mark_element >= 0 else 0.0
	elif element != 0 and not secondary:
		mark_element = element
		mark_time = Skills.MARK_SECONDS
	hp = maxi(0, hp - dmg)
	Tutorial.on_enemy_hit(self, dmg, element)
	var parent := get_parent()
	# D-195: číslo poškození a ukazatel životů – hráč vidí, co jeho kód udělal
	if health_bar:
		health_bar.show_hit(hp, max_hp)
	if dmg > 0 and parent:
		var big := not reaction.is_empty() or mult >= 1.5
		var number_color := Skills.element_color(element).lerp(Color.WHITE, 0.35) if not reaction.is_empty() else (Color("#ffd15c") if mult >= 1.5 else Color("#fff4e0"))
		var jitter := Vector3(randf_range(-0.35, 0.35), -0.6 + randf_range(0.0, 0.2), 0)
		SpellEffects.float_text(parent, global_position + jitter, str(dmg), number_color, 64 if big else 44, 1.0)
	if not reaction.is_empty():
		SpellEffects.float_text(parent, global_position, "%s! ×%s" % [Skills.txt(reaction.name), str(snappedf(float(reaction.mult), 0.1))], Skills.element_color(element), 72)
		_apply_reaction(reaction, amount, source)
	for n in notes:
		SpellEffects.float_text(parent, global_position + Vector3(0, 0.4 * notes.find(n), 0), n[0], n[1], 52)
	if from_player and not secondary:
		_apply_skill_effects(element, dmg, source)
	if from_player and dmg > 0:
		if element == 7:
			var heal_share := float(Skills.param("light_bless", "heal", el.light.heal_share))
			if source.has_method("heal_from_light"):
				source.heal_from_light(maxi(1, int(round(dmg * heal_share))))
		if element == 8 and Skills.has("shadow_leech") and "mana" in source:
			source.mana = minf(float(source.max_mana), float(source.mana) + dmg * float(Skills.param("shadow_leech", "mana", 0.0)))
	if hp <= 0:
		_core_trophy = core_hit
		_die()
	else:
		state = State.HURT
		_hurt_time = 0.2
		_windup = 0.0
		var from: Node3D = source if source is Node3D and is_instance_valid(source) else target
		if from and stun_time <= 0.0:
			var push := 3.0
			if element == 4:
				push = float(el.earth.knockback) * float(Skills.param("earth_weight", "knockback", 1.0))
			elif element == 6:
				push = float(el.wind.knockback) + 2.0
			var dir := global_position - from.global_position
			dir.y = 0
			velocity = dir.normalized() * push
		sprite.play(_anim_name("hit"))
	return dmg


## Stav po zásahu elementem (hoření, zpomalení, jed, zmrazení, přetížení).
func _apply_element_status(element: int, secondary: bool) -> void:
	var el: Dictionary = Balance.elements
	match element:
		1:
			burn_time = float(el.fire.burn_seconds) + float(Skills.param("fire_heat", "burn_seconds", 0.0))
		2:
			slow_time = float(el.ice.slow_seconds) + float(Skills.param("ice_chill", "slow_seconds", 0.0))
			if Skills.has("ice_freeze") and not secondary:
				_ice_hits += 1
				_ice_hits_time = 4.0
				if _ice_hits >= int(Skills.param("ice_freeze", "hits", 3)):
					_ice_hits = 0
					freeze(float(Skills.param("ice_freeze", "seconds", 1.5)))
		3:
			if Skills.has("lightning_overload") and not secondary:
				_lightning_hits += 1
				if _lightning_hits >= int(Skills.param("lightning_overload", "every", 4)):
					_lightning_hits = 0
					stun(float(Skills.param("lightning_overload", "seconds", 1.0)))
		5:
			var max_stacks := int(Skills.param("poison_potent", "stacks", el.poison.max_stacks))
			poison_stacks = mini(max_stacks, poison_stacks + 1)
			poison_time = float(el.poison.seconds)


## Dovednosti, které se spustí zásahem hráčova kouzla (výbuch, hořící zem, otřes, rozsedlina).
func _apply_skill_effects(element: int, dmg: int, source: Node) -> void:
	var parent := get_parent()
	var inferno := float(Skills.param("fire_inferno", "scale", 1.0))
	match element:
		1:
			if Skills.has("fire_explosion"):
				SpellEffects.explode(parent, global_position, float(Skills.param("fire_explosion", "radius", 1.8)) * inferno,
					int(round(dmg * float(Skills.param("fire_explosion", "share", 0.5)))), 1, source, self)
			if Skills.has("fire_ground"):
				SpellEffects.zone(parent, global_position, "fire", float(Skills.param("fire_ground", "radius", 1.3)) * inferno,
					float(Skills.param("fire_ground", "seconds", 3.0)), source)
		4:
			if Skills.has("earth_quake"):
				stun(float(Skills.param("earth_quake", "seconds", 0.6)))
			if Skills.has("earth_fissure"):
				SpellEffects.explode(parent, global_position, float(Skills.param("earth_fissure", "radius", 1.5)),
					int(round(dmg * float(Skills.param("earth_fissure", "share", 0.4)))), 4, source, self)


## Reakce dvou elementů (mixování): výbuch, oblast, omráčení, šíření, vánice, otřes, bouře, vzplanutí jedu.
func _apply_reaction(r: Dictionary, base: int, source: Node) -> void:
	var parent := get_parent()
	var tree := get_tree()
	SpellEffects.impact(parent, global_position, last_element, 1.8)
	# D-151: vlastní zvuk a tvar každé rodiny reakcí
	Audio.play_sfx_at("rx_" + str(r.get("sound", "zap")), global_position, -3.0, randf_range(0.95, 1.05))
	if r.has("zone"):
		SpellEffects.zone(parent, global_position, str(r.zone), 1.6, 3.5, source, r.id)
	else:
		MonsterMagic.show_look(parent, global_position, r.id, 1.55, 1.4)
	if r.has("explode"):
		SpellEffects.explode(parent, global_position, float(r.explode), maxi(1, int(base * 0.6)), last_element, source, self)
	if r.get("zone") == "steam":
		wet_time = maxf(wet_time, 3.5)
		Audio.play_sfx("charge", -12.0, 1.6)
	if r.has("stun"):
		if r.id == "glacier":
			freeze(float(r.stun))
		else:
			stun(float(r.stun))
	if r.has("spread"):
		for e in SpellEffects.enemies_near(tree, global_position, float(r.spread), self):
			e.burn_time = maxf(e.burn_time, float(Balance.elements.fire.burn_seconds))
			e.take_hit(maxi(1, int(base * 0.4)), 1, source, true)
	if r.has("slow_area"):
		for e in SpellEffects.enemies_near(tree, global_position, float(r.slow_area), self):
			e.slow_time = maxf(e.slow_time, 3.0)
	if r.has("knock_area"):
		for e in SpellEffects.enemies_near(tree, global_position, float(r.knock_area), self):
			var d: Vector3 = e.global_position - global_position
			d.y = 0
			e.velocity = d.normalized() * 7.0
			e.stun(0.5)
	if r.has("chain_bonus"):
		var from: Node3D = self
		var hit: Array = [self]
		for i in int(r.chain_bonus):
			var near := SpellEffects.enemies_near(tree, from.global_position, 6.0).filter(func(e): return not e in hit)
			if near.is_empty():
				break
			near.sort_custom(func(a, b): return a.global_position.distance_to(from.global_position) < b.global_position.distance_to(from.global_position))
			var nxt: Node3D = near[0]
			Fx.burst(parent, nxt.global_position + Vector3(0, 0.5, 0), 3, 16)
			nxt.take_hit(maxi(1, int(base * 0.7)), 3, source, true)
			hit.append(nxt)
			from = nxt
	if r.has("detonate"):
		var burst := poison_stacks * int(r.detonate)
		poison_stacks = 0
		poison_time = 0.0
		if burst > 0:
			hp = maxi(0, hp - burst)
	if Skills.has("alchemy_grand"):
		SpellEffects.explode(parent, global_position, float(Skills.param("alchemy_grand", "radius", 2.0)),
			maxi(1, int(base * float(Skills.param("alchemy_grand", "share", 0.5)))), last_element, source, self)


func stun(seconds: float) -> void:
	if state == State.DEAD or is_boss:
		return
	_windup = 0.0
	stun_time = maxf(stun_time, seconds)
	velocity = Vector3.ZERO


func freeze(seconds: float) -> void:
	stun(seconds)
	if stun_time > 0.0:
		frozen = true
		SpellEffects.float_text(get_parent(), global_position, "Zmrazen!", Color("#bfefff"), 52)
		if Skills.has("ice_nova"):
			for e in SpellEffects.enemies_near(get_tree(), global_position, float(Skills.param("ice_nova", "radius", 3.0)), self):
				e.slow_time = maxf(e.slow_time, 3.0)


## Těžší oblast dává lepší kořist (D-278). Nejvýš o tři oblasti před příběhem, ať útěk na konec světa nepřeskočí hru.
const STORY_COINS := 0.1

func loot_region() -> int:
	return maxi(GameState.region, mini(story + 1, GameState.region + 3))


func _die() -> void:
	state = State.DEAD
	velocity = Vector3.ZERO
	collision_layer = 0
	remove_from_group("enemies")
	_show_status("")
	sprite.play(_anim_name("death"))
	if _variant_label:
		_variant_label.hide()
	if health_bar:
		health_bar.hide()
	Audio.play_sfx_at("death", global_position)
	Audio.play_sfx_at("enemy_poof", global_position, -4.0)
	_death_puff()
	Quests.on_enemy_killed(kind, last_cast_id)
	Tutorial.on_enemy_killed(self)
	var p := get_tree().get_first_node_in_group("player")
	if p:
		Equipment.fire_event(Equipment.RingEvent.ENEMY_KILLED, p)
	if p and not config.get("no_loot", false):
		var source: String = LootSystem.tables().monster_sources.get(kind, config.get("source", "enemy"))
		if not variant.is_empty():
			source = "elite" if int(Bestiary.entry(variant).get("rank", 0)) >= 2 or source == "elite" else "veteran"
		var position_on_ground := global_position + Vector3.UP * 0.44
		var coins: int = {"enemy": 2, "veteran": 5, "elite": 9}.get(source, 2)
		coins = roundi(coins * (1.0 + maxi(0, story) * STORY_COINS))
		LootPickup.spawn(get_parent(), position_on_ground, p, int(config.xp), null, coins)
		var drop := LootSystem.roll(source, loot_region(), GameState.loot_state)
		if drop:
			var landing := position_on_ground - Vector3.UP * 0.14
			for direction in [Vector3.BACK, Vector3.LEFT, Vector3.FORWARD, Vector3.RIGHT]:
				var candidate: Vector3 = landing + direction * 0.7
				if p.world and p.world.is_walkable(Vector2i(floori(candidate.x), floori(candidate.z))):
					landing = p.world.grounded_below(candidate, 0.3)
					break
			LootPickup.spawn(get_parent(), landing, p, 0, drop, 0, "", position_on_ground)
		if _core_trophy:
			var claim := "core_trophy_" + str(Bestiary.entry(variant).id)
			if not GameState.flags.has(claim):
				var trophy := ItemData.create("wand", "rare", false, GameState.region, ItemData.WandStyle.RUNIC)
				LootPickup.spawn(get_parent(), position_on_ground + Vector3.RIGHT * 0.4, p, 0, trophy, 0, claim)
	if p and not config.get("no_loot", false):
		var scroll := Skills.roll_scroll("enemy")
		if scroll != "":
			ScrollPickup.spawn(get_parent(), global_position + Vector3.UP * 0.5, p, scroll)
	if poison_stacks > 0 and Skills.has("poison_cloud"):
		SpellEffects.zone(get_parent(), global_position, "poison", float(Skills.param("poison_cloud", "radius", 1.6)),
			float(Skills.param("poison_cloud", "seconds", 3.0)), p, "toxic_cloud")
	if last_element == 8 and Skills.has("shadow_dread"):
		for e in SpellEffects.enemies_near(get_tree(), global_position, float(Skills.param("shadow_dread", "radius", 4.0)), self):
			e.fear_time = float(Skills.param("shadow_dread", "seconds", 2.0))
	if config.has("respawn"):
		_schedule_respawn(float(config.respawn))
	killed.emit(self)


## Cvičný panák se po chvíli znovu postaví (na stejném místě, nový uzel). Timer je dítě rodiče,
## takže se při opuštění scény zruší s ní.
func _schedule_respawn(seconds: float) -> void:
	var t := Timer.new()
	t.one_shot = true
	t.wait_time = seconds
	t.autostart = true
	t.timeout.connect(Enemy._respawn.bind(t, kind, _home))
	get_parent().add_child(t)


static func _respawn(timer: Timer, k: String, pos: Vector3) -> void:
	var e := Enemy.new()
	e.kind = k
	e.position = pos
	timer.get_parent().add_child(e)
	timer.queue_free()


func _on_anim_finished() -> void:
	if state == State.DEAD:
		queue_free()
	elif sprite.animation.begins_with("hit") or sprite.animation.begins_with("attack") or sprite.animation.begins_with("cast"):
		sprite.play(_anim_name("idle"))


## D-195: obláček při smrti – prach a jiskry v barvě posledního zásahu (místo pouhého zmizení).
func _death_puff() -> void:
	var parent := get_parent()
	if parent == null:
		return
	var color := Skills.element_color(mark_element) if mark_element > 0 else Color("#cfc6b8")
	Fx.burst(parent, global_position + Vector3(0, 0.45, 0), Fx.vis(maxi(mark_element, 0)), 26, color.lerp(Color.WHITE, 0.3))
	Fx.burst(parent, global_position + Vector3(0, 0.15, 0), Fx.vis(4), 14, Color("#8a7f70"))
