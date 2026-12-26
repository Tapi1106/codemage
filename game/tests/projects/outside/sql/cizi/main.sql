-- The game puts the input lines into vstup. Blank lines are skipped and "konec" ends the input.
INSERT INTO incoming (line)
SELECT radek
FROM vstup
WHERE trim(radek) <> ''
  AND id < COALESCE((SELECT MIN(id) FROM vstup WHERE trim(radek) = 'konec'), 9223372036854775807)
ORDER BY id;

SELECT text FROM reply ORDER BY id;
