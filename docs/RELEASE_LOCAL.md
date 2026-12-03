# Místní vydávání CodeMage

Zdroj i hotová vydání jsou v soukromém repozitáři [CodeMage](https://github.com/Tapi1106/codemage). Tag nového vydání patří k ověřenému commitu.

1. Připrav Godot 4.7.2 s exportními šablonami pro Windows a Linux. Připrav nativní knihovny GDExtension pro tento zdroj podle pokynů v `AGENTS.md`. Windows export používá místní šablonu a DLL. Linuxový export potřebuje knihovnu sestavenou v místním Linuxu, VM nebo WSL.
2. Na Windows spusť `python tools/install/release_local.py TAG --cmake-generator Ninja --keep-packages "$env:TEMP/codemage-verified"`. Místo `TAG` dosaď nový tag a ověř, že na GitHubu ještě neexistuje. Výstupní složka musí být nová. Vynech `--cmake-generator Ninja`, pokud máš nastavený jiný výchozí generátor CMake.
3. Skript spustí testy cpplite a GUT, exportuje hru, zkontroluje archivy a spustí Windows export v odděleném profilu. Před vydáním ověř aktualizaci na Windows i spuštění linuxového exportu na Linuxu. Dočasný pracovní adresář se při běžném skončení automaticky odstraní. Přepínač `--keep-packages` ponechá pouze soubory pro nahrání.
4. V soukromém GitHub Releases vytvoř návrh, připoj oba instalátory, oba archivy a `release.tsv`. Ověř SHA-256 nahraných archivů proti hodnotám v `release.tsv`, potom vydání zveřejni v rámci soukromého repozitáře. Až pak commitni stejný soubor do `tools/install/release.tsv` ve větvi `main`. Po ověření nahraných souborů můžeš místní složku jen s balíčky odstranit.
5. Ověř aktualizaci přes spouštěč v oddělené testovací instalaci. Do `docs/WorkLog.md` zaznamenej tag, výsledek testů a případné přeskočené kontroly. Aktualizaci pro hráče určuje manifest v `main`.

## Instalace a aktualizace

Pozvaný hráč může v Releases po přihlášení stáhnout instalátor, archiv pro svůj systém a `release.tsv` do stejné složky. Instalátor ověří archiv a zachová uložené pozice. Pro automatické aktualizace potřebuje GitHub CLI v PATH a jednou spustit `gh auth login` pod účtem s přístupem k repozitáři. Pokud přístup chybí, hra dál spustí již nainstalovanou verzi. Starší spouštěče používající veřejnou adresu je potřeba jednou aktualizovat novým instalátorem.
