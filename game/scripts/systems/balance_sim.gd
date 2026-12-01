class_name BalanceSim
extends RefCounted
## Simulace souboje s bossem Regionu 1 pro vzorové buildy (DESIGN 3.8: tank / běžec / mág).
## Boss sesílá kouzla v intervalu, hráč je rozbíjí (úspěšnost hack_success) → omráčení; během omráčení
## hráč sesílá referenční Reflex (3 střely), omezený manou, regenerací a cooldownem. Vrací čas do porážky.


static func kill_time(build_code: String, boss_hp := -1) -> float:
	var b := BuildSystem.evaluate(build_code, int(Balance.build.start_points))
	if not b.ok:
		return INF
	var f: Dictionary = b.final
	var cfg: Dictionary = Balance.boss
	var sim: Dictionary = cfg.simulation
	var hp := float(boss_hp if boss_hp > 0 else int(cfg.type_guardian.hp))
	var mana := float(f.max_mana)
	var dt := float(sim.dt)
	var actions := int(sim.spell_actions)
	var power := int(sim.spell_power)
	var acts: Array = []
	for i in actions:
		acts.append({"type": "shoot", "args": [1, Vector2.ONE, power]})
	var steps := 40
	var cost := SpellRules.mana_cost(acts, steps)
	var dmg: float = float(actions) * round(power * SpellRules.multiplier("reflex") * Balance.magic_scale(float(f.magic)))
	var cooldown := SpellRules.cooldown("reflex", 0.0, steps)
	var t := 0.0
	var next_cast := float(cfg.cast_interval)
	var stun := 0.0
	var cd := 0.0
	var hacks := 0.0
	while hp > 0.0 and t < float(sim.max_kill_seconds) * 2.0:
		t += dt
		mana = minf(float(f.max_mana), mana + float(f.regen) * dt)
		cd = maxf(0.0, cd - dt)
		stun = maxf(0.0, stun - dt)
		if t >= next_cast and stun <= 0.0:
			next_cast = t + float(cfg.cast_interval)
			hacks += float(sim.hack_success)
			if hacks >= 1.0:
				hacks -= 1.0
				stun = float(cfg.stun_seconds)
				# Strážce Typů: omráčí ho jen odražené kouzlo, které mu ubere svou sílu (odhad v simulaci)
				var on_reflect := bool(cfg.type_guardian.get("stun_only_on_reflect", false))
				hp -= float(sim.get("reflected_damage", 0)) if on_reflect else float(cfg.get("broken_spell_damage", 0))
		if stun > 0.0 and cd <= 0.0 and mana >= cost:
			mana -= cost
			cd = cooldown
			hp -= dmg * float(cfg.stunned_damage_multiplier)
	return t
