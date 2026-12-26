extends RefCounted
## Python: vestavěný interpret python_runtime.gd.

const DATA := {
	"label": "Python", "comment": "#", "extension": "py", "element": "Element.%s", "event": "Event.%s",
	"about_cs": "Stručný a čitelný. Bez typů a středníků, bloky tvoří odsazení.",
	"about_en": "Short and readable. No types or semicolons, indentation makes the blocks.",
	"starter": "def cast(me, world):\n    me.shoot(Element.FIRE, me.facing(), 5)\n",
	"empty_spell": "def cast(me, world):\n    pass\n",
	# Interpret Pythonu počítá kroky po celých příkazech, ostatní jazyky po výrazech. Stejný cyklus tu vyjde
	# zhruba na pětinu kroků, proto se do many a cooldownu kouzla započítá čtyřikrát.
	"step_weight": 4,
	"first_topics": 23,
	"build": "def build():\n    return {\"hp\": 0, \"speed\": 0, \"magic\": 0, \"mana\": 0, \"regen\": 0}\n",
	"signatures": {"cast": "funkce def cast(me, world):", "build": "funkce def build():"},
	"hooks": {
		"armor": {"signature": "def onHit(incoming, me):", "empty": "def onHit(incoming, me):\n    pass\n",
			"sample": "def onHit(incoming, me):\n    return {\"amount\": incoming[\"amount\"] * 8 // 10}\n"},
		"helmet": {"signature": "def onSpellIncoming(spell, me):", "empty": "def onSpellIncoming(spell, me):\n    pass\n",
			"sample": "def onSpellIncoming(spell, me):\n    return {\"damage\": spell[\"damage\"] - 2}\n"},
		"gloves": {"signature": "def onCast(spell, me):", "empty": "def onCast(spell, me):\n    pass\n",
			"sample": "def onCast(spell, me):\n    return {\"damage\": spell[\"damage\"] + 1}\n"},
		"boots": {"signature": "def onDash(me):", "empty": "def onDash(me):\n    pass\n",
			"sample": "def onDash(me):\n    me.shield(3, 0.5)\n"},
		"amulet": {"signature": "def onTick(me, dt):", "empty": "def onTick(me, dt):\n    pass\n",
			"sample": "def onTick(me, dt):\n    print(me.hp())\n"},
		"ring": {"signature": "def onEvent(event, me):", "empty": "def onEvent(event, me):\n    pass\n",
			"sample": "def onEvent(event, me):\n    me.heal(2)\n"},
	},
	"parameter": "%s", "stub": "def {name}({params}):\n    return {result}\n",
	"block": ":", "blocks_end": [], "quotes": ["\"", "'"],
	"hack_target": "target = t", "hack_reflection": "target = strazce",
	"modulo": "pecet = %d %% 3", "variable_cs": "sila = 5", "variable_en": "power = 5",
	"true": "True", "false": "False",
	"build_intro_cs": "Funkce build() vrací slovník s body vlastností.",
	"build_intro_en": "The build() function returns a dictionary of stat points.",
	"smithy": "def onHit(incoming, me):\n    return {'amount': incoming['amount']}\n",
	"practice_mana": "def cast(me, world):\n    if me.mana() >= 20:\n        me.shoot(Element.FIRE, me.facing(), 5)\n",
	"practice_beacons": "def cast(me, world):\n    sila = 0\n    for i in range(1, 4):\n        sila += i\n    me.shoot(Element.FIRE, me.facing(), sila)\n",
	"api": {"Mage.shoot": "me.shoot(Element.FIRE, me.facing(), 5, 12)", "Mage.heal": "me.heal(10)", "Mage.shield": "me.shield(10, 1.0)",
		"Mage.dash": "me.dash(me.facing())", "Mage.hp": "me.hp()", "Mage.mana": "me.mana()", "Mage.pos": "me.pos()", "Mage.facing": "me.facing()",
		"World.nearestEnemy": "world.nearest_enemy()", "World.enemies": "world.enemies()", "World.distance": "world.distance(a, b)",
		"Enemy.pos": "enemy.pos()", "Enemy.hp": "enemy.hp()", "wait": "wait(0.2)", "print": "print(\"text\")", "vec2": "vec2(0, 0)"},
	"help": """def cast(me, world):
    enemy = world.nearest_enemy()
    if enemy is not None:
        direction = enemy.pos() - me.pos()
        me.shoot(Element.FIRE, direction, 5)

for enemy in world.enemies():
    print(enemy.hp())""",
	"familiar": "update(owl, world, state)",
	"snippets": [[1, "print", "print(0)"], [1, "shoot", "me.shoot(Element.FIRE, me.facing(), 5)"],
		[2, "if", "if True:\n    pass"], [3, "for", "for i in range(3):\n    pass"]],
	"keywords": ["def", "return", "pass", "if", "elif", "else", "for", "in", "while", "and", "or", "not", "is", "None",
		"True", "False", "break", "continue", "try", "except", "finally", "raise", "assert", "range", "len"],
	"types": ["Element", "Event"],
}
