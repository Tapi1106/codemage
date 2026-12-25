-- logaritmy, úhly, počty změn a dlouhé hodnoty
SELECT round(ln(10), 6), round(log(100), 6), round(log10(1000), 6), round(log2(8), 6), round(log(2, 32), 6), log(0), log(-1);
SELECT round(degrees(pi()), 6), round(radians(180), 6), round(sin(radians(30)), 6), round(cos(0), 6), round(tan(radians(45)), 6);
SELECT round(degrees(atan2(1, 1)), 6), round(degrees(asin(1)), 6), round(degrees(acos(0)), 6), round(degrees(atan(1)), 6), asin(2);
CREATE TABLE t (id INTEGER PRIMARY KEY, x INTEGER);
INSERT INTO t (x) VALUES (1), (2), (3);
SELECT changes(), last_insert_rowid();
UPDATE t SET x = 0 WHERE x > 1;
SELECT changes(), last_insert_rowid();
DELETE FROM t WHERE x = 9;
SELECT changes();
SELECT quote('it''s'), quote(NULL), quote(1.5), length(quote(quote(quote('''')))), printf('%%|%5d|%-5s|%05.1f', 7, 'ab', 2.25);
SELECT trim('xxaxbxx', 'x'), ltrim('abcab', 'ba'), rtrim('žluťž', 'ž'), trim('  a  '), trim('aaa', 'a') = '';
SELECT replace('aaa', 'a', 'bb'), instr('žluťoučký', 'ť'), length(replace(printf('%200d', 1), ' ', 'ab'));
SELECT CAST('12abc' AS INTEGER), CAST(' 7.5e1x' AS REAL), '3' + '4.0', CAST('.5' AS REAL), CAST('-' AS INTEGER), CAST('1e' AS REAL), 0x1F;
