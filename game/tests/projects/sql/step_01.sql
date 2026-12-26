-- Kniha cechu
-- 1: regál po bednách
CREATE VIEW regal AS
SELECT nazev || ' (' || druh || ')' AS popis, kusy / 12 AS beden, kusy % 12 AS navic, kusy * cena AS hodnota
FROM zbozi;
