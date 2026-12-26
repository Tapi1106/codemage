class_name ProjectFiles
extends RefCounted
## D-286. Složka hráče je pouze zdroj pro kontrolu. Zapisujeme jen nové soubory na výslovné přání.

const STARTERS := "res://data/projects/cizi/"
const MAIN := {"cpp":"main.cpp", "python":"main.py", "javascript":"main.js", "java":"Main.java",
	"csharp":"Program.cs", "c":"main.c", "sql":"main.sql"}
const IDS := ["venku_dilna", "venku_zadani", "venku_cizi", "venku_vlastni"]
const MAX_BYTES := 2 * 1024 * 1024
static var documents_override := ""


static func folder(lang: String, id: String, create := false) -> String:
	if lang not in MAIN or id not in IDS:
		return ""
	var root := documents_override if documents_override != "" else OS.get_system_dir(OS.SYSTEM_DIR_DOCUMENTS)
	if root.is_empty():
		return ""
	if create and not DirAccess.dir_exists_absolute(root) and DirAccess.make_dir_recursive_absolute(root) != OK:
		return ""
	var dir := DirAccess.open(root)
	for part in ["CodeMage", lang, id]:
		if dir == null or leads_away(dir, part):
			return ""
		if create and not dir.dir_exists(part) and dir.make_dir(part) != OK:
			return ""
		if dir.change_dir(part) != OK:
			return ""
	return dir.get_current_dir()


## Odkaz vedoucí jinam (symlink, junction). Soubory a složky z OneDrive mají ve Windows stejný příznak, ale vedou samy na sebe.
static func leads_away(dir: DirAccess, name: String) -> bool:
	if not dir.is_link(name):
		return false
	if not CompilerBackend.is_windows():
		return true
	var here := dir.read_link(dir.get_current_dir()).replace("\\", "/")
	return dir.read_link(name).replace("\\", "/").to_lower() != here.path_join(name).to_lower()


static func allowed(lang: String, name: String) -> bool:
	if lang == "cpp":
		return CompilerBackend.project_file_allowed(name)
	if not RegEx.create_from_string("^[A-Za-z_][A-Za-z0-9_-]*\\.[A-Za-z]+$").search(name):
		return false
	if RegEx.create_from_string("^(con|prn|aux|nul|com[1-9]|lpt[1-9])\\.").search(name.to_lower()):
		return false
	return name.get_extension() == str(MAIN[lang]).get_extension() or (lang == "c" and name.ends_with(".h"))


static func split(lang: String, code: String) -> Dictionary:
	var files := CompilerBackend.split_files(code.replace("\r\n", "\n"))
	if lang != "cpp" and files.has("main.cpp") and not code.contains("// ===== soubor: "):
		return {MAIN[lang]: code}
	return files


static func join(lang: String, files: Dictionary) -> String:
	if files.size() == 1 and files.has(MAIN[lang]):
		return files[MAIN[lang]]
	# Hlavní soubor na konec: testy jednotlivých funkcí za program připisují vlastní kód a ten musí vidět importy.
	if lang != "cpp" and files.has(MAIN[lang]):
		files = files.duplicate()
		var main: String = files[MAIN[lang]]
		files.erase(MAIN[lang])
		files[MAIN[lang]] = main
	return CompilerBackend.join_files(files)


static func is_test(name: String) -> bool:
	var stem := name.get_basename().to_lower()
	return stem.begins_with("test") or stem.ends_with("_test") or stem.ends_with("tests")


static func sources(lang: String, path: String, include_tests := false) -> Dictionary:
	var files := {}
	var dir := DirAccess.open(path) if path != "" else null
	if dir == null:
		return {}
	var total := 0
	for name in dir.get_files():
		if not allowed(lang, name) or (not include_tests and is_test(name)) or leads_away(dir, name):
			continue
		var file := FileAccess.open(path.path_join(name), FileAccess.READ)
		if not file:
			return {}
		total += file.get_length()
		if total > MAX_BYTES or files.size() >= 128:
			return {}
		files[name] = file.get_as_text().replace("\r\n", "\n")
	return files


static func read_text(path: String, name: String) -> String:
	var dir := DirAccess.open(path) if path != "" else null
	if not dir or leads_away(dir, name) or not dir.file_exists(name):
		return ""
	var f := FileAccess.open(path.path_join(name), FileAccess.READ)
	return f.get_as_text().replace("\r\n", "\n") if f and f.get_length() <= MAX_BYTES else ""


