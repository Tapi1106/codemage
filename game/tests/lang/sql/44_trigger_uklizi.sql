-- Trigger, který nechá jen tři nejlepší výsledky, a trigger s vnořeným dotazem
CREATE TABLE best (name TEXT, points INTEGER);
CREATE TRIGGER keep AFTER INSERT ON best BEGIN DELETE FROM best WHERE rowid NOT IN (SELECT rowid FROM best ORDER BY points DESC, rowid LIMIT 3); END;
INSERT INTO best VALUES ('a', 10), ('b', 50), ('c', 20), ('d', 5), ('e', 30), ('f', 20);
SELECT * FROM best ORDER BY points DESC;
CREATE TABLE wallet (id INTEGER PRIMARY KEY, gold INTEGER);
CREATE TABLE history (wallet_id INTEGER, old INTEGER, new INTEGER);
CREATE TRIGGER track AFTER UPDATE ON wallet WHEN OLD.gold IS NOT NEW.gold BEGIN INSERT INTO history VALUES (OLD.id, OLD.gold, NEW.gold); DELETE FROM history WHERE (SELECT count(*) FROM history) > 4 AND rowid = (SELECT min(rowid) FROM history); END;
INSERT INTO wallet VALUES (1, 5), (2, 8);
UPDATE wallet SET gold = gold + 1;
UPDATE wallet SET gold = 9;
UPDATE wallet SET gold = gold * 2 WHERE id = 1;
UPDATE wallet SET gold = 0;
SELECT * FROM history;
