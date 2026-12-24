-- Tabulátor a konec řádku ve výstupu
SELECT 'a' || char(9) || 'b', 'c' || char(10) || 'd';
SELECT 'x' || char(1) || 'y' || char(27), length(char(1, 2, 3));
SELECT 'svislítko | v textu', 'a|b';
