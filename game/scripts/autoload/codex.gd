extends Node
## Kodex (DESIGN 2.7): záznamy z res://data/codex/*.json – vysvětlení, příklad, častá chyba, odkazy na questy.

signal open_requested(id: String)

var entries: Array = []
var _by_id: Dictionary = {}
var _git: Dictionary


func _ready() -> void:
	_git = JSON.parse_string(FileAccess.get_file_as_string(Quests.OUTSIDE)).git
	for f in DirAccess.get_files_at("res://data/codex/"):
		if f.ends_with(".json"):
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/" + f))
			for e in d.get("entries", []):   # tokens.json / mistakes.json nejsou záznamy
				entries.append(e)
				_by_id[e.id] = e


## Odkaz z editoru / chyby: otevři záznam v deníku (napojuje game.gd).
func request_open(id: String) -> void:
	if has_entry(id):
		open_requested.emit(id)


func visible_entries() -> Array:
	var pages: Array = entries if CodeLanguage.current().is_cpp() else Knowledge.concepts
	return pages + [_git] if "git" in GameState.codex else pages


func has_entry(id: String) -> bool:
	return not entry(id).is_empty()


func entry(id: String) -> Dictionary:
	if id == "git":
		return _git
	if not CodeLanguage.current().is_cpp():
		return Lessons.lesson(id)
	return _by_id.get(id, {})


func title(id: String) -> String:
	if id == "git" or not CodeLanguage.current().is_cpp():
		return Lessons.txt(entry(id).get("title", id))
	return Loc.t(_by_id[id].title_key) if _by_id.has(id) else id


## Text záznamu pro RichTextLabel (BBCode).
func bbcode(id: String) -> String:
	if id == "git" or not CodeLanguage.current().is_cpp():
		var lesson := entry(id)
		if lesson.is_empty():
			return ""
		return "[font_size=40][b]%s[/b][/font_size]\n\n%s\n\n[code]%s[/code]\n\n%s" % [
			title(id), Lessons.txt(lesson.text),
			str(lesson.example.code).replace("{v}", str(lesson.example.start)).replace("[", "[lb]"),
			Lessons.txt(lesson.mistake)]
	var e: Dictionary = _by_id.get(id, {})
	if e.is_empty():
		return ""
	var quests: Array = []
	for q in e.get("quests", []):
		if Quests.defs.has(q):
			quests.append(Quests.title(q))
	var ex := str(e.example).replace("[", "[lb]")
	var parts := [
		"[font_size=40][b]%s[/b][/font_size]" % title(id),
		Loc.t(e.text_key),
		"[b]%s[/b]\n[bgcolor=#2a1d14][color=#f4e6c4][code]%s[/code][/color][/bgcolor]" % ["Příklad:" if Loc.language == "cs" else "Example:", ex],
		"[b][color=#7a1f2b]%s[/color][/b] %s" % ["Častá chyba:" if Loc.language == "cs" else "Common mistake:", Loc.t(e.mistake_key)],
	]
	if e.has("real_world"):
		parts.append("[b][color=#1d3b2a]%s[/color][/b]\n[bgcolor=#14111c][color=#d6deeb][code]%s[/code][/color][/bgcolor]" % [
			"Ve skutečném světě:" if Loc.language == "cs" else "In the real world:", str(e.real_world).replace("[", "[lb]")])
	if e.has("note_key"):
		parts.append("[i][color=#6b3a2e]%s %s[/color][/i]" % ["Hra vs. C++:" if Loc.language == "cs" else "Game vs C++:", Loc.t(e.note_key)])
	if not quests.is_empty():
		parts.append("[i]%s %s[/i]" % ["Procvičíš v:" if Loc.language == "cs" else "Practice in:", ", ".join(quests)])
	return "\n\n".join(parts)
