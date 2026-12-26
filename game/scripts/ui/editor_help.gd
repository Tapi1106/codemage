class_name EditorHelp
extends RefCounted
## Pomůcky editoru pro začátečníky (DESIGN_ONBOARDING §5): tooltip na každém slově
## (res://data/codex/tokens.json) a přátelské vysvětlení chyb (res://data/codex/mistakes.json).

const TWO_CHAR_OPS := ["==", "!=", "<=", ">=", "++", "--", "+=", "-=", "*=", "/=", "%=", "&&", "||", "->", "::", "//", "<<", ">>"]

const PYTHON_TOPICS := {
	"def": "functions", "return": "functions", "=": "variables", "#number": "variables",
	"//": "integer_division", "/": "integer_division", "%": "modulo",
	"if": "conditions", "elif": "conditions", "else": "conditions",
	"and": "short_circuit", "or": "short_circuit", "not": "short_circuit",
	"for": "loops", "while": "py_while", "range": "loops", "break": "py_while", "continue": "py_while",
	"append": "arrays", "[": "arrays", "#string": "string", "str": "string",
	"None": "py_aliases", "get": "py_records", "sorted": "py_sorting",
	"try": "exceptions", "except": "exceptions", "raise": "exceptions", "finally": "py_cleanup",
	"input": "py_input", "print": "py_input", "int": "py_input", "assert": "py_testing",
	"class": "py_classes", "self": "py_classes", "super": "py_inheritance", "import": "py_modules", "from": "py_modules",
	"lambda": "py_sorting", "with": "py_files", "open": "py_files", "yield": "py_generators", "match": "py_match", "case": "py_match",
	"len": "arrays", "dict": "py_dicts", "tuple": "py_tuples", "dataclass": "py_dataclass",
}


static var _tokens: Dictionary = {}
static var _mistakes: Dictionary = {}
static var _loaded := false


static func _load() -> void:
	if _loaded:
		return
	_loaded = true
	var t = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/tokens.json"))
	if typeof(t) == TYPE_DICTIONARY:
		_tokens = t.get("tokens", {})
	var m = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/mistakes.json"))
	if typeof(m) == TYPE_DICTIONARY:
		_mistakes = m.get("mistakes", {})


static func _is_ident(c: String) -> bool:
	return c != "" and (c == "_" or (c >= "a" and c <= "z") or (c >= "A" and c <= "Z") or (c >= "0" and c <= "9"))


## Token na pozici (sloupec 0-based) v textu řádku: identifikátor, číslo, operátor nebo závorka.
## „Fire“ v „Element::Fire“ vrací „Element::Fire“.
static func token_at(line_text: String, col: int, language := CodeLanguage.of("cpp")) -> String:
	if col < 0 or col >= line_text.length():
		return ""
	# komentář
	var comment := line_text.find(language.comment)
	if comment >= 0 and col >= comment:
		return language.comment
	var c := line_text[col]
	if _is_ident(c):
		var a := col
		var b := col
		while a > 0 and _is_ident(line_text[a - 1]):
			a -= 1
		while b + 1 < line_text.length() and _is_ident(line_text[b + 1]):
			b += 1
		var word := line_text.substr(a, b - a + 1)
		if word.is_valid_int() or word.is_valid_float():
			return "#number"
		if a >= 2 and line_text.substr(a - 2, 2) == "::":
			var s := a - 2
			while s > 0 and _is_ident(line_text[s - 1]):
				s -= 1
			return line_text.substr(s, a - 2 - s) + "::" + word
		return word
	if c == "\"" or (c == "'" and not language.is_cpp()):
		return "#string"
	for start in [col - 1, col]:
		if start >= 0 and start + 2 <= line_text.length():
			var two := line_text.substr(start, 2)
			if two in TWO_CHAR_OPS:
				return two
	if c.strip_edges() == "":
		return ""
	return c


## Krátké české vysvětlení tokenu + odkaz do Kodexu ({text, codex}). Prázdné = nic.
static func explain_token(token: String) -> Dictionary:
	_load()
	if token == "":
		return {}
	var e: Dictionary = _tokens.get(token, {})
	if e.is_empty() and token.contains("::"):
		e = _tokens.get(token.get_slice("::", 0) + "::*", {})
	if e.is_empty():
		return {}
	var lang := Loc.language if Loc.language in ["cs", "en"] else "cs"
	return {"text": str(e.get(lang, e.get("cs", ""))), "codex": str(e.get("codex", "")), "token": token}


