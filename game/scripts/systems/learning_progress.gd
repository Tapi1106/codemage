class_name LearningProgress
extends RefCounted
## D-168: Postup učení. Co hráč smí v kódu používat (fáze jazyka), co je zamčené, kde se to naučí,
## a podrobný přehled všech regionů: pojmy a jejich stav, úkoly, boss a co jeho porážka odemkne.

## Fáze jazyka (cpplite FeatureFlags::forPhase). Fázi N odemkne boss regionu N-1, učí se v regionu N.
const LANGUAGE := [
	{"phase": 1, "region": 1,
		"what": ["proměnné a výpočty: int, double, bool, char, + - * / %, přiřazení, volání svitků (me.shoot …)",
			"variables and arithmetic: int, double, bool, char, + - * / %, assignment, calling scrolls (me.shoot …)"],
		"example": "int dmg = 3 * 2;\nme.shoot(Element::Fire, me.facing(), dmg);"},
	{"phase": 2, "region": 2,
		"what": ["podmínky: if / else, else if, switch, ternární ? :, porovnání a && || !",
			"conditions: if / else, else if, switch, ternary ? :, comparisons and && || !"],
		"example": "if (me.mana() > 10) {\n    me.shoot(Element::Ice, me.facing(), 5);\n} else {\n    me.heal(2);\n}"},
	{"phase": 3, "region": 3,
		"what": ["cykly: for, while, do-while, break, continue, vnořené cykly",
			"loops: for, while, do-while, break, continue, nested loops"],
		"example": "for (int i = 0; i < 3; i++) {\n    me.shoot(Element::Fire, me.facing(), 2);\n}"},
	{"phase": 4, "region": 4,
		"what": ["vlastní funkce: parametry, return, přetěžování, rekurze, předávání odkazem (&)",
			"your own functions: parameters, return, overloading, recursion, pass by reference (&)"],
		"example": "int double_it(int x) {\n    return x * 2;\n}"},
	{"phase": 5, "region": 5,
		"what": ["řetězce a kolekce: std::string, pole, std::vector, std::array, range-for",
			"strings and collections: std::string, arrays, std::vector, std::array, range-for"],
		"example": "std::vector<int> v = {1, 2, 3};\nfor (int x : v) { me.shoot(Element::Ice, me.facing(), x); }"},
	{"phase": 6, "region": 6,
		"what": ["paměť: reference, ukazatele, new / delete, chytré ukazatele",
			"memory: references, pointers, new / delete, smart pointers"],
		"example": "int hp = 10;\nint* p = &hp;\n*p = 12;"},
	{"phase": 7, "region": 7,
		"what": ["struct a class: členy, metody, konstruktory, dědičnost, virtual",
			"struct and class: members, methods, constructors, inheritance, virtual"],
		"example": "struct Rune {\n    int power = 3;\n};"},
	{"phase": 8, "region": 8,
		"what": ["šablony, lambdy a algoritmy STL (sort, find_if, count_if …), mapy a množiny",
			"templates, lambdas and STL algorithms (sort, find_if, count_if …), maps and sets"],
		"example": "std::sort(v.begin(), v.end(), [](int a, int b) { return a > b; });"},
]

const REGION_COUNT := 17

## Klíč zamčené části jazyka (cpplite feature_locked.<klíč>) → fáze, která ji odemkne.
const FEATURE_PHASE := {"conditions": 2, "loops": 3, "functions": 4, "strings": 5, "arrays": 5,
	"references": 6, "pointers": 6, "classes": 7, "templates": 8, "lambdas": 8}
const FEATURE_NAME := {"conditions": ["podmínky (if / else, switch)", "conditions (if / else, switch)"],
	"loops": ["cykly (for, while)", "loops (for, while)"], "functions": ["vlastní funkce", "your own functions"],
	"strings": ["řetězce a znaky", "strings and chars"], "arrays": ["pole a vektory", "arrays and vectors"],
	"references": ["reference (&)", "references (&)"], "pointers": ["ukazatele (*)", "pointers (*)"],
	"classes": ["struct a class", "struct and class"], "templates": ["šablony", "templates"],
	"lambdas": ["lambdy a algoritmy", "lambdas and algorithms"]}


## Fáze, ve které se odemkne svitek herního API (např. "wait" nebo "Mage.heal"); -1 = neznámý.
static func scroll_phase(scroll: String) -> int:
	var by_phase: Dictionary = Balance.scrolls.by_phase
	for phase in by_phase:
		if scroll in by_phase[phase]:
			return int(phase)
	return -1


