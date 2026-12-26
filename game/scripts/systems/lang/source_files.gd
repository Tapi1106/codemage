extends RefCounted
## Projekt z více souborů jako jeden text (CompilerBackend.FILE_MARK), jak ho hra ukládá a posílá interpretům.
## Každý soubor se čte zvlášť, text před ním nahradí mezery. Řádky a sloupce v hláškách tak platí v celém textu.

static var _mark := RegEx.create_from_string("(?m)^// ===== soubor: (.+?) =====$")
static var _letters := RegEx.create_from_string("[^\\n]")


class Part extends RefCounted:
	var name: String
	var text: String               ## mezery místo předchozích souborů a za nimi obsah souboru
	var line: int                  ## řádek značky


## Soubory projektu, hlavní první. Program bez značek vrátí prázdné pole.
static func parts(code: String, main: String) -> Array[Part]:
	var out: Array[Part] = []
	var marks := _mark.search_all(code)
	for i in marks.size():
		var part := Part.new()
		part.name = marks[i].get_string(1)
		var start := marks[i].get_end()
		var end := marks[i + 1].get_start() if i + 1 < marks.size() else code.length()
		part.text = _letters.sub(code.left(start), " ", true) + code.substr(start, end - start)
		part.line = code.count("\n", 0, start) + 1 if start else 1
		if part.name == main:
			out.push_front(part)
		else:
			out.append(part)
	return out


## Nahlásí chybějící hlavní soubor a soubor uvedený dvakrát.
static func sound(rt, files: Array[Part], main: String) -> bool:
	var seen := {}
	for part in files:
		if seen.has(part.name.to_lower()):
			rt.report(part.line, 1, 1, "files", "Soubor %s je v projektu dvakrát." % part.name, "The project has the file %s twice." % part.name, "Jeden přejmenuj, nebo smaž.", "Rename or delete one.")
			return false
		seen[part.name.to_lower()] = true
	if files[0].name != main:
		rt.report(files[0].line, 1, 1, "files", "V projektu chybí hlavní soubor %s." % main, "The project has no main file %s." % main, "Začátek programu dej do souboru %s." % main, "Put the start of the program into %s." % main)
		return false
	return true
