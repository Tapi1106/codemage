extends RefCounted
## SQL: interpret sql_runtime.gd v nářečí SQLite. Kouzlo čte tabulky světa a akce vkládá do tabulky actions.

const DATA := {
	"label": "SQL", "comment": "--", "extension": "sql", "element": "'%s'", "event": "'%s'", "lower_constants": true,
	"about_cs": "Jazyk databází. Neříkáš jak, ale co chceš: vybíráš, spojuješ a měníš řádky tabulek.",
	"about_en": "The language of databases. You say what you want, not how: select, join and change table rows.",
	"starter": """-- Kouzlo vkládá akce do tabulky actions. Zkus změnit sílu (power).
INSERT INTO actions (action, element, power)
VALUES ('shoot', 'fire', 5);
""",
	"empty_spell": "INSERT INTO actions (action, element, power)\nVALUES ('shoot', 'arcane', 1);\n",
	"build": "UPDATE stats\nSET hp = 0, speed = 0, magic = 0, mana = 0, regen = 0;\n",
	"no_entry_cs": "Skript nemá žádný příkaz. Začni třeba slovem SELECT.", "no_entry_en": "The script has no statement. Start with SELECT, for example.",
	"signatures": {"cast": "INSERT INTO actions …", "build": "UPDATE stats SET …"},
	"hooks": {
		"armor": {"signature": "incoming (amount, element, critical, pierce)", "empty": "UPDATE incoming SET amount = amount;\n",
			"sample": "UPDATE incoming SET amount = amount * 8 / 10;\n"},
		"helmet": {"signature": "spell (hit, damage, element, target)", "empty": "UPDATE spell SET damage = damage;\n",
			"sample": "UPDATE spell SET damage = damage - 2;\n"},
		"gloves": {"signature": "spell (hit, damage, element, target)", "empty": "UPDATE spell SET damage = damage;\n",
			"sample": "UPDATE spell SET damage = damage + 1;\n"},
		"boots": {"signature": "me (hp, mana, …), actions", "empty": "SELECT hp FROM me;\n",
			"sample": "INSERT INTO actions (action, power, seconds) VALUES ('shield', 3, 0.5);\n"},
		"amulet": {"signature": "me (hp, mana, …), tick (dt), actions", "empty": "SELECT dt FROM tick;\n",
			"sample": "INSERT INTO actions (action, text) SELECT 'print', hp FROM me;\n"},
		"ring": {"signature": "event (name), me, actions", "empty": "SELECT name FROM event;\n",
			"sample": "INSERT INTO actions (action, power)\nSELECT 'heal', 2 FROM event WHERE name = 'low_hp';\n"},
	},
	"parameter": "%s", "stub": "SELECT {result} AS vysledek\nFROM vstup;\n",
	"block": "(", "blocks_end": [], "quotes": ["'"],
	"hack_target": "target = 'player'", "hack_reflection": "target = 'guardian'",
	"modulo": "SELECT %d %% 3 AS pecet;", "variable_cs": "5 AS sila", "variable_en": "5 AS power",
	"true": "1", "false": "0",
	"build_intro_cs": "Příkaz UPDATE nastaví body vlastností v tabulce stats. Úroveň je v tabulce player.",
	"build_intro_en": "An UPDATE statement sets stat points in the stats table. Your level is in the player table.",
	"smithy": "UPDATE incoming SET amount = amount;\n",
	"practice_mana": "INSERT INTO actions (action, element, power)\nSELECT 'shoot', 'fire', 5 FROM me WHERE mana >= 20;\n",
	"practice_beacons": "INSERT INTO actions (action, element, power)\nSELECT 'shoot', 'fire', SUM(sila)\nFROM (SELECT 1 AS sila UNION ALL SELECT 2 UNION ALL SELECT 3);\n",
	"api": {"Mage.shoot": "INSERT INTO actions (action, element, power) VALUES ('shoot', 'fire', 5);",
		"Mage.heal": "INSERT INTO actions (action, power) VALUES ('heal', 10);",
		"Mage.shield": "INSERT INTO actions (action, power, seconds) VALUES ('shield', 10, 1.0);",
		"Mage.dash": "INSERT INTO actions (action, dx, dy) SELECT 'dash', face_x, face_y FROM me;",
		"Mage.hp": "SELECT hp FROM me", "Mage.mana": "SELECT mana FROM me", "Mage.pos": "SELECT x, y FROM me",
		"World.nearestEnemy": "SELECT id FROM enemies ORDER BY distance LIMIT 1", "World.enemies": "SELECT * FROM enemies",
		"Enemy.hp": "SELECT hp FROM enemies", "wait": "INSERT INTO actions (action, seconds) VALUES ('wait', 0.2);",
		"print": "INSERT INTO actions (action, text) VALUES ('print', 'text');"},
	"help": """INSERT INTO actions (action, element, target, power)
SELECT 'shoot', 'fire', id, 5
FROM enemies ORDER BY distance LIMIT 1;

me (hp, max_hp, mana, max_mana, x, y, face_x, face_y, level)
enemies (id, hp, max_hp, x, y, distance, weakness, is_boss)
world (time)
actions (action, element, power, target, dx, dy, seconds, reach, text)

shoot, heal, shield, dash, wait, print""",
	"familiar": "CREATE TRIGGER … AFTER INSERT ON ticks",
	"snippets": [[1, "SELECT", "SELECT sloupec FROM tabulka;"], [1, "shoot", "INSERT INTO actions (action, element, power) VALUES ('shoot', 'fire', 5);"],
		[2, "WHERE", "WHERE sloupec > 0"], [2, "CASE", "CASE WHEN podminka THEN 1 ELSE 0 END"], [3, "ORDER BY", "ORDER BY sloupec LIMIT 1"],
		[4, "GROUP BY", "GROUP BY sloupec"], [5, "JOIN", "JOIN tabulka ON a.id = b.id"], [6, "WITH", "WITH docasna AS (\n    SELECT 1\n)"]],
	"keywords": ["SELECT", "FROM", "WHERE", "AND", "OR", "NOT", "IN", "BETWEEN", "LIKE", "IS", "NULL", "AS", "DISTINCT", "ORDER", "BY",
		"ASC", "DESC", "LIMIT", "OFFSET", "GROUP", "HAVING", "JOIN", "LEFT", "CROSS", "INNER", "ON", "USING", "UNION", "ALL",
		"INTERSECT", "EXCEPT", "WITH", "RECURSIVE", "CASE", "WHEN", "THEN", "ELSE", "END", "EXISTS", "INSERT", "INTO", "VALUES",
		"UPDATE", "SET", "DELETE", "CREATE", "TABLE", "VIEW", "INDEX", "TRIGGER", "AFTER", "BEGIN", "COMMIT", "ROLLBACK", "DROP",
		"PRIMARY", "KEY", "UNIQUE", "DEFAULT", "CHECK", "REFERENCES", "OVER", "PARTITION"],
	"types": ["INTEGER", "TEXT", "REAL", "COUNT", "SUM", "AVG", "MIN", "MAX", "COALESCE", "ROUND", "LENGTH", "UPPER", "LOWER",
		"SUBSTR", "ROW_NUMBER", "RANK", "me", "enemies", "world", "actions", "spell", "incoming", "stats"],
	"any_case": true,
}