## Česká / anglická věta, kde a jak se fáze jazyka odemkne (pro hlášky editoru).
static func unlock_text(phase: int) -> String:
	var cs := _cs()
	if phase <= 1 or phase > 8:
		return ""
	if GameState.language_phase >= phase:
		return "Už to máš odemčené." if cs else "You have already unlocked it."
	var region := phase
	var text := ("Odemkne se ve fázi %d: naučíš se to v Regionu %d – %s" if cs else "Unlocks in phase %d: you learn it in Region %d – %s") \
		% [phase, region, region_name(region)]
	if region_status(region) == "unvisited":
		text += " (ještě jsi tam nebyl)" if cs else " (not visited yet)"
	var boss := "r%d_boss" % (region - 1)
	text += (". Cestu tam otevře porážka bosse %s v Regionu %d. Přehled: Strom Znalostí (K) › Postup." if cs
		else ". Defeating %s in Region %d opens the way. Overview: Tree of Knowledge (K) › Progress.") \
		% [Quests.title(boss) if Quests.defs.has(boss) else "", region - 1]
	return text


## Hláška pro element, který hráč ještě neumí (kód Element::X v kouzle nebo výbavě).
static func element_lock_text(element: int) -> String:
	var cs := _cs()
	var info := Skills.element_info(element)
	for n in Skills.data.nodes:
		if n.branch == "gate" and Skills.element_index(str(n.params.element)) == element:
			return ("Odemkni ho ve Stromu dovedností (N): Elementální brána – %s, od úrovně %d za %d body (teď máš úroveň %d a %d volných bodů). Zdarma ho naučí i Svitek elementu z truhly." if cs
				else "Unlock it in the Skill tree (N): Elemental gate – %s, from level %d for %d points (you are level %d with %d free points). An element scroll from a chest teaches it for free.") \
				% [Skills.txt(info.name), int(n.level), int(n.cost), GameState.level, Skills.free_points()]
	return ""


static func _cs() -> bool:
	return Loc.language != "en"


## Název regionu podle čísla ve hře (1–17). Klíče Stromu Znalostí jdou ve stejném pořadí.
static func region_name(region: int) -> String:
	var key := knowledge_key(region)
	return Tutorial.txt(Knowledge.region_names.get(key, str(region)))


static func knowledge_key(region: int) -> String:
	var order: Array = Knowledge.region_order
	return str(order[region - 1]) if region >= 1 and region <= order.size() else str(region)


static func region_status(region: int) -> String:
	if GameState.region == region:
		return "here"
	for id in Quests.defs:
		if int(Quests.defs[id].get("region", 0)) == region and Quests.state(id) != "inactive":
			return "visited"
	return "unvisited"


static func language_rows() -> Array:
	var cs := _cs()
	var out: Array = []
	var language := CodeLanguage.current()
	for l in LANGUAGE:
		var region := int(l.region)
		var unlocked := GameState.language_phase >= int(l.phase)
		var where := ""
		if unlocked:
			where = ("Učí se v Regionu %d – %s." if cs else "Taught in Region %d – %s.") % [region, region_name(region)]
		else:
			where = ("Naučíš se v Regionu %d – %s" if cs else "You learn it in Region %d – %s") % [region, region_name(region)]
			if region_status(region) == "unvisited":
				where += " (ještě jsi tam nebyl)." if cs else " (you have not been there yet)."
			else:
				where += "."
			where += (" Odemkne se po porážce bosse v Regionu %d – %s." if cs else " It unlocks after you defeat the boss of Region %d – %s.") \
				% [region - 1, region_name(region - 1)]
		var what: String = l.what[0 if cs else 1]
		var example: String = l.example
		if not language.is_cpp():
			var topic: String = language.curriculum().primary[str(region)]
			var lesson := Lessons.lesson(topic)
			what = Lessons.txt(lesson.text)
			example = str(lesson.example.code).replace("{v}", str(lesson.example.start))
		out.append({"phase": int(l.phase), "region": region, "unlocked": unlocked,
			"what": what, "where": where, "example": example})
	return out


