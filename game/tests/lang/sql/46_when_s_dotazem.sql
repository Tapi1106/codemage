-- WHEN s vnořeným dotazem: ptá se znovu pro každý řádek
CREATE TABLE cleni (id INTEGER);
CREATE TABLE prichody (clen INTEGER);
CREATE TABLE hlaseni (clen INTEGER);
CREATE TABLE cizi (clen INTEGER);
INSERT INTO cleni VALUES (1), (4);
INSERT INTO prichody VALUES (9), (1), (1), (7), (4);
CREATE TRIGGER straz BEFORE INSERT ON hlaseni WHEN NOT EXISTS (SELECT 1 FROM cleni WHERE id = NEW.clen)
BEGIN
  INSERT INTO cizi VALUES (NEW.clen);
  SELECT RAISE(IGNORE);
END;
INSERT INTO hlaseni SELECT clen FROM prichody;
SELECT clen FROM hlaseni ORDER BY rowid;
SELECT clen FROM cizi ORDER BY rowid;
CREATE TRIGGER zmena AFTER UPDATE ON hlaseni WHEN NEW.clen IN (SELECT id + 1 FROM cleni) AND OLD.clen > (SELECT MIN(id) FROM cleni)
BEGIN
  INSERT INTO cizi VALUES (-NEW.clen);
END;
UPDATE hlaseni SET clen = clen + 1;
SELECT clen FROM cizi ORDER BY rowid;
