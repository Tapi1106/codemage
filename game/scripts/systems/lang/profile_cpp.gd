extends RefCounted
## C++: původní jazyk hry. Kouzla běží v cpplite, od Regionu 10 i ve skutečném překladači.

const DATA := {
	"label": "C++", "comment": "//", "extension": "cpp", "element": "Element::%s", "event": "Event::%s", "pascal_constants": true,
	"about_cs": "Přesný a rychlý. Určuješ typy a ve druhém dějství pracuješ se skutečným překladačem.",
	"about_en": "Precise and fast. You declare types and use a real compiler in the second act.",
	"starter": """void cast(Mage& me, World& world) {
    // Síla kouzla je proměnná – zkus ji změnit.
    int sila = 5;
    me.shoot(Element::Fire, me.facing(), sila);
}
""",
	"empty_spell": "void cast(Mage& me, World& world) {\n    \n}\n",
	"signatures": {"cast": "funkce void cast(Mage& me, World& world)", "build": "funkce Stats build()"},
	"parameter": "int %s",
	"stub": "int {name}({params}) {\n    return {result};\n}\n",
	"block": "{", "blocks_end": ["{", "}", "};"], "quotes": ["\"", "'"],
	"hack_target": "s.target = t;", "hack_reflection": "s.target = strazce;",
	"modulo": "int pecet = %d %% 3;", "variable_cs": "int sila = 5;", "variable_en": "int power = 5;",
	"true": "true", "false": "false",
	"build_intro_cs": "Tlačítka + utrácejí body za úrovně. Další vlastnosti můžeš nastavit funkcí Stats build(), která smí číst level().",
	"build_intro_en": "The + buttons spend level points. You can set further stats with the Stats build() function, which may read level().",
	"practice_mana": """void cast(Mage& me, World& world) {
    if (me.mana() >= 20) me.shoot(Element::Fire, me.facing(), 5);
}
""",
	"practice_beacons": """void cast(Mage& me, World& world) {
    int sila = 0;
    for (int i = 1; i <= 3; i++) sila += i;
    me.shoot(Element::Fire, me.facing(), sila);
}
""",
	"api": {},
	"snippets": [],
	"keywords": ["if", "else", "for", "while", "do", "switch", "case", "default", "break", "continue",
		"return", "const", "auto", "struct", "class", "public", "private", "protected",
		"virtual", "override", "new", "delete", "template", "typename", "using", "namespace",
		"this", "nullptr", "true", "false", "static_cast", "enum", "static"],
	"types": ["int", "double", "float", "bool", "void", "char", "long", "short", "unsigned",
		"Mage", "World", "Enemy", "Target", "Spell", "Damage", "Vec2", "Element", "Event", "std"],
}
