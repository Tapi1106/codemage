extends Node
## Kodex (DESIGN 2.7): záznamy z res://data/codex/*.json – vysvětlení, příklad, častá chyba, odkazy na questy.

var entries: Array = []
var _by_id: Dictionary = {}


func _ready() -> void:
	for f in DirAccess.get_files_at("res://data/codex/"):
		if f.ends_with(".json"):
			var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/" + f))
			for e in d.entries:
				entries.append(e)
				_by_id[e.id] = e


func has_entry(id: String) -> bool:
	return _by_id.has(id)


func entry(id: String) -> Dictionary:
	return _by_id.get(id, {})


func title(id: String) -> String:
	return Loc.t(_by_id[id].title_key) if _by_id.has(id) else id


## Text záznamu pro RichTextLabel (BBCode).
func bbcode(id: String) -> String:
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
	if not quests.is_empty():
		parts.append("[i]%s %s[/i]" % ["Procvičíš v:" if Loc.language == "cs" else "Practice in:", ", ".join(quests)])
	return "\n\n".join(parts)
