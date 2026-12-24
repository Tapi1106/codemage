-- LIKE, GLOB a zástupné znaky
SELECT 'Drak' LIKE 'drak', 'Drak' LIKE 'D%', 'Drak' LIKE '%a%', 'Drak' LIKE '_rak', 'Drak' LIKE '__', 'Drak' LIKE '', '' LIKE '%', 'Drak' LIKE 'D_a%k';
SELECT 'Ž' LIKE 'ž', 'ž' LIKE 'ž', 'ÁB' LIKE 'Áb', 'a%b' LIKE 'a\%b' ESCAPE '\', 'axb' LIKE 'a\%b' ESCAPE '\', 'a_b' LIKE 'a!_b' ESCAPE '!', 'a%' LIKE '%\%' ESCAPE '\';
SELECT NULL LIKE 'a', 'a' LIKE NULL, 'a' NOT LIKE 'b', NULL NOT LIKE 'a', 12 LIKE '1%', 1.5 LIKE '%.5', 'abc' LIKE 'ABC';
SELECT 'Drak' GLOB 'D*', 'Drak' GLOB 'd*', 'Drak' GLOB '?rak', 'Drak' GLOB '[A-D]*', 'Drak' GLOB '[^A-D]*', 'a*b' GLOB 'a[*]b', 'Drak' NOT GLOB '*x*', 'a-b' GLOB 'a[x-]b';
CREATE TABLE t (name TEXT);
INSERT INTO t VALUES ('ohnivá koule'), ('Ohnivý meč'), ('ledový hrot'), ('stín'), (NULL), ('100%');
SELECT name FROM t WHERE name LIKE 'oh%';
SELECT name FROM t WHERE name NOT LIKE '%o%';
SELECT name FROM t WHERE name LIKE '%!%' ESCAPE '!';
SELECT count(*) FROM t WHERE name LIKE '%';
SELECT 'aaaaaaaaaaaaaaaaaab' LIKE '%a%a%a%a%b', 'mississippi' LIKE '%iss%ppi', 'mississippi' LIKE '%issp%';