static func region_rows() -> Array:
	var out: Array = []
	for region in range(1, REGION_COUNT + 1):
		var total := 0
		var done := 0
		var open_titles: Array = []
		for id in Quests.order if not Quests.order.is_empty() else Quests.defs.keys():
			var q: Dictionary = Quests.defs[id]
			if int(q.get("region", 0)) != region:
				continue
			total += 1
			if Quests.state(id) == "done":
				done += 1
			elif Quests.state(id) in ["active", "ready"]:
				open_titles.append(Quests.title(id))
		var concepts: Array = []
		var counts := {"unknown": 0, "familiar": 0, "mastered": 0, "proven": 0}
		for c in Knowledge.concepts_of_region(knowledge_key(region)):
			var st := Knowledge.stage(c.id)
			counts[st] += 1
			concepts.append({"id": c.id, "name": Knowledge.name_of(c.id), "status": st, "main": bool(c.get("main", false))})
		var boss_id := "r%d_boss" % region
		out.append({"region": region, "name": region_name(region), "status": region_status(region),
			"act": 2 if region >= 10 else 1, "quests_done": done, "quests_total": total, "open": open_titles,
			"concepts": concepts, "concepts_total": concepts.size(), "mastered": counts.mastered + counts.proven,
			"familiar": counts.familiar, "boss": Quests.title(boss_id) if Quests.defs.has(boss_id) else "",
			"boss_done": Quests.state(boss_id) == "done",
			"boss_needs": Knowledge.boss_requires.get(boss_id, [])})
	return out


