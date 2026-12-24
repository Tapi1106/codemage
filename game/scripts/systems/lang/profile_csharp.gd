extends RefCounted
## C#: interpret csharp_runtime.gd.

const DATA := {
	"label": "C#", "comment": "//", "extension": "cs", "element": "Element.%s", "event": "Event.%s", "pascal_constants": true,
	"about_cs": "Jazyk her a aplikací. Typy hlídá překladač, dotazy nad daty píšeš přes LINQ.",
	"about_en": "A language for games and apps. The compiler checks types and LINQ queries your data.",
	"starter": """void Cast(Mage me, World world)
{
    // Síla kouzla je proměnná – zkus ji změnit.
    int sila = 5;
    me.Shoot(Element.Fire, me.Facing(), sila);
}
""",
	"empty_spell": "void Cast(Mage me, World world)\n{\n    \n}\n",
	"build": "Stats Build()\n{\n    return new Stats { Hp = 0, Speed = 0, Magic = 0, Mana = 0, Regen = 0 };\n}\n",
	"signatures": {"cast": "void Cast(Mage me, World world)", "build": "Stats Build()"},
	"hooks": {
		"armor": {"signature": "Damage OnHit(Damage incoming, Mage me)", "empty": "Damage OnHit(Damage incoming, Mage me)\n{\n    return incoming;\n}\n",
			"sample": "Damage OnHit(Damage incoming, Mage me)\n{\n    incoming.Amount = incoming.Amount * 8 / 10;\n    return incoming;\n}\n"},
		"helmet": {"signature": "Spell OnSpellIncoming(Spell spell, Mage me)", "empty": "Spell OnSpellIncoming(Spell spell, Mage me)\n{\n    return spell;\n}\n",
			"sample": "Spell OnSpellIncoming(Spell spell, Mage me)\n{\n    spell.Damage -= 2;\n    return spell;\n}\n"},
		"gloves": {"signature": "Spell OnCast(Spell spell, Mage me)", "empty": "Spell OnCast(Spell spell, Mage me)\n{\n    return spell;\n}\n",
			"sample": "Spell OnCast(Spell spell, Mage me)\n{\n    spell.Damage += 1;\n    return spell;\n}\n"},
		"boots": {"signature": "void OnDash(Mage me)", "empty": "void OnDash(Mage me)\n{\n    \n}\n",
			"sample": "void OnDash(Mage me)\n{\n    me.Shield(3, 0.5);\n}\n"},
		"amulet": {"signature": "void OnTick(Mage me, double dt)", "empty": "void OnTick(Mage me, double dt)\n{\n    \n}\n",
			"sample": "void OnTick(Mage me, double dt)\n{\n    Print(me.Hp());\n}\n"},
		"ring": {"signature": "void OnEvent(Event e, Mage me)", "empty": "void OnEvent(Event e, Mage me)\n{\n    \n}\n",
			"sample": "void OnEvent(Event e, Mage me)\n{\n    if (e == Event.LowHp) me.Heal(2);\n}\n"},
	},
	"parameter": "int %s", "stub": "int {name}({params})\n{\n    return {result};\n}\n",
	"block": "{", "blocks_end": ["{", "}", "};"], "quotes": ["\"", "'"],
	"hack_target": "Target = t", "hack_reflection": "Target = strazce",
	"modulo": "int pecet = %d %% 3;", "variable_cs": "int sila = 5;", "variable_en": "int power = 5;",
	"true": "True", "false": "False",
	"build_intro_cs": "Metoda Build() vrací Stats s body vlastností.",
	"build_intro_en": "The Build() method returns Stats with stat points.",
	"smithy": "Damage OnHit(Damage incoming, Mage me)\n{\n    return incoming;\n}\n",
	"practice_mana": "void Cast(Mage me, World world)\n{\n    if (me.Mana() >= 20) me.Shoot(Element.Fire, me.Facing(), 5);\n}\n",
	"practice_beacons": "void Cast(Mage me, World world)\n{\n    int sila = 0;\n    for (int i = 1; i <= 3; i++) sila += i;\n    me.Shoot(Element.Fire, me.Facing(), sila);\n}\n",
	"api": {"Mage.shoot": "me.Shoot(Element.Fire, me.Facing(), 5, 12);", "Mage.heal": "me.Heal(10);", "Mage.shield": "me.Shield(10, 1.0);",
		"Mage.dash": "me.Dash(me.Facing());", "Mage.hp": "me.Hp()", "Mage.mana": "me.Mana()", "Mage.pos": "me.Pos()", "Mage.facing": "me.Facing()",
		"World.nearestEnemy": "world.NearestEnemy()", "World.enemies": "world.Enemies()", "World.distance": "world.Distance(a, b)",
		"Enemy.pos": "enemy.Pos()", "Enemy.hp": "enemy.Hp()", "wait": "Wait(0.2);", "print": "Print(\"text\");", "vec2": "new Vec2(0, 0)"},
	"help": """void Cast(Mage me, World world)
{
    Enemy enemy = world.NearestEnemy();
    if (enemy != null)
    {
        Vec2 direction = enemy.Pos() - me.Pos();
        me.Shoot(Element.Fire, direction, 5);
    }
}

foreach (Enemy enemy in world.Enemies())
    Print(enemy.Hp());""",
	"familiar": "Update(Familiar owl, World world, Dictionary<string, int> state)",
	"snippets": [[1, "int", "int jmeno = 0;"], [1, "double", "double jmeno = 0.0;"], [1, "Shoot", "me.Shoot(Element.Fire, me.Facing(), 5);"],
		[1, "return", "return 0;"], [1, "Print", "Print(\"text\");"], [2, "if", "if (podminka)\n{\n    \n}"],
		[2, "if/else", "if (podminka)\n{\n    \n}\nelse\n{\n    \n}"], [3, "for", "for (int i = 0; i < 3; i++)\n{\n    \n}"],
		[3, "while", "while (podminka)\n{\n    \n}"], [4, "int Jmeno()", "int Jmeno(int x)\n{\n    return x;\n}"],
		[5, "foreach", "foreach (int prvek in pole)\n{\n    \n}"], [6, "=>", "x => x * 2"]],
	"keywords": ["if", "else", "for", "foreach", "in", "while", "do", "switch", "case", "default", "break", "continue", "return",
		"new", "class", "struct", "record", "interface", "enum", "public", "private", "protected", "static", "const", "readonly",
		"virtual", "override", "abstract", "this", "base", "null", "true", "false", "get", "set", "init", "out", "ref", "is", "as",
		"try", "catch", "finally", "throw", "using", "with", "when", "where"],
	"types": ["int", "long", "double", "bool", "char", "string", "void", "var", "List", "Dictionary", "HashSet", "Queue", "Stack",
		"Mage", "World", "Enemy", "Familiar", "Target", "Spell", "Damage", "Stats", "Vec2", "Element", "Event", "Math", "Console", "Exception"],
}
