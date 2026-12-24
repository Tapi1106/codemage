-- Textové funkce
SELECT length('žluťoučký kůň'), length(''), length(NULL), length(12345), length(1.50), upper('abc žluť'), lower('ABC ŽLUŤ');
SELECT substr('kouzelník', 1, 3), substr('kouzelník', 4), substr('kouzelník', -3), substr('kouzelník', -3, 2), substr('kouzelník', 0, 3), substr('kouzelník', 3, -2), substr('abc', 10), substr('abc', 2, 0);
SELECT trim('  a b  ') || '|', ltrim('  a ') || '|', rtrim(' a  ') || '|', trim('xxaxx', 'x'), ltrim('xyxab', 'xy'), rtrim('123.00', '0'), trim('.a.b.', '.');
SELECT replace('banán', 'an', 'AN'), replace('aaa', 'aa', 'b'), replace('abc', '', 'x'), replace('abc', 'z', 'x'), replace('a.b.c', '.', '');
SELECT instr('kouzlo', 'z'), instr('kouzlo', 'x'), instr('kouzlo', ''), instr('abcabc', 'ca'), instr(12345, 34), instr(NULL, 'a');
SELECT 'It''s', 'a' || 1 || 2.5, 'a' || NULL, '1' + '2', '1' || '2', 'řádek
druhý';
SELECT char(65, 66, 382), unicode('ž'), unicode('A'), unicode(''), hex('abc'), hex(12), quote('a''b'), quote(NULL), quote(1.5), quote(7);
SELECT printf('%d %05d %5.2f %s %x %%', 42, 42, 3.14159, 'text', 255), format('%-5s|%5s|', 'ab', 'cd'), printf('%+d %c %.3s', 5, 'xyz', 'abcdef'), printf('%,d', 1234567);
SELECT concat('a', NULL, 1, 2.0), concat_ws('-', 'a', NULL, 'b', 3), concat_ws(NULL, 'a');
SELECT substr('abc', 2.7), substr('abc', '2'), upper(NULL);
SELECT typeof(length('a')), typeof(upper('a')), typeof(instr('a', 'a')), typeof('a' || 'b'), typeof(1 || 2);