## Podrobný text záložky Postup (BBCode).
static func bbcode(only_region := 0) -> String:
	var cs := _cs()
	var ok := "#8fd16a"
	var lock := "#d9826a"
	var dim := "#a49c86"
	var gold := "#e8b23a"
	var lines: Array = []
	var phase := GameState.language_phase
	var language := CodeLanguage.current()
	var own := not language.is_cpp()
	lines.append("[font_size=30][b]%s[/b][/font_size]" % ("Co už smíš psát v kódu" if cs else "What you can write in code"))
	if own:
		lines.append("[color=%s]%s[/color]" % [dim, ("Fáze %d z 8 odemyká herní API. Příklady (%s) jsou seřazené podle regionů." if cs
			else "Phase %d of 8 unlocks game APIs. The %s examples are ordered by region.") % [phase, language.label]])
	else:
		lines.append("[color=%s]%s[/color]" % [dim, (
			"Kouzla, úkoly i předměty běží v jazyce, který jsi už poznal. Když použiješ něco zamčeného (třeba if dřív, než projdeš Les Podmínek), kód se nespustí a editor napíše, kde se to naučíš. Teď máš fázi jazyka %d z 8." if cs else
			"Spells, quests and items run in the part of the language you already know. Locked features stop the code and the editor tells you where to learn them. Language phase %d of 8.") % phase])
	for row in language_rows():
		if only_region > 0 and row.region != only_region:
			continue
		var tag := ("[color=%s][b]Odemčeno[/b][/color]" if cs else "[color=%s][b]Unlocked[/b][/color]") % ok if row.unlocked \
			else ("[color=%s][b]Zamčeno[/b][/color]" if cs else "[color=%s][b]Locked[/b][/color]") % lock
		lines.append("")
		lines.append("%s  [b]%s %d[/b] – %s" % [tag, "Fáze" if cs else "Phase", row.phase, row.what])
		lines.append("    [color=%s]%s[/color]" % [dim, row.where])
		if row.unlocked:
			lines.append("    [code]%s[/code]" % str(row.example).strip_edges().replace("[", "[lb]") if own else str(row.example).replace("\n", "  "))
	var act2_open := GameState.region >= 10 or Quests.state("r9_boss") == "done"
	if only_region == 0 or only_region >= 9:
		lines.append("")
		lines.append("%s  [b]%s[/b] – %s" % [
		(("[color=%s][b]Odemčeno[/b][/color]" if cs else "[color=%s][b]Unlocked[/b][/color]") % ok) if act2_open
			else (("[color=%s][b]Zamčeno[/b][/color]" if cs else "[color=%s][b]Locked[/b][/color]") % lock),
		"2. dějství" if cs else "Act 2",
		(("samostatné programy, algoritmy a testy, vše v jazyce %s" if cs
				else "standalone programs, algorithms and tests, all in %s") % language.label) if own
			else ("skutečný kompilátor C++ (g++ / clang / MSVC), celé C++20, více souborů, cin a main()" if cs
				else "a real C++ compiler (g++ / clang / MSVC), full C++20, multiple files, cin and main()")])
		lines.append("    [color=%s]%s[/color]" % [dim, (
		"Začíná v oblasti %s po porážce Jádra (region 9)." % region_name(10) if cs else "Starts in %s after defeating the Core (region 9)." % region_name(10))])

	lines.append("")
	lines.append("[font_size=30][b]%s[/b][/font_size]" % ("Regiony a co se v nich naučíš" if cs else "Regions and what you learn there"))
	lines.append("[color=%s]%s[/color]" % [dim, (
		"Pojem je [color=%s]procvičený[/color] po %d úlohách bez nejsilnější nápovědy a zvládnutý ★ po zkoušce z nástěnky, [color=%s]seznámen[/color] po prvním setkání, jinak [color=%s]neznámý[/color]. Pojmy označené * jsou hlavní – boss regionu je chce mít procvičené." if cs else
		"A concept is [color=%s]practised[/color] after %d tasks without the strongest hint and mastered ★ after a board exam, [color=%s]familiar[/color] after the first meeting, otherwise [color=%s]unknown[/color]. Concepts marked * are main ones – the region boss needs them.") % [ok, Knowledge.mastery_quests, gold, dim]])
	var names := {"unknown": "neznámý" if cs else "unknown", "familiar": "seznámen" if cs else "familiar", "mastered": "procvičený" if cs else "practised", "proven": "zvládnutý ★" if cs else "mastered ★"}
	var colors := {"unknown": dim, "familiar": gold, "mastered": ok, "proven": ok}
	for r in region_rows():
		if only_region > 0 and r.region != only_region:
			continue
		var state := ""
		match r.status:
			"here": state = "[color=%s]%s[/color]" % [gold, "tady jsi teď" if cs else "you are here"]
			"visited": state = "[color=%s]%s[/color]" % [ok, "navštíveno" if cs else "visited"]
			_: state = "[color=%s]%s[/color]" % [dim, "ještě jsi tu nebyl" if cs else "not visited yet"]
		lines.append("")
		lines.append("[font_size=25][b]%s %d – %s[/b][/font_size]   %s%s" % ["Region", r.region, r.name, state,
			("   [color=#a95bd1]%s[/color]" % ("2. dějství" if cs else "Act 2")) if r.act == 2 else ""])
		lines.append("    %s %d / %d   ·   %s %d · %s %d · %s %d" % [
			"Úkoly hotové:" if cs else "Tasks done:", r.quests_done, r.quests_total,
			"pojmy zvládnuté" if cs else "concepts mastered", r.mastered,
			"seznámené" if cs else "familiar", r.familiar,
			"celkem" if cs else "total", r.concepts_total])
		if r.region <= 8:
			var l: Dictionary = LANGUAGE[r.region - 1]
			lines.append("    [color=%s]%s %s[/color]" % [dim, "Nový jazyk:" if cs else "New language:", l.what[0 if cs else 1]])
		var parts: Array = []
		for c in r.concepts:
			parts.append("[color=%s]%s%s[/color] (%s)" % [colors[c.status], "* " if c.main else "", c.name, names[c.status]])
		if not parts.is_empty():
			lines.append("    %s %s" % ["Pojmy:" if cs else "Concepts:", ", ".join(parts)])
		if not r.open.is_empty():
			lines.append("    [color=%s]%s %s[/color]" % [gold, "Rozpracované:" if cs else "In progress:", ", ".join(r.open)])
		if r.boss != "":
			var needs: Array = r.boss_needs.map(func(id): return Knowledge.name_of(id))
			var boss_line := "%s %s – %s" % ["Boss:" if cs else "Boss:", r.boss,
				("[color=%s]poražen[/color]" % ok if cs else "[color=%s]defeated[/color]" % ok) if r.boss_done
				else ("[color=%s]čeká[/color]" % dim if cs else "[color=%s]waiting[/color]" % dim)]
			if not needs.is_empty() and not r.boss_done:
				boss_line += ("; chce znát: " if cs else "; needs: ") + ", ".join(needs)
			if r.region <= 7:
				boss_line += ("; porážka odemkne fázi %d (%s)" if cs else "; defeating it unlocks phase %d (%s)") \
					% [r.region + 1, str(LANGUAGE[r.region].what[0 if cs else 1]).get_slice(":", 0)]
			lines.append("    " + boss_line)
	return "\n".join(lines)
