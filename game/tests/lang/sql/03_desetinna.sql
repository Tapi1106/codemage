-- Výpis desetinných čísel
SELECT 2.0, 0.1, 0.1 + 0.2, 1.0 / 3, 2.0 / 3, 100.0, 1e3, 1.5e-3;
SELECT 1e15, 1e16, 1e17, 123456789012345678.0, 0.0001, 0.00001, 1e100, -0.0, 1.0e-10;
SELECT 3.0 * 1.1, 1.1 * 1.1, 0.7 + 0.1, 0.8 - 0.1, 4.35 * 100, 1.005 * 1000;
SELECT 1e308 * 10, -1e308 * 10, 9007199254740993, 9007199254740993.0;
SELECT sqrt(2), pi(), exp(1), power(2, 10), power(2, 0.5), sqrt(-1);
SELECT round(2.5), round(-2.5), round(2.675, 2), round(1.005, 2), round(8.345, 2), round(1234.5678, -2), round(5), typeof(round(5));
SELECT 5.0 = 5, '5.0' = 5, 5.0 || '', 5 || '', 5.50 || 'x';
SELECT cast(3.99 AS INTEGER), cast(-3.99 AS INTEGER), cast('3.99abc' AS REAL), cast('abc' AS REAL), cast(1e30 AS INTEGER);
SELECT 12345.678, 0.5, .5, 5., 1234567.0, 12345678901234.5, 0.30000000000000004;
