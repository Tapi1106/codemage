class_name SpellData
extends RefCounted
## Jedno kouzlo v grimoáru: jméno, zdrojový kód a zkompilovaný program (cache).

var name := ""
var code := ""
var runtime = GameState.code_runtime()
var ok := false
var diagnostics: Array = []
var statements := 0
var analysis: Dictionary = {}     ## suchý běh: type, mult, cooldown, mana, steps, actions, error


func is_empty() -> bool:
	return code.strip_edges() == ""


func compile(flags: Dictionary, language := "cs") -> bool:
	if is_empty():
		ok = false
		diagnostics = []
		statements = 0
		return false
	var result: Dictionary = runtime.compile(code, flags, language)
	diagnostics = result.diagnostics
	statements = result.statements
	ok = result.ok and runtime.has_function("cast")
	if ok:
		analyze()
	if result.ok and not runtime.has_function("cast"):
		diagnostics.append({"line": 1, "col": 1, "length": 1, "severity": "error", "code": "missing_cast",
			"message": "chybí funkce def cast(me, world):" if GameState.coding_language == "python" else "chybí funkce void cast(Mage& me, World& world)", "hint": ""})
	return ok


func errors() -> Array:
	return diagnostics.filter(func(d): return d.severity == "error")


## Suchý běh nad „fantomovým“ nepřítelem: odhad typu, síly, cooldownu a many (DESIGN 3.1, 3.10.3).
func analyze(caster: Node3D = null) -> Dictionary:
	if caster == null and Engine.get_main_loop() is SceneTree:
		caster = (Engine.get_main_loop() as SceneTree).get_first_node_in_group("player")
	var host := SpellHost.new(caster)
	host.dry = true
	runtime.set_host(host.call_api)
	var r: Dictionary = runtime.run("cast", [1, Entities.WORLD_ID], {"max_steps": 100000, "seed": 1})
	analysis = {"ok": r.ok, "steps": r.steps, "power_was_limited": host.power_was_limited, "power_error": host.power_limit_message() if host.power_was_limited else "", "error": "" if r.ok else (r.errors[0].message if not r.errors.is_empty() else r.error_kind)}
	if r.ok:
		var stats: Dictionary = r.stats
		var t := SpellRules.classify(stats, GameState.language_phase, GameState.flags)
		var element := -1   # D-181: element první střely (ikona ve slotu HUDu)
		for action in host.actions:
			if action.type in ["shoot", "familiar_shoot"] and not action.args.is_empty():
				element = int(action.args[0])
				break
		analysis.merge({"element": element, "type": t, "stats": stats, "mult": SpellRules.multiplier(t), "actions": stats.actions,
			"cooldown": SpellRules.cooldown(t, host.timeline_length(), r.steps), "timeline": host.timeline_length(),
			"mana": SpellRules.mana_cost(host.actions, r.steps), "invalid": SpellRules.validate(t, stats)}, true)
	return analysis


## Řádek pro editor: „Typ: Rituál (cyklus, 8 iterací) | Síla ×1,6 | Cooldown 3,4 s | Mana 22 | Řádky 5/8“.
func summary(limit: int) -> String:
	if not analysis.get("ok", false):
		return ("Suchý běh: " if Loc.language == "cs" else "Dry run: ") + str(analysis.get("error", ""))
	var t: String = analysis.type
	var czech: bool = Loc.language == "cs"
	var detail := ""
	match t:
		"ritual": detail = (" (cyklus, %d iterací)" if czech else " (loop, %d iterations)") % int(analysis.stats.loop_iterations)
		"grand_ritual": detail = " (vnořené cykly)" if czech else " (nested loops)"
		"ancient": detail = (" (rekurze, hloubka %d)" if czech else " (recursion, depth %d)") % int(analysis.stats.recursion_depth)
	var mult := _number(analysis.mult, 0.01)   # násobek typu; magie je v tooltipu
	return ("Typ: %s%s  ·  Síla ×%s  ·  Cooldown %s s  ·  Mana %s  ·  Řádky %d/%d" if czech
			else "Type: %s%s  ·  Power ×%s  ·  Cooldown %s s  ·  Mana %s  ·  Lines %d/%d") % [SpellRules.type_name(t), detail, mult,
		_number(analysis.cooldown, 0.1), "—" if analysis.get("power_was_limited", false) else str(int(analysis.mana)), statements, limit]


## Číslo pro hráče: česky s desetinnou čárkou, anglicky s tečkou.
static func _number(value: float, step: float) -> String:
	var text := str(snappedf(value, step))
	return text.replace(".", ",") if Loc.language == "cs" else text