static func has_starter(lang: String) -> bool:
	var path := STARTERS + lang + "/"
	return FileAccess.file_exists(path + MAIN[lang]) and FileAccess.file_exists(path + "README.md")


static func create(lang: String, id: String, code := "") -> String:
	var files := {}
	if id == "venku_dilna":
		files = split(lang, code)
		if lang == "javascript":
			files["readline.cjs"] = NODE_INPUT
	elif id == "venku_cizi" and has_starter(lang):
		files = sources(lang, STARTERS + lang)
		files["README.md"] = read_text(STARTERS + lang, "README.md")
	return save(lang, id, files)


## Kopie má za příponou .copyN, takže při překladu ani načtení nevznikne druhý main.
static func save(lang: String, id: String, files: Dictionary) -> String:
	var cs := Loc.language == "cs"
	var path := folder(lang, id, true)
	var failure := "Složku nebo soubor nelze zapsat." if cs else "Cannot write the folder or file."
	if path == "":
		return failure
	var dir := DirAccess.open(path)
	var seen := {}
	for name: String in files:
		if (name not in ["README.md", "readline.cjs"] and not allowed(lang, name)) or seen.has(name.to_lower()):
			return failure + " " + name
		seen[name.to_lower()] = true
	var copies: PackedStringArray = []
	for name: String in files:
		var dest := name
		var n := 0
		var same := false
		while not same and (dir.is_link(dest) or dir.file_exists(dest) or dir.dir_exists(dest)):
			same = read_text(path, dest) == str(files[name]).replace("\r\n", "\n")
			if not same:
				n += 1
				dest = name + ".copy%d" % n
		if same:   # tenhle obsah už ve složce je
			if n:
				copies.append(dest)
			continue
		var f := FileAccess.open(path.path_join(dest), FileAccess.WRITE)
		if not f or not f.store_string(str(files[name])):
			return failure + " " + dest
		f.close()
		if n:
			copies.append(dest)
	if not copies.is_empty():
		return ("Původní soubory zůstaly. Změny najdeš v " if cs else "Kept your originals. Find the changes in ") + ", ".join(copies) + "\n" + path
	return ("Složka je připravená.\n" if cs else "Your folder is ready.\n") + path


## Reflog zahrnuje i přepínání větví, reset a další operace. Počítáme jen různé nové commity.
static func commits(path: String) -> Dictionary:
	var result := {"count":0, "days":0}
	var dir := DirAccess.open(path) if path != "" else null
	for part in [".git", "logs"]:
		if not dir or leads_away(dir, part) or dir.change_dir(part) != OK:
			return result
	if leads_away(dir, "HEAD") or not dir.file_exists("HEAD"):
		return result
	var file := FileAccess.open(dir.get_current_dir().path_join("HEAD"), FileAccess.READ)
	if not file or file.get_length() > MAX_BYTES:
		return result
	# Zpráva commitu nemusí být UTF-8. Potřebujeme jen ASCII hlavičku.
	var log_text := file.get_buffer(file.get_length()).get_string_from_ascii()
	var entry := RegEx.create_from_string("^(?:[0-9a-f]{40}|[0-9a-f]{64}) ([0-9a-f]{40}|[0-9a-f]{64}) .+ <[^>]*> ([0-9]{1,11}) ([+-])([01][0-9])([0-5][0-9])\\tcommit(?: \\((?:initial|merge)\\))?: .+")
	var seen := {}
	var days := {}
	for line in log_text.split("\n", false):
		var hit := entry.search(line)
		if not hit or seen.has(hit.get_string(1)):
			continue
		seen[hit.get_string(1)] = true
		var offset := 3600 * int(hit.get_string(4)) + 60 * int(hit.get_string(5))
		var timestamp := int(hit.get_string(2)) + (offset if hit.get_string(3) == "+" else -offset)
		days[Time.get_date_string_from_unix_time(timestamp)] = true
	return {"count":seen.size(), "days":days.size()}


## Node.js nemá globální readline() z herního editoru.
const NODE_INPUT := """const lines = require('node:fs').readFileSync(0, 'utf8').split(/\\r?\\n/);
let index = 0;
globalThis.readline = () => lines[index++];
"""
