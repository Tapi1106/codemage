# Místní vydávání CodeMage

Zdroj i hotová vydání jsou ve veřejném repozitáři [CodeMage](https://github.com/Tapi1106/codemage). Tag nového vydání patří k ověřenému commitu. Vydání publikuj jen se souhlasem zadavatele.

1. Připrav Godot 4.7.2 s exportními šablonami pro Windows a Linux. Připrav nativní knihovny GDExtension pro tento zdroj podle pokynů v `AGENTS.md`. Windows export používá místní šablonu a DLL. Linuxový export potřebuje knihovnu sestavenou v místním Linuxu, VM nebo WSL.
2. Na Windows spusť `python tools/install/release_local.py TAG --cmake-generator Ninja --keep-packages "$env:TEMP/codemage-verified"`. Místo `TAG` dosaď nový tag a ověř, že na GitHubu ještě neexistuje. Výstupní složka musí být nová. Vynech `--cmake-generator Ninja`, pokud máš nastavený jiný výchozí generátor CMake. Potom spusť `python tools/install/test_update.py`: projde aktualizaci z manifestu, výpadek sítě, přerušené stažení, špatný součet, výměnu spouštěče i nástroje jazyků proti místnímu serveru. Python z MSYS2 na něm padá při volání `csc.exe`, použij Python pro Windows (`py -3.12`). Při zkoušce starší verze polož instalátor do samostatné složky: balíček a `release.tsv` vedle něj mají přednost před stažením.
3. Skript spustí testy cpplite a GUT, exportuje hru, zkontroluje archivy a spustí Windows export v odděleném profilu. Před vydáním ověř aktualizaci na Windows i spuštění linuxového exportu na Linuxu. Dočasný pracovní adresář se při běžném skončení automaticky odstraní. Přepínač `--keep-packages` ponechá pouze soubory pro nahrání.
4. V GitHub Releases vytvoř návrh, připoj oba instalátory, oba archivy a `release.tsv`. Ověř SHA-256 nahraných archivů proti hodnotám v `release.tsv`, vydání zveřejni a stáhni archivy ještě jednou bez přihlášení (`curl -L`, anonymní okno). Až pak commitni stejný soubor do `tools/install/release.tsv` ve větvi `main`. Opačné pořadí by hráčům nabídlo verzi, která ještě nejde stáhnout. Po ověření nahraných souborů můžeš místní složku jen s balíčky odstranit.
5. Ověř aktualizaci přes spouštěč v oddělené testovací instalaci. Do `docs/WorkLog.md` zaznamenej tag, výsledek testů a případné přeskočené kontroly. Aktualizaci pro hráče určuje manifest v `main`.

## Filmy

Videa filmových předělů mají vlastní vydání `films-N`, hra s sebou nese jen jejich seznam (D-297). Když se filmy od minula nezměnily, nedělej nic, seznam zůstává.

1. Vyrob videa podle [CINEMATICS.md](CINEMATICS.md) (`build/films/full` a `build/films/small`).
2. Spusť `py -3.12 tools/install/build_films.py films-N SLOŽKA`. Zapíše `tools/install/films.tsv`, do složky dá soubory k nahrání a ohlásí, jestli v obou instalátorech sedí zobrazené velikosti. Nový tag vezmi vždy, už nahrané soubory neměň.
3. Vydání `films-N` zveřejni jako předběžné (`--prerelease`, jinak by ho GitHub nabízel jako nejnovější verzi hry) a ověř dřív než hru, která na něj odkazuje. Vydání `films-N` nikdy nemaž, používají ho i starší verze hry.
4. Po sestavení balíčku vyzkoušej `CodeMage/launcher` s `--get-films small` v dočasné složce.

## Instalace a aktualizace

Hráč stáhne z Releases instalátor pro svůj systém, ten si stáhne a ověří archiv hry a zachová uložené pozice. Spouštěč při startu čte manifest z veřejné větve `main`, účet ani GitHub CLI nepotřebuje. Bez sítě nebo při chybě spustí nainstalovanou verzi.

Oba archivy obsahují v `CodeMage/launcher` aktuální spouštěč a hra ho při startu vymění. Kdo má spouštěč v0.1.17 až v0.1.35 a nemá přihlášené GitHub CLI, potřebuje jednou nový instalátor do stejné složky. Zkoušku aktualizace proti vlastnímu serveru zapneš proměnnou `CODEMAGE_UPDATE_BASE`, neveřejné vydání k tomu není potřeba.

Nástroje jazyků (D-295) mají pevné adresy a součty v `ToolList` (`Installer.cs`) a `tool_list` (`CodeMage-Instalator-Linux.sh`). Před vydáním ověř, že se dají stáhnout: spusť spouštěč z rozbaleného balíčku (`CodeMage/launcher`) s `--tools java,csharp,javascript,python,sql,cpp,git` ve složce s krátkou cestou. Při povýšení verze změň i jméno složky (`java-25.0.5`), součet porovnej s údaji vydavatele a část před první pomlčkou nech, podle ní nástroj hledá `language_tools.gd`.
