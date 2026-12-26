-- Every line put into incoming is handled by the trigger at the bottom of this file.
CREATE TEMP TABLE incoming (line TEXT);
CREATE TEMP TABLE current_line (line TEXT);
CREATE TEMP TABLE reply (id INTEGER PRIMARY KEY, text TEXT);

-- kinds says what each argument is: i = booking ID, n = whole number.
CREATE TEMP TABLE commands (name TEXT PRIMARY KEY, argc INTEGER, kinds TEXT);
INSERT INTO commands VALUES
    ('pridej', 3, 'inn'), ('zrus', 1, 'i'), ('najdi', 1, 'i'), ('vypis', 0, ''),
    ('volno', 2, 'nn'), ('mezery', 0, ''), ('prvni', 1, 'n'), ('nejdelsi', 0, ''),
    ('mezi', 2, 'nn'), ('kdy', 1, 'n'), ('pocet', 0, ''), ('pomoc', 0, '')
    -- BEGIN CHANGE
    , ('presun', 3, 'inn'), ('celkem', 0, '')
    -- END CHANGE
;

-- The words of the current line, numbered from 1.
CREATE TEMP VIEW words AS
WITH RECURSIVE split(position, word, rest) AS (
    SELECT 0, '', trim(replace(replace(line, char(9), ' '), char(13), ' ')) || ' '
    FROM current_line
    UNION ALL
    SELECT position + 1, substr(rest, 1, instr(rest, ' ') - 1), ltrim(substr(rest, instr(rest, ' ') + 1))
    FROM split
    WHERE rest <> ''
)
SELECT position, word FROM split WHERE position > 0;

CREATE TEMP VIEW parsed AS
SELECT (SELECT word FROM words WHERE position = 1) AS name,
       (SELECT COUNT(*) FROM words) - 1 AS argc,
       (SELECT word FROM words WHERE position = 2) AS first,
       (SELECT word FROM words WHERE position = 3) AS second,
       (SELECT word FROM words WHERE position = 4) AS third;

-- What the current command prints. Listings have one row per line.
CREATE TEMP VIEW answer AS
SELECT 0 AS position, error AS text FROM request WHERE error IS NOT NULL
UNION ALL
SELECT 0, CASE
    WHEN EXISTS (SELECT 1 FROM bookings AS b WHERE b.id = r.id) THEN 'duplicita'
    WHEN EXISTS (SELECT 1 FROM clashes) THEN 'obsazeno'
    ELSE 'ok'
END
FROM request AS r WHERE r.name = 'pridej' AND r.error IS NULL
UNION ALL
SELECT 0, CASE WHEN EXISTS (SELECT 1 FROM bookings AS b WHERE b.id = r.id) THEN 'ok' ELSE 'neznam' END
FROM request AS r WHERE r.name = 'zrus' AND r.error IS NULL
UNION ALL
SELECT 0, COALESCE(
    (SELECT b.id || ' ' || b.start_minute || ' ' || b.end_minute FROM bookings AS b WHERE b.id = r.id),
    'neznam')
FROM request AS r WHERE r.name = 'najdi' AND r.error IS NULL
UNION ALL
SELECT b.start_minute, b.id || ' ' || b.start_minute || ' ' || b.end_minute
FROM bookings AS b, request AS r WHERE r.name = 'vypis' AND r.error IS NULL
UNION ALL
SELECT c.start_minute, c.id || ' ' || c.start_minute || ' ' || c.end_minute
FROM clashes AS c, request AS r WHERE r.name = 'mezi' AND r.error IS NULL
UNION ALL
SELECT g.start_minute, g.start_minute || ' ' || g.end_minute
FROM gaps AS g, request AS r WHERE r.name = 'mezery' AND r.error IS NULL
UNION ALL
SELECT 0, 'prazdno' FROM request AS r
WHERE r.error IS NULL
  AND (r.name = 'vypis' AND NOT EXISTS (SELECT 1 FROM bookings)
    OR r.name = 'mezi' AND NOT EXISTS (SELECT 1 FROM clashes)
    OR r.name = 'mezery' AND NOT EXISTS (SELECT 1 FROM gaps))
UNION ALL
SELECT 0, CASE WHEN EXISTS (SELECT 1 FROM clashes) THEN 'ne' ELSE 'ano' END
FROM request AS r WHERE r.name = 'volno' AND r.error IS NULL
UNION ALL
SELECT 0, COALESCE(
    (SELECT g.start_minute || ' ' || (g.start_minute + r.number)
     FROM gaps AS g WHERE g.end_minute - g.start_minute >= r.number
     ORDER BY g.start_minute LIMIT 1),
    'obsazeno')
