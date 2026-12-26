class_name HintSkeleton
extends RefCounted
## Poslední nápověda: kostra řešení s mezerami místo hotového kódu. Hráč vidí stavbu, obsah doplní sám.
## Řádky, které už má v zadání, zůstanou beze změny.

const GAP := "____"
const SQL_CLAUSES := "INSERT INTO|DELETE FROM|CREATE TABLE|CREATE VIEW|CREATE TRIGGER|GROUP BY|ORDER BY|PARTITION BY|LEFT JOIN|UNION ALL|WITH RECURSIVE" \
	+ "|SELECT DISTINCT|SELECT|FROM|WHERE|HAVING|LIMIT|OFFSET|INNER JOIN|JOIN|ON|UNION|INTERSECT|EXCEPT|VALUES|UPDATE|SET|WITH|CASE|WHEN|THEN|ELSE|END|BEGIN|COMMIT|ROLLBACK"


static func of(solution: String, starter: String, language: String) -> String:
	if language == "sql":
		return _sql(solution)
	var known := {}
	for line in starter.split("\n"):
		known[line.strip_edges()] = true
	var out: PackedStringArray = []
	var gaps := 0
	for line in solution.strip_edges(false, true).split("\n"):
		var shown := line if known.has(line.strip_edges()) else _line(line, language)
		if shown.contains(GAP):
			gaps += 1
		out.append(shown)
	if gaps == 0:
		return _differences(starter, out)
	return "\n".join(out)


## Řešení jen přehazuje nebo maže řádky ze zadání: mezera je tam, kde se liší.
static func _differences(starter: String, lines: PackedStringArray) -> String:
	var before := starter.strip_edges(false, true).split("\n")
	var top := 0
	while top < mini(before.size(), lines.size()) and before[top] == lines[top]:
		top += 1
	var bottom := 0
	while bottom < mini(before.size(), lines.size()) - top and before[-1 - bottom] == lines[-1 - bottom]:
		bottom += 1
	var middle: PackedStringArray = []
	for line in lines.slice(top, lines.size() - bottom):
		middle.append(_indent(line) + GAP)
	if middle.is_empty():
		middle.append(GAP + "  (řádek navíc / extra line)")
	return "\n".join(lines.slice(0, top) + middle + lines.slice(lines.size() - bottom))


static func _indent(line: String) -> String:
	return line.left(line.length() - line.strip_edges(true, false).length())


static func _line(line: String, language: String) -> String:
	var text := line.strip_edges()
	var indent := _indent(line)
	var python := language == "python"
	if text.is_empty() or _matches("^[{}\\[\\]();,]*$", text):
		return line
	if text.begins_with("#" if python else "//"):
		return line
	if _matches("^(?:import|from|using|#include|#define|package)\\b|^#", text):
		return line
	if _matches("^(?:\\}\\s*)?(?:else|try|finally|do|pass|break;?|continue;?|default)\\s*[:{]?$", text):
		return line
	var m := _search("^((?:\\}\\s*)?(?:else if|if|elif|while|for|foreach|switch|match|case|catch|except|with|using))\\b(.*)$", text)
	if m != null:
		var keyword := m.get_string(1)
		if python:
			return indent + ("for %s in %s:" % [GAP, GAP] if keyword == "for" else "%s %s:" % [keyword, GAP])
		if keyword == "case":
			return indent + "case %s" % GAP
		return indent + "%s (%s)%s" % [keyword, GAP, " {" if text.ends_with("{") else " %s;" % GAP if text.ends_with(";") else ""]
	m = _search("^(return|throw|raise|yield|assert)\\b\\s*(.*)$", text)
	if m != null:
		if m.get_string(2) in ["", ";"]:
			return line
		return indent + "%s %s%s" % [m.get_string(1), GAP, _tail(text)]
	if text.ends_with(":" if python else "{") and not text.contains("=>") and not _matches("(?<![=!<>])=(?!=)", text.get_slice("(", 0)):
		return line   # hlavička funkce nebo třídy
	m = _search("^([^=]*?[^=!<>+\\-*/%&|^])\\s*((?:\\+|-|\\*|/|%|//|&|\\||\\^)?=)(?![=>])\\s*(.+)$", text)
	if m != null:
		return indent + "%s %s %s%s" % [m.get_string(1), m.get_string(2), GAP, _tail(text)]
	m = _search("^((?:await\\s+)?[.\\w]+(?:\\.\\w+)*)\\(.*$", text)
	if m != null:
		return indent + "%s(%s)%s" % [m.get_string(1), "" if text.contains("()") else GAP, _tail(text)]
	return indent + GAP


static func _tail(text: String) -> String:
	return ";" if text.ends_with(";") else " {" if text.ends_with("{") else ""


## SQL: zůstanou názvy částí dotazu, jejich obsah zmizí.
static func _sql(solution: String) -> String:
	var out: PackedStringArray = []
	for statement in solution.split(";", false):
		if statement.strip_edges().is_empty():
			continue
		var words: PackedStringArray = []
		for m in RegEx.create_from_string("(?i)\\b(?:%s)\\b" % SQL_CLAUSES).search_all(statement):
			var word := m.get_string().to_upper()
			words.append(word if word in ["END", "BEGIN", "COMMIT", "ROLLBACK", "UNION", "UNION ALL", "INTERSECT", "EXCEPT"] else word + " " + GAP)
		out.append("\n".join(words) if not words.is_empty() else GAP)
	return ";\n".join(out) + ";"


static func _search(pattern: String, text: String) -> RegExMatch:
	return RegEx.create_from_string(pattern).search(text)


static func _matches(pattern: String, text: String) -> bool:
	return _search(pattern, text) != null
