# Jak spustit CodeMage

Stáhni balíček pro svůj systém v sekci [GitHub Releases](https://github.com/Tapi1106/codemage/releases). Oba balíčky jsou pro 64bitové procesory Intel nebo AMD (x86-64).

## Windows 11

1. Stáhni archiv `CodeMage-Windows-x86_64.zip` a ve správci souborů zvol **Extrahovat vše**.
2. V rozbalené složce spusť `CodeMage.exe`. Soubory `CodeMage.pck` a `libcpplite…dll` nech vedle něj.

## Linux

1. Stáhni archiv `CodeMage-Linux-x86_64.tar.gz` a rozbal ho ve správci souborů. V terminálu můžeš použít `tar -xzf CodeMage-Linux-x86_64.tar.gz`.
2. V rozbalené složce `CodeMage` spusť `CodeMage.x86_64`. Z terminálu použij `./CodeMage.x86_64`.

Linuxový balíček byl ověřen na Ubuntu 24.04 v režimu bez grafiky. Pro běžné hraní potřebuješ grafické prostředí a ovladače systému.

## Co potřebuješ doinstalovat

Balíček obsahuje hru, Godot i vestavěný interpret C++. Prolog a celé první dějství spustíš přímo z balíčku. Godot, Visual Studio, VS Code, Python ani Docker kvůli tomu instalovat nemusíš.

Ve druhém dějství hra překládá tvé programy skutečným kompilátorem C++20. Pokud už vhodný kompilátor máš, hra ho umí najít. Jinak ti **Brána Překladače** ukáže postup pro tvůj systém. Na Windows nabízí instalaci WinLibs a umí najít i GCC z MSYS2. Na podporovaných linuxových distribucích ukáže příkaz k instalaci GCC. Hra umí použít také již nainstalovaný Clang.
