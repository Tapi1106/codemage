extends RefCounted
## Java: interpret java_runtime.gd.

const DATA := {
	"label": "Java", "comment": "//", "extension": "java", "element": "Element.%s", "event": "Event.%s",
	"about_cs": "Jazyk velkých systémů. Všechno má svůj typ a program skládáš z tříd a kolekcí.",
	"about_en": "The language of large systems. Everything has a type and programs are built from classes and collections.",
	"starter": """void cast(Mage me, World world) {
    // Síla kouzla je proměnná – zkus ji změnit.
    int sila = 5;
    me.shoot(Element.FIRE, me.facing(), sila);
}
""",
	"empty_spell": "void cast(Mage me, World world) {\n    \n}\n",
	"build": "Stats build() {\n    // životy, rychlost, magie, mana, obnova\n    return new Stats(0, 0, 0, 0, 0);\n}\n",
	"signatures": {"cast": "void cast(Mage me, World world)", "build": "Stats build()"},
	"hooks": {
		"armor": {"signature": "Damage onHit(Damage incoming, Mage me)", "empty": "Damage onHit(Damage incoming, Mage me) {\n    return incoming;\n}\n",
			"sample": "Damage onHit(Damage incoming, Mage me) {\n    incoming.amount = incoming.amount * 8 / 10;\n    return incoming;\n}\n"},
		"helmet": {"signature": "Spell onSpellIncoming(Spell spell, Mage me)", "empty": "Spell onSpellIncoming(Spell spell, Mage me) {\n    return spell;\n}\n",
			"sample": "Spell onSpellIncoming(Spell spell, Mage me) {\n    spell.damage -= 2;\n    return spell;\n}\n"},
		"gloves": {"signature": "Spell onCast(Spell spell, Mage me)", "empty": "Spell onCast(Spell spell, Mage me) {\n    return spell;\n}\n",
			"sample": "Spell onCast(Spell spell, Mage me) {\n    spell.damage += 1;\n    return spell;\n}\n"},
		"boots": {"signature": "void onDash(Mage me)", "empty": "void onDash(Mage me) {\n    \n}\n",
			"sample": "void onDash(Mage me) {\n    me.shield(3, 0.5);\n}\n"},
		"amulet": {"signature": "void onTick(Mage me, double dt)", "empty": "void onTick(Mage me, double dt) {\n    \n}\n",
			"sample": "void onTick(Mage me, double dt) {\n    print(me.hp());\n}\n"},
		"ring": {"signature": "void onEvent(Event event, Mage me)", "empty": "void onEvent(Event event, Mage me) {\n    \n}\n",
			"sample": "void onEvent(Event event, Mage me) {\n    if (event == Event.LOW_HP) me.heal(2);\n}\n"},
	},
	"parameter": "int %s", "stub": "int {name}({params}) {\n    return {result};\n}\n",
	"block": "{", "blocks_end": ["{", "}", "};"], "quotes": ["\"", "'"],
	"hack_target": "target = t;", "hack_reflection": "target = strazce;",
	"modulo": "int pecet = %d %% 3;", "variable_cs": "int sila = 5;", "variable_en": "int power = 5;",
	"true": "true", "false": "false",
	"build_intro_cs": "Metoda build() vrací Stats s body vlastností.",
	"build_intro_en": "The build() method returns Stats with stat points.",
	"smithy": "Damage onHit(Damage incoming, Mage me) {\n    return incoming;\n}\n",
	"practice_mana": "void cast(Mage me, World world) {\n    if (me.mana() >= 20) me.shoot(Element.FIRE, me.facing(), 5);\n}\n",
	"practice_beacons": "void cast(Mage me, World world) {\n    int sila = 0;\n    for (int i = 1; i <= 3; i++) sila += i;\n    me.shoot(Element.FIRE, me.facing(), sila);\n}\n",
	"api": {"Mage.shoot": "me.shoot(Element.FIRE, me.facing(), 5, 12);", "Mage.heal": "me.heal(10);", "Mage.shield": "me.shield(10, 1.0);",
		"Mage.dash": "me.dash(me.facing());", "Mage.hp": "me.hp()", "Mage.mana": "me.mana()", "Mage.pos": "me.pos()", "Mage.facing": "me.facing()",
		"World.nearestEnemy": "world.nearestEnemy()", "World.enemies": "world.enemies()", "World.distance": "world.distance(a, b)",
		"Enemy.pos": "enemy.pos()", "Enemy.hp": "enemy.hp()", "wait": "wait(0.2);", "print": "print(\"text\");", "vec2": "new Vec2(0, 0)"},
	"help": """void cast(Mage me, World world) {
    Enemy enemy = world.nearestEnemy();
    if (enemy != null) {
        Vec2 direction = enemy.pos().sub(me.pos());
        me.shoot(Element.FIRE, direction, 5);
    }
}

for (Enemy enemy : world.enemies()) {
    print(enemy.hp());
}""",
	"familiar": "update(Familiar owl, World world, Map<String, Integer> state)",
	"snippets": [[1, "int", "int jmeno = 0;"], [1, "double", "double jmeno = 0.0;"], [1, "shoot", "me.shoot(Element.FIRE, me.facing(), 5);"],
		[1, "return", "return 0;"], [1, "print", "print(\"text\");"], [2, "if", "if (podminka) {\n    \n}"],
		[2, "if/else", "if (podminka) {\n    \n} else {\n    \n}"], [3, "for", "for (int i = 0; i < 3; i++) {\n    \n}"],
		[3, "while", "while (podminka) {\n    \n}"], [4, "int jmeno()", "int jmeno(int x) {\n    return x;\n}"],
		[5, "for :", "for (int prvek : pole) {\n    \n}"], [6, "->", "x -> x * 2"]],
	"keywords": ["if", "else", "for", "while", "do", "switch", "case", "default", "break", "continue", "return", "new", "class",
		"record", "interface", "enum", "public", "private", "protected", "static", "final", "abstract", "extends", "implements",
		"this", "super", "null", "true", "false", "instanceof", "try", "catch", "finally", "throw", "throws", "import", "yield"],
	"types": ["int", "long", "double", "boolean", "char", "void", "var", "String", "Integer", "Double", "Boolean", "Object", "List",
		"ArrayList", "Map", "HashMap", "Set", "HashSet", "ArrayDeque", "Optional", "StringBuilder", "Arrays", "Collections", "Math",
		"IO", "System", "Mage", "World", "Enemy", "Familiar", "Target", "Spell", "Damage", "Stats", "Vec2", "Element", "Event"],
}
