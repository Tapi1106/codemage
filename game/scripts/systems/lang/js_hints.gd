extends RefCounted
## Rady k chybám začátečníků: překlepy, slova z jiných jazyků a jména, která JavaScript má, ale CodeMage je neumí.

## Jméno, které v JavaScriptu neexistuje -> [rada česky, rada anglicky].
const FOREIGN := {
	"elif": ["Další podmínka se píše else if (…).", "Write another condition as else if (…)."],
	"elseif": ["Další podmínka se píše else if (…).", "Write another condition as else if (…)."],
	"and": ["A zároveň se píše &&.", "Write “and” as &&."],
	"or": ["Nebo se píše ||.", "Write “or” as ||."],
	"not": ["Opak podmínky se píše !.", "Write “not” as !."],
	"True": ["Pravda se píše malým písmenem: true.", "Use lower case: true."],
	"False": ["Nepravda se píše malým písmenem: false.", "Use lower case: false."],
	"None": ["Prázdná hodnota se píše null.", "The empty value is null."],
	"nil": ["Prázdná hodnota se píše null.", "The empty value is null."],
	"NULL": ["Prázdná hodnota se píše malými písmeny: null.", "Use lower case: null."],
	"nullptr": ["Prázdná hodnota se píše null.", "The empty value is null."],
	"self": ["Objekt metody je v JavaScriptu this.", "The object of a method is called this."],
	"len": ["Délku řekne vlastnost length, třeba pole.length.", "Use the property length, for example list.length."],
	"range": ["Počítání zapiš cyklem for (let i = 0; i < 5; i++).", "Count with for (let i = 0; i < 5; i++)."],
	"input": ["Řádek vstupu přečte readline().", "Read a line of input with readline()."],
	"prompt": ["Řádek vstupu přečte readline().", "Read a line of input with readline()."],
	"alert": ["Text vypiš přes console.log(…).", "Print text with console.log(…)."],
	"println": ["Text vypiš přes console.log(…).", "Print text with console.log(…)."],
	"printf": ["Text vypiš přes console.log(…).", "Print text with console.log(…)."],
	"echo": ["Text vypiš přes console.log(…).", "Print text with console.log(…)."],
	"cout": ["Text vypiš přes console.log(…).", "Print text with console.log(…)."],
	"str": ["Na text převádí String(x).", "Convert to text with String(x)."],
	"int": ["Na celé číslo převádí Math.trunc(x), text čte Number(text).", "Use Math.trunc(x) for whole numbers and Number(text) to read a text."],
	"float": ["Číslo z textu přečte Number(text).", "Read a number from a text with Number(text)."],
	"abs": ["Napiš Math.abs(x).", "Write Math.abs(x)."],
	"min": ["Napiš Math.min(a, b).", "Write Math.min(a, b)."],
	"max": ["Napiš Math.max(a, b).", "Write Math.max(a, b)."],
	"round": ["Napiš Math.round(x).", "Write Math.round(x)."],
	"sqrt": ["Napiš Math.sqrt(x).", "Write Math.sqrt(x)."],
	"floor": ["Napiš Math.floor(x).", "Write Math.floor(x)."],
	"vec2": ["Směr vytvoří new Vec2(x, y).", "Create a direction with new Vec2(x, y)."],
	"sleep": ["Kouzlo počká přes wait(sekundy).", "Pause a spell with wait(seconds)."],
}
## Skutečná jména JavaScriptu nebo prohlížeče, která tu nejsou.
const UNSUPPORTED := ["Proxy", "WeakRef", "FinalizationRegistry", "require", "module", "exports", "process", "globalThis", "window", "document",
	"fetch", "eval", "Function", "Iterator", "Int8Array", "Uint8Array", "Uint8ClampedArray", "Int16Array", "Uint16Array", "Int32Array",
	"Uint32Array", "Float32Array", "Float64Array", "BigInt64Array", "BigUint64Array", "ArrayBuffer", "confirm", "localStorage", "Atomics",
	"DataView", "SharedArrayBuffer", "Buffer", "global", "navigator", "URL", "URLSearchParams", "TextEncoder", "TextDecoder", "crypto",
	"requestAnimationFrame", "escape", "unescape", "AbortController", "Temporal"]
const LENGTH_TYPOS := ["lenght", "lengh", "legth", "lenth", "leght", "lengt", "Length"]
## Slova, kterými v jiných jazycích začíná deklarace.
const TYPES := ["int", "double", "float", "string", "String", "bool", "boolean", "char", "auto", "long", "number", "Number",
	"Boolean", "Int", "val", "final", "dim", "local"]


## Nejpodobnější jméno, nebo prázdný text.
static func closest(name: String, candidates: Array) -> String:
	if name.length() < 2 or name.length() > 40:
		return ""
	var best := ""
	var best_distance := 2 + name.length() / 4
	for candidate: String in candidates:
		if candidate == name or candidate.length() < 2 or absi(candidate.length() - name.length()) >= best_distance:
			continue
		if candidate.to_lower() == name.to_lower():
			return candidate
		var distance := _distance(name, candidate)
		if distance < best_distance and distance * 2 <= maxi(name.length(), candidate.length()):
			best = candidate
			best_distance = distance
	return best


## Počet oprav (vložení, smazání, změna, prohození sousedů).
static func _distance(a: String, b: String) -> int:
	var before := []
	var row := range(b.length() + 1)
	for i in range(1, a.length() + 1):
		var next := [i]
		for j in range(1, b.length() + 1):
			var cost := 0 if a[i - 1] == b[j - 1] else 1
			var value := mini(mini(row[j] + 1, next[j - 1] + 1), row[j - 1] + cost)
			if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
				value = mini(value, before[j - 2] + 1)
			next.append(value)
		before = row
		row = next
	return row[b.length()]
