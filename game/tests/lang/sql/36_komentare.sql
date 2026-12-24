/* Víceřádkový
   komentář; se středníkem */
SELECT 1; -- jedna
select 2 -- dva
  as dva
  ;;
SeLeCt 'nejde o -- komentář', 'ani /* tady */';
SELECT /* uprostřed */ 3;
SELECT "a"."x" FROM (SELECT 4 AS x) AS "a";
SELECT 'Příliš žluťoučký kůň', '😀', length('😀');
SELECT 5
