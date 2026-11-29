extends Node
## Lokalizace cs/en: klíče z data/translations/strings.csv, texty dat (questy, dialogy) jako pole *_cs / *_en.

signal language_changed(lang: String)

var language := "cs"
var _strings: Dictionary = {}


func _ready() -> void:
	# všechny tabulky textů: UI, questy, Kodex
	for file in DirAccess.get_files_at("res://data/translations/"):
		if not file.ends_with(".csv"):
			continue
		var path: String = "res://data/translations/" + file
		var f := FileAccess.open(path, FileAccess.READ)
		var header := f.get_csv_line()
		while not f.eof_reached():
			var row := f.get_csv_line()
			if row.size() < header.size() or row[0] == "":
				continue
			var entry := {}
			for i in range(1, header.size()):
				entry[header[i]] = row[i]
			_strings[row[0]] = entry


func has_key(key: String) -> bool:
	return _strings.has(key)


func set_language(lang: String) -> void:
	language = lang if lang in ["cs", "en"] else "cs"
	GameState.language = language
	GameState.recompile_all()
	language_changed.emit(language)


## Přeložený UI řetězec podle klíče.
func t(key: String) -> String:
	var e: Dictionary = _strings.get(key, {})
	return e.get(language, e.get("cs", key))


## Text z datového slovníku: pick(quest, "title") → quest.title_cs / quest.title_en.
func pick(data: Dictionary, base: String) -> String:
	return str(data.get("%s_%s" % [base, language], data.get(base + "_cs", data.get(language, data.get("cs", "")))))