FROM request AS r WHERE r.name = 'prvni' AND r.error IS NULL
UNION ALL
SELECT 0, COALESCE(
    (SELECT start_minute || ' ' || end_minute FROM gaps
     ORDER BY end_minute - start_minute DESC, start_minute LIMIT 1),
    'obsazeno')
FROM request AS r WHERE r.name = 'nejdelsi' AND r.error IS NULL
UNION ALL
SELECT 0, COALESCE(
    (SELECT b.id FROM bookings AS b WHERE b.start_minute <= r.number AND r.number < b.end_minute),
    'volno')
FROM request AS r WHERE r.name = 'kdy' AND r.error IS NULL
UNION ALL
SELECT 0, (SELECT COUNT(*) FROM bookings)
FROM request AS r WHERE r.name = 'pocet' AND r.error IS NULL
UNION ALL
SELECT 0, (SELECT group_concat(name, ' ') FROM (SELECT name FROM commands ORDER BY name))
FROM request AS r WHERE r.name = 'pomoc' AND r.error IS NULL
-- BEGIN CHANGE
UNION ALL
SELECT 0, CASE
    WHEN NOT EXISTS (SELECT 1 FROM bookings AS b WHERE b.id = r.id) THEN 'neznam'
    WHEN EXISTS (SELECT 1 FROM clashes) THEN 'obsazeno'
    ELSE 'ok'
END
FROM request AS r WHERE r.name = 'presun' AND r.error IS NULL
UNION ALL
SELECT 0, (SELECT COALESCE(SUM(end_minute - start_minute), 0) FROM bookings)
FROM request AS r WHERE r.name = 'celkem' AND r.error IS NULL
-- END CHANGE
;

CREATE TEMP TRIGGER handle_line AFTER INSERT ON incoming
BEGIN
    DELETE FROM current_line;
    INSERT INTO current_line VALUES (NEW.line);

    DELETE FROM request;
    INSERT INTO request (name, id, start_minute, end_minute, number, error)
    SELECT p.name,
           p.first,
           CASE c.kinds WHEN 'inn' THEN CAST(p.second AS INTEGER) WHEN 'nn' THEN CAST(p.first AS INTEGER) END,
           CASE c.kinds WHEN 'inn' THEN CAST(p.third AS INTEGER) WHEN 'nn' THEN CAST(p.second AS INTEGER) END,
           CASE c.kinds WHEN 'n' THEN CAST(p.first AS INTEGER) END,
           CASE WHEN c.name IS NULL THEN 'neznamy prikaz' WHEN p.argc <> c.argc THEN 'chyba' END
    FROM parsed AS p
    LEFT JOIN commands AS c ON c.name = p.name;
    -- BEGIN CHANGE
    UPDATE request SET skip_id = id WHERE name = 'presun';
    -- END CHANGE

    -- Arguments of the wrong kind.
    UPDATE request SET error = 'chyba'
    WHERE error IS NULL AND EXISTS (
        SELECT 1
        FROM words AS w, commands AS c
        WHERE c.name = request.name AND w.position > 1
          AND (substr(c.kinds, w.position - 1, 1) = 'i' AND w.word GLOB '*[^a-zA-Z0-9]*'
            OR substr(c.kinds, w.position - 1, 1) = 'n' AND w.word GLOB '*[^0-9]*'));
    -- Times outside the day.
    UPDATE request SET error = 'chyba'
    WHERE error IS NULL AND start_minute IS NOT NULL
      AND NOT (0 <= start_minute AND start_minute < end_minute AND end_minute <= 1440);
    UPDATE request SET error = 'chyba'
    WHERE error IS NULL
      AND (name = 'prvni' AND (number = 0 OR number > 1440) OR name = 'kdy' AND number >= 1440);

    -- Answer first, from the state before the change.
    INSERT INTO reply (text) SELECT text FROM answer ORDER BY position;

    INSERT INTO bookings
    SELECT id, start_minute, end_minute FROM request
    WHERE name = 'pridej' AND (SELECT text FROM reply ORDER BY id DESC LIMIT 1) = 'ok';

    DELETE FROM bookings
    WHERE id = (SELECT id FROM request WHERE name = 'zrus' AND error IS NULL);
    -- BEGIN CHANGE

    UPDATE bookings
    SET start_minute = (SELECT start_minute FROM request),
        end_minute = (SELECT end_minute FROM request)
    WHERE id = (SELECT id FROM request WHERE name = 'presun')
      AND (SELECT text FROM reply ORDER BY id DESC LIMIT 1) = 'ok';
    -- END CHANGE
END;
