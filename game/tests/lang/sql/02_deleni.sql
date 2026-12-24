-- Celočíselné dělení, zbytek a dělení nulou
SELECT 7 / 2, -7 / 2, 7 / -2, 7 % 3, -7 % 3, 7 % -3;
SELECT 7 / 2.0, 7.0 / 2, 7 / 0, 7 % 0, 7.5 / 0, 0 / 5;
SELECT 7.9 % 3, -7.9 % 3, 5 % 0.5, 10 / 3 * 3, 10 * 3 / 3;
SELECT 1 / 3 + 1 / 3 + 1 / 3, 1.0 / 3 + 1.0 / 3 + 1.0 / 3;
SELECT 8 * 8 / 10, 8 * (8 / 10), 8 * 8 / 10.0;
SELECT typeof(4 / 2), typeof(4 / 2.0), typeof(1 / 0), typeof('4' / 2), typeof('4.0' / 2);
SELECT '7' / 2, '7.0' / 2, 'abc' / 2, '3x' + 4, ' 12 ' * 2, '1e2' + 1, '0x10' + 1;
SELECT NULL / 2, 2 / NULL, NULL % 2, 0 / NULL;
