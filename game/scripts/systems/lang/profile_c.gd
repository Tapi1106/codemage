extends RefCounted
## C: interpret c_runtime.gd se simulovanou pamětí.

const DATA := {
	"label": "C", "comment": "//", "extension": "c", "element": "ELEMENT_%s", "event": "EVENT_%s",
	"about_cs": "Nejblíž stroji. Paměť řídíš sám přes ukazatele a za každý bajt odpovídáš.",
	"about_en": "Closest to the machine. You manage memory through pointers and answer for every byte.",
	"starter": """void cast(Mage *me, World *world) {
    // Síla kouzla je proměnná – zkus ji změnit.
    int sila = 5;
    mage_shoot(me, ELEMENT_FIRE, mage_facing(me), sila);
}
""",
	"empty_spell": "void cast(Mage *me, World *world) {\n    \n}\n",
	"build": "Stats build(void) {\n    Stats s = {.hp = 0, .speed = 0, .magic = 0, .mana = 0, .regen = 0};\n    return s;\n}\n",
	"signatures": {"cast": "void cast(Mage *me, World *world)", "build": "Stats build(void)"},
	"hooks": {
		"armor": {"signature": "Damage on_hit(Damage incoming, Mage *me)", "empty": "Damage on_hit(Damage incoming, Mage *me) {\n    return incoming;\n}\n",
			"sample": "Damage on_hit(Damage incoming, Mage *me) {\n    incoming.amount = incoming.amount * 8 / 10;\n    return incoming;\n}\n"},
		"helmet": {"signature": "Spell on_spell_incoming(Spell spell, Mage *me)", "empty": "Spell on_spell_incoming(Spell spell, Mage *me) {\n    return spell;\n}\n",
			"sample": "Spell on_spell_incoming(Spell spell, Mage *me) {\n    spell.damage -= 2;\n    return spell;\n}\n"},
		"gloves": {"signature": "Spell on_cast(Spell spell, Mage *me)", "empty": "Spell on_cast(Spell spell, Mage *me) {\n    return spell;\n}\n",
			"sample": "Spell on_cast(Spell spell, Mage *me) {\n    spell.damage += 1;\n    return spell;\n}\n"},
		"boots": {"signature": "void on_dash(Mage *me)", "empty": "void on_dash(Mage *me) {\n    \n}\n",
			"sample": "void on_dash(Mage *me) {\n    mage_shield(me, 3, 0.5);\n}\n"},
		"amulet": {"signature": "void on_tick(Mage *me, double dt)", "empty": "void on_tick(Mage *me, double dt) {\n    \n}\n",
			"sample": "#include <stdio.h>\n\nvoid on_tick(Mage *me, double dt) {\n    printf(\"%d\\n\", mage_hp(me));\n}\n"},
		"ring": {"signature": "void on_event(Event event, Mage *me)", "empty": "void on_event(Event event, Mage *me) {\n    \n}\n",
			"sample": "void on_event(Event event, Mage *me) {\n    if (event == EVENT_LOW_HP) mage_heal(me, 2);\n}\n"},
	},
	"parameter": "int %s", "stub": "int {name}({params}) {\n    return {result};\n}\n",
	"block": "{", "blocks_end": ["{", "}", "};"], "quotes": ["\"", "'"],
	"hack_target": "s.target = t;", "hack_reflection": "s.target = strazce;",
	"modulo": "int pecet = %d %% 3;", "variable_cs": "int sila = 5;", "variable_en": "int power = 5;",
	"true": "1", "false": "0",
	"build_intro_cs": "Funkce build() vrací strukturu Stats s body vlastností.",
	"build_intro_en": "The build() function returns a Stats struct with stat points.",
	"smithy": "Damage on_hit(Damage incoming, Mage *me) {\n    return incoming;\n}\n",
	"practice_mana": "void cast(Mage *me, World *world) {\n    if (mage_mana(me) >= 20) mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 5);\n}\n",
	"practice_beacons": "void cast(Mage *me, World *world) {\n    int sila = 0;\n    for (int i = 1; i <= 3; i++) sila += i;\n    mage_shoot(me, ELEMENT_FIRE, mage_facing(me), sila);\n}\n",
	"api": {"Mage.shoot": "mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 5);", "Mage.heal": "mage_heal(me, 10);", "Mage.shield": "mage_shield(me, 10, 1.0);",
		"Mage.dash": "mage_dash(me, mage_facing(me));", "Mage.hp": "mage_hp(me)", "Mage.mana": "mage_mana(me)", "Mage.pos": "mage_pos(me)", "Mage.facing": "mage_facing(me)",
		"World.nearestEnemy": "world_nearest_enemy(world)", "World.enemies": "world_enemies(world, enemies, 8)", "World.distance": "world_distance(world, a, b)",
		"Enemy.pos": "enemy_pos(enemy)", "Enemy.hp": "enemy_hp(enemy)", "wait": "wait(0.2);", "print": "printf(\"text\\n\");", "vec2": "(Vec2){0, 0}"},
	"help": """void cast(Mage *me, World *world) {
    Enemy *enemy = world_nearest_enemy(world);
    if (enemy != NULL) {
        Vec2 direction = vec2_sub(enemy_pos(enemy), mage_pos(me));
        mage_shoot(me, ELEMENT_FIRE, direction, 5);
    }
}

Enemy *enemies[8];
int count = world_enemies(world, enemies, 8);""",
	"familiar": "update(Familiar *owl, World *world, int state[8])",
	"snippets": [[1, "int", "int jmeno = 0;"], [1, "double", "double jmeno = 0.0;"], [1, "shoot", "mage_shoot(me, ELEMENT_FIRE, mage_facing(me), 5);"],
		[1, "return", "return 0;"], [1, "printf", "printf(\"%d\\n\", cislo);"], [2, "if", "if (podminka) {\n    \n}"],
		[2, "if/else", "if (podminka) {\n    \n} else {\n    \n}"], [3, "for", "for (int i = 0; i < 3; i++) {\n    \n}"],
		[3, "while", "while (podminka) {\n    \n}"], [4, "int jmeno()", "int jmeno(int x) {\n    return x;\n}"], [6, "*", "int *ukazatel = &cislo;"]],
	"keywords": ["if", "else", "for", "while", "do", "switch", "case", "default", "break", "continue", "return", "const", "struct",
		"typedef", "enum", "static", "sizeof", "NULL", "true", "false", "goto", "include", "define"],
	"types": ["int", "long", "short", "char", "float", "double", "void", "unsigned", "signed", "bool", "size_t", "Mage", "World",
		"Enemy", "Familiar", "Target", "Spell", "Damage", "Stats", "Vec2", "Element", "Event"],
}
