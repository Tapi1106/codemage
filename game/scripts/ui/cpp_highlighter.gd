class_name CppHighlighter
extends CodeHighlighter
## Zvýraznění syntaxe C++ v herním editoru (terminálový styl).

const KEYWORDS := [
	"if", "else", "for", "while", "do", "switch", "case", "default", "break", "continue",
	"return", "const", "auto", "struct", "class", "public", "private", "protected",
	"virtual", "override", "new", "delete", "template", "typename", "using", "namespace",
	"this", "nullptr", "true", "false", "static_cast", "enum", "static",
]
const TYPES := [
	"int", "double", "float", "bool", "void", "char", "long", "short", "unsigned",
	"Mage", "World", "Enemy", "Target", "Spell", "Damage", "Vec2", "Element", "Event", "std",
]


func _init() -> void:
	Settings.appearance_changed.connect(_refresh_palette)
	_refresh_palette()


func _refresh_palette() -> void:
	clear_keyword_colors()
	clear_color_regions()
	var keyword := Color("#c792ea")
	var type := Color("#7fdb8a")
	var literal := Color("#ecc48d")
	var comment := Color("#929fae")
	var callable := Color("#7ad3f5")
	var number := Color("#f2c14e")
	if Settings.colorblind_syntax:
		keyword = Color("#ffb55a")
		type = Color("#78c8ff")
		literal = Color("#f5df80")
		callable = Color("#e4bcf5")
		number = Color("#f4f4f4")
	if Settings.high_contrast:
		comment = Color("#cccccc")
		symbol_color = Color.WHITE
	else:
		symbol_color = Color("#9aa5b1")
	number_color = number
	function_color = callable
	member_variable_color = Color("#d6deeb")
	for k in KEYWORDS:
		add_keyword_color(k, keyword)
	for t in TYPES:
		add_keyword_color(t, type)
	add_color_region("//", "", comment, true)
	add_color_region("/*", "*/", comment)
	add_color_region("\"", "\"", literal)
	add_color_region("'", "'", literal)
	clear_highlighting_cache()
