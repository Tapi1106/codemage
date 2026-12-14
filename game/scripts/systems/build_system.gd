class_name BuildSystem
extends RefCounted
## Programovatelná postava (DESIGN 3.8): Stats build() rozdělí body do vlastností.
## Cena bodu do jedné vlastnosti roste (1, 2, 3, 4); součet ≤ dostupné body; žádné záporné hodnoty.

const STATS := ["hp", "speed", "magic", "mana", "regen"]


static func mana_regen_per_second(base: float) -> float:
	return base * (1.0 + float(Skills.param("arcane_flow", "regen", 0.0)))


## Cena n bodů do jedné vlastnosti podle pásem (5×1, 5×2, 5×3, pak 4).
static func point_cost(points: int) -> int:
	var total := 0
	var prev := 0
	for b in Balance.build.cost_brackets:
		var upto := int(b[0])
		var take := clampi(points - prev, 0, upto - prev)
		total += take * int(b[1])
		prev = upto
		if points <= upto:
			break
	return total


## Výsledné vlastnosti z bodů (se stropy).
static func final_stats(points: Dictionary) -> Dictionary:
	var s: Dictionary = Balance.build.stats
	var out := {}
	for k in STATS:
		var v := float(s[k].base) + float(s[k].per_point) * float(points.get(k, 0))
		out[k] = minf(v, float(s[k].cap))
	return {"max_hp": int(out.hp), "speed": out.speed, "magic": out.magic, "max_mana": int(out.mana), "regen": out.regen}


## Spustí build() a ověří ho. Vrací {ok, points, cost, available, errors[], final}.
static func evaluate(code: String, available := -1) -> Dictionary:
	if available < 0:
		available = GameState.build_points()
	var out := {"ok": false, "points": {}, "cost": 0, "available": available, "errors": [], "final": {}}
	var rt = GameState.code_runtime()
	var c: Dictionary = rt.compile(code, {"phase": GameState.language_phase, "api": ["level"]}, GameState.language)
	if not c.ok:
		for d in c.diagnostics:
			if d.severity == "error":
				out.errors.append("řádek %d: %s" % [d.line, d.message])
		return out
	if not rt.has_function("build"):
		out.errors.append("chybí funkce def build():" if GameState.coding_language == "python" else "chybí funkce Stats build()")
		return out
	rt.set_host(func(fn, _a): return GameState.level if fn == "level" else null)
	var r: Dictionary = rt.run("build", [], {"max_steps": int(Balance.build.max_steps)})
	if not r.ok:
		out.errors.append(r.errors[0].message if not r.errors.is_empty() else r.error_kind)
		return out
	if not r.return_value is Dictionary:
		out.errors.append("build() musí vrátit slovník s celými počty bodů.")
		return out
	var pts: Dictionary = r.return_value
	var cost := 0
	for k in STATS:
		if not pts.get(k, 0) is int:
			out.errors.append("%s musí být celé číslo." % k)
			return out
		var v := int(pts.get(k, 0))
		if v < 0:
			out.errors.append("%s nesmí být záporné (%d)" % [k, v])
		out.points[k] = v
		cost += point_cost(maxi(v, 0))
	out.cost = cost
	if cost > available:
		var miss := cost - available
		out.errors.append("chybí %d %s: build stojí %d, máš %d" % [miss, "bod" if miss == 1 else ("body" if miss < 5 else "bodů"), cost, available])
	var total_points: Dictionary = out.points.duplicate()
	for stat in STATS:
		total_points[stat] += int(GameState.level_stat_points.get(stat, 0))
	out.final = final_stats(total_points)
	out.ok = out.errors.is_empty()
	return out


## Přidá jeden bod ze získaných úrovní k uloženému buildu.
static func spend_level_point(stat: String) -> bool:
	if not stat in STATS or GameState.unspent_level_stat_points() == 0:
		return false
	var previous := int(GameState.level_stat_points.get(stat, 0))
	var before := evaluate(GameState.build_code)
	if not before.ok:
		return false
	GameState.level_stat_points[stat] = previous + 1
	var after := evaluate(GameState.build_code)
	if before.final == after.final:
		GameState.level_stat_points[stat] = previous
		return false
	apply(after)
	GameState.autosave()
	return true


## Použije build na stav hráče (a na živou postavu, pokud existuje).
static func apply(result: Dictionary) -> void:
	GameState.player_stats = result.final
	if Engine.get_main_loop() is SceneTree:
		var p := (Engine.get_main_loop() as SceneTree).get_first_node_in_group("player")
		if p and p.has_method("apply_stats"):
			p.apply_stats(result.final)


## Základní vlastnosti bez bodů (hp 100, mana 100, magie 0) – pro testy starších systémů.
static func apply_neutral() -> void:
	apply({"final": final_stats({})})
	if Engine.get_main_loop() is SceneTree:
		var p := (Engine.get_main_loop() as SceneTree).get_first_node_in_group("player")
		if p:
			p.hp = p.max_hp
			p.mana = p.max_mana


static func apply_saved() -> void:
	var r := evaluate(GameState.build_code)
	if not r.ok:
		r = evaluate(GameState.PYTHON_BUILD if GameState.coding_language == "python" else str(Balance.build.default_code))
	apply(r)
