-- Číselné funkce a MIN/MAX s více hodnotami
SELECT ceil(1.2), ceil(-1.2), floor(1.8), floor(-1.8), trunc(1.8), trunc(-1.8), ceil(5), typeof(ceil(5)), typeof(ceil(5.5));
SELECT mod(7, 3), mod(7.5, 2), mod(-7, 3), mod(7, 0), pow(2, 3), pow(2, -1), pow('2', 3), pow('x', 2);
SELECT ln(1), log10(1000), log2(8), ln(0), ln(-1), exp(0);
SELECT min(3, 1, 2), max(3, 1, 2), min('b', 'a'), max(1, 1.0), max(1.0, 1), min(1, 'a', NULL);
SELECT round(3.14159, 2), round(3.14159), round(-3.5), round(0.5), round(1.5), round(-0.4), round(123.456, 1), round('2.5'), round(NULL), round(2.5, NULL);
SELECT nullif(1, 1.0), nullif('a', 'A'), nullif(NULL, 1), nullif(1, NULL), ifnull(NULL, NULL), coalesce(NULL, 0, 1);
SELECT typeof(NULL), typeof(1), typeof(1.0), typeof('1'), typeof(1 = 1), typeof(1 / 2.0);
SELECT max(x, 5) FROM (SELECT 3 AS x UNION ALL SELECT 8);
SELECT max(x), max(x, 0) FROM (SELECT 3 AS x);
