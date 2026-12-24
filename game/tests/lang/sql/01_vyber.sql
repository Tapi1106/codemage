-- Výběr, podmínky a řazení
CREATE TABLE monsters (id INTEGER PRIMARY KEY, name TEXT NOT NULL, hp INTEGER, element TEXT);
INSERT INTO monsters (name, hp, element) VALUES ('Golem', 40, 'earth'), ('Skřet', 12, 'fire'), ('Duch', 7, NULL), ('Drak', 95, 'fire');
SELECT * FROM monsters;
SELECT name, hp * 2 AS dvojnasobek FROM monsters WHERE hp > 10 AND element = 'fire';
SELECT name FROM monsters WHERE element IS NULL OR hp BETWEEN 35 AND 45 ORDER BY name;
SELECT name FROM monsters WHERE element <> 'fire';
SELECT name FROM monsters WHERE NOT element = 'fire' ORDER BY hp DESC;
SELECT name FROM monsters WHERE element IS NOT NULL ORDER BY element, hp DESC LIMIT 2 OFFSET 1;
SELECT DISTINCT element FROM monsters ORDER BY element;
SELECT m.name || ' (' || m.hp || ')' FROM monsters AS m ORDER BY hp LIMIT 1;
select NAME from MONSTERS where ID in (1, 3, 99);