static func tooltip(line_text: String, col: int, language := CodeLanguage.of("cpp")) -> String:
	var tok := token_at(line_text, col, language)
	var e := explain_token(tok) if language.is_cpp() else {}
	if not language.is_cpp():
		var topics: Dictionary = PYTHON_TOPICS if language.id == "python" else language.curriculum().get("tokens", {})
		var id := str(topics.get(tok, topics.get(tok.to_upper(), "")))
		if id != "":
			e = {"text": Lessons.tip(id), "codex": id}
	if e.is_empty():
		return ""
	var shown := tok
	if tok == "#number":
		shown = "číslo"
	elif tok == "#string":
		shown = "\"text\""
	var t := "%s — %s" % [shown, e.text]
	if e.codex != "" and Codex.has_entry(e.codex):
		t += "\nKodex: " + Codex.title(e.codex)
	return t


## Přátelská chyba: {title, how, codex} podle kódu diagnostiky (výchozí = obecná rada).
static func friendly(diag: Dictionary) -> Dictionary:
	_load()
	var code := str(diag.get("code", ""))
	var locked := _locked(diag)
	if not locked.is_empty():
		return locked
	var e: Dictionary = _mistakes.get(code, {})
	if e.is_empty() and code.begins_with("feature_locked"):
		e = _mistakes.get("feature_locked", {})
	if e.is_empty() and diag.get("severity", "") == "error":
		e = _mistakes.get("default", {})
	if e.is_empty():
		return {}
	var lang := Loc.language if Loc.language in ["cs", "en"] else "cs"
	# hláška jmenuje funkci, která chybí, a to v zápisu jazyka hry
	var title := str(diag.message) if code == "missing_entry" and diag.get("message", "") != "" else str(e.get("title_" + lang, e.get("title_cs", "")))
	return {"title": title, "how": str(e.get("how_" + lang, e.get("how_cs", ""))),
		"codex": str(e.get("codex", ""))}


## D-169: zamčené věci (svitek, část jazyka, element) – co přesně ještě neumíš a kde se to odemkne.
static func _locked(diag: Dictionary) -> Dictionary:
	var cs := Loc.language != "en"
	var code := str(diag.get("code", ""))
	if code == "element_locked":
		return {"title": str(diag.get("message", "")), "how": str(diag.get("hint", "")), "codex": ""}
	if code == "scroll_locked":
		var name := str(diag.get("message", "")).get_slice(":", 1).strip_edges()
		var phase := LearningProgress.scroll_phase(name)
		var shown := name.get_slice(".", 1) if "." in name else name
		return {"title": ("Tohle ještě nemáš odemčené: %s()" if cs else "Not unlocked yet: %s()") % shown,
			"how": LearningProgress.unlock_text(phase) if phase > 1 else str(diag.get("hint", "")), "codex": "game_vs_cpp"}
	if code.begins_with("feature_locked."):
		var key := code.get_slice(".", 1)
		var names: Array = LearningProgress.FEATURE_NAME.get(key, [key, key])
		return {"title": ("Tohle ještě neumíš: %s" if cs else "You have not learned this yet: %s") % names[0 if cs else 1],
			"how": LearningProgress.unlock_text(int(LearningProgress.FEATURE_PHASE.get(key, 0))), "codex": ""}
	return {}


## Detekce častých chyb z výsledku testů (§5: off-by-one, celočíselné dělení, záměna = a ==).
## results = výsledek Quests.evaluate. Vrací seznam českých vět (cílená vysvětlení).
static func test_mistakes(code: String, results: Dictionary) -> Array:
	var out: Array = []
	var failed := false
	var off_by_one := false
	var lost_fraction := false
	for t in results.get("results", []):
		if t.passed:
			continue
		failed = true
		var exp = t.get("expect")
		var act = t.get("actual")
		if typeof(exp) in [TYPE_INT, TYPE_FLOAT] and typeof(act) in [TYPE_INT, TYPE_FLOAT]:
			var diff := absf(float(exp) - float(act))
			if is_equal_approx(diff, 1.0):
				off_by_one = true
			if absf(float(exp) - round(float(exp))) > 0.001 and is_equal_approx(float(act), floor(float(exp))):
				lost_fraction = true
	if not failed:
		return out
	if off_by_one and (code.contains("<=") or code.contains("< ") or code.contains("for")):
		out.append("Výsledek se liší přesně o 1 – častá chyba „o jedna vedle“ (off-by-one). Zkontroluj, jestli má být v podmínce < nebo <=, a odkud počítáš (0 nebo 1).")
	if lost_fraction:
		out.append("Výsledek je jen celá část správné hodnoty – dělíš celé číslo celým číslem? 7 / 2 je 3, ale 7 / 2.0 je 3,5.")
	if code.contains("if (") and RegEx.create_from_string("if\\s*\\([^=!<>]*[^=!<>]=[^=][^)]*\\)").search(code) != null:
		out.append("V podmínce if je jedno „=“. To je přiřazení, ne porovnání – porovnání je „==“.")
	return out
