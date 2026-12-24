class_name LanguageHighlighter
extends CodeHighlighter
## Zvýraznění syntaxe v herním editoru (terminálový styl). Slova a komentáře bere z jazyka kódu.

var language := CodeLanguage.of("cpp"):
	set(value):
		if language != value:
			language = value
			_refresh_palette()


func _init(code_language := CodeLanguage.of("cpp")) -> void:
	language = code_language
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
	for k in language.profile.keywords:
		_add_word(k, keyword)
	for t in language.profile.types:
		_add_word(t, type)
	add_color_region(language.comment, "", comment, true)
	if language.id != "python":
		add_color_region("/*", "*/", comment)
	for quote in language.profile.quotes:
		add_color_region(quote, quote, literal)
	clear_highlighting_cache()


## SQL nerozlišuje velikost písmen, slova se barví v obou podobách.
func _add_word(word: String, color: Color) -> void:
	add_keyword_color(word, color)
	if language.profile.get("any_case", false):
		add_keyword_color(word.to_lower(), color)
		add_keyword_color(word.to_upper(), color)
