-- CAST a převody
SELECT cast('12abc' AS INTEGER), cast('abc' AS INTEGER), cast('' AS INTEGER), cast(' 42 ' AS INTEGER), cast('-7.9' AS INTEGER), cast('1e3' AS INTEGER), cast('0x1F' AS INTEGER);
SELECT cast(7 AS REAL), cast('1e3' AS REAL), cast('.5' AS REAL), cast('5.' AS REAL), cast('-' AS REAL), cast(NULL AS INTEGER);
SELECT cast(7 AS TEXT), cast(7.0 AS TEXT), cast(1e20 AS TEXT), typeof(cast(7 AS TEXT)), cast(TRUE AS TEXT);
SELECT cast('5.0' AS NUMERIC), cast('5.5' AS NUMERIC), cast('abc' AS NUMERIC), typeof(cast('5.0' AS NUMERIC)), cast(5.0 AS NUMERIC), cast('1e2' AS NUMERIC);
SELECT typeof(cast('3' AS DECIMAL(5, 2))), typeof(cast(3 AS VARCHAR(10))), typeof(cast('3' AS FLOAT)), typeof(cast(3.7 AS INT));
SELECT cast('9223372036854775807' AS INTEGER), cast('9223372036854775808' AS INTEGER), cast('-9223372036854775809' AS INTEGER), cast(9.3e18 AS INTEGER);
SELECT '5' + 0, '5.5' + 0, '5abc' + 0, 'abc' + 0, '' + 0, '1e2' + 0, '+5' + 0, '- 5' + 0, '5 5' + 0;
SELECT -'5', -'abc', - '5.5', +'5', typeof(+'5'), typeof(-'5');
SELECT 1 = '1', 1 || '' = '1', cast('1' AS INTEGER) = '1', '01' = 1, cast('01' AS INTEGER) = 1;
