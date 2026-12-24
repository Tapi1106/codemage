extends RefCounted
## JavaScript: interpret js_runtime.gd.

const DATA := {
	"label": "JavaScript", "comment": "//", "extension": "js", "element": "Element.%s", "event": "Event.%s",
	"about_cs": "Jazyk webu. Proměnné nemají pevný typ a funkce si předáváš jako hodnoty.",
	"about_en": "The language of the web. Variables have no fixed type and functions are values you pass around.",
	"starter": """function cast(me, world) {
    // Síla kouzla je proměnná – zkus ji změnit.
    let sila = 5;
    me.shoot(Element.FIRE, me.facing(), sila);
}
""",
	"empty_spell": "function cast(me, world) {\n    \n}\n",
	"build": "function build() {\n    return { hp: 0, speed: 0, magic: 0, mana: 0, regen: 0 };\n}\n",
	"signatures": {"cast": "function cast(me, world)", "build": "function build()"},
	"hooks": {
		"armor": {"signature": "function onHit(incoming, me)", "empty": "function onHit(incoming, me) {\n    return incoming;\n}\n",
			"sample": "function onHit(incoming, me) {\n    incoming.amount = Math.floor(incoming.amount * 0.8);\n    return incoming;\n}\n"},
		"helmet": {"signature": "function onSpellIncoming(spell, me)", "empty": "function onSpellIncoming(spell, me) {\n    return spell;\n}\n",
			"sample": "function onSpellIncoming(spell, me) {\n    spell.damage -= 2;\n    return spell;\n}\n"},
		"gloves": {"signature": "function onCast(spell, me)", "empty": "function onCast(spell, me) {\n    return spell;\n}\n",
			"sample": "function onCast(spell, me) {\n    spell.damage += 1;\n    return spell;\n}\n"},
		"boots": {"signature": "function onDash(me)", "empty": "function onDash(me) {\n    \n}\n",
			"sample": "function onDash(me) {\n    me.shield(3, 0.5);\n}\n"},
		"amulet": {"signature": "function onTick(me, dt)", "empty": "function onTick(me, dt) {\n    \n}\n",
			"sample": "function onTick(me, dt) {\n    print(me.hp());\n}\n"},
		"ring": {"signature": "function onEvent(event, me)", "empty": "function onEvent(event, me) {\n    \n}\n",
			"sample": "function onEvent(event, me) {\n    if (event === Event.LOW_HP) me.heal(2);\n}\n"},
	},
	"parameter": "%s", "stub": "function {name}({params}) {\n    return {result};\n}\n",
	"block": "{", "blocks_end": ["{", "}", "};", "});"], "quotes": ["\"", "'", "`"],
	"hack_target": "target: t", "hack_reflection": "target: strazce",
	"modulo": "let pecet = %d %% 3;", "variable_cs": "let sila = 5;", "variable_en": "let power = 5;",
	"true": "true", "false": "false",
	"build_intro_cs": "Funkce build() vrací objekt s body vlastností.",
	"build_intro_en": "The build() function returns an object with stat points.",
	"smithy": "function onHit(incoming, me) {\n    return { amount: incoming.amount };\n}\n",
	"practice_mana": "function cast(me, world) {\n    if (me.mana() >= 20) me.shoot(Element.FIRE, me.facing(), 5);\n}\n",
	"practice_beacons": "function cast(me, world) {\n    let sila = 0;\n    for (let i = 1; i <= 3; i++) sila += i;\n    me.shoot(Element.FIRE, me.facing(), sila);\n}\n",
	"api": {"Mage.shoot": "me.shoot(Element.FIRE, me.facing(), 5, 12);", "Mage.heal": "me.heal(10);", "Mage.shield": "me.shield(10, 1.0);",
		"Mage.dash": "me.dash(me.facing());", "Mage.hp": "me.hp()", "Mage.mana": "me.mana()", "Mage.pos": "me.pos()", "Mage.facing": "me.facing()",
		"World.nearestEnemy": "world.nearestEnemy()", "World.enemies": "world.enemies()", "World.distance": "world.distance(a, b)",
		"Enemy.pos": "enemy.pos()", "Enemy.hp": "enemy.hp()", "wait": "wait(0.2);", "print": "print(\"text\");", "vec2": "new Vec2(0, 0)"},
	"help": """function cast(me, world) {
    const enemy = world.nearestEnemy();
    if (enemy !== null) {
        const direction = enemy.pos().sub(me.pos());
        me.shoot(Element.FIRE, direction, 5);
    }
}

for (const enemy of world.enemies()) {
    print(enemy.hp());
}""",
	"familiar": "update(owl, world, state)",
	"snippets": [[1, "let", "let jmeno = 0;"], [1, "shoot", "me.shoot(Element.FIRE, me.facing(), 5);"], [1, "return", "return 0;"],
		[1, "print", "print(\"text\");"], [2, "if", "if (podminka) {\n    \n}"], [2, "if/else", "if (podminka) {\n    \n} else {\n    \n}"],
		[3, "for", "for (let i = 0; i < 3; i++) {\n    \n}"], [3, "while", "while (podminka) {\n    \n}"],
		[4, "function", "function jmeno(x) {\n    return x;\n}"], [5, "for of", "for (const prvek of pole) {\n    \n}"],
		[6, "=>", "const jmeno = (x) => x * 2;"]],
	"keywords": ["let", "const", "function", "return", "if", "else", "for", "of", "in", "while", "do", "switch", "case", "default",
		"break", "continue", "new", "class", "extends", "super", "this", "static", "get", "set", "typeof", "instanceof", "delete",
		"null", "undefined", "true", "false", "try", "catch", "finally", "throw", "async", "await", "yield"],
	"types": ["Element", "Event", "Vec2", "Math", "Map", "Set", "Object", "Array", "JSON", "Number", "String", "Error", "console", "Promise", "Date", "RegExp", "Symbol", "BigInt", "Intl"],
}
