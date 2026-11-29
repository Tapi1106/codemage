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
	number_color = Color("#f2c14e")
	symbol_color = Color("#9aa5b1")
	function_color = Color("#7ad3f5")
	member_variable_color = Color("#d6deeb")
	for k in KEYWORDS:
		add_keyword_color(k, Color("#c792ea"))
	for t in TYPES:
		add_keyword_color(t, Color("#7fdb8a"))
	add_color_region("//", "", Color("#5c6773"), true)
	add_color_region("/*", "*/", Color("#5c6773"))
	add_color_region("\"", "\"", Color("#ecc48d"))
	add_color_region("'", "'", Color("#ecc48d"))
