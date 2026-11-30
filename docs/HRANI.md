# Jak nainstalovat a spustit CodeMage

Všechno ke stažení je na stránce **[GitHub Releases](https://github.com/Tapi1106/codemage/releases)** (nejnovější verze je nahoře, teď `v0.1.0-playtest`). Hra je pro 64bitové počítače s procesorem Intel nebo AMD (x86-64).

**Co je potřeba:**
- **1. dějství** (prolog a regiony 1–8): jen samotná hra. C++ spouští vestavěný interpret, nic dalšího se neinstaluje.
- **2. dějství** (od Brány Překladače): navíc **kompilátor C++20** (GCC 10+, Clang 16+ nebo Visual Studio 2019 16.10+). Hra tvé programy překládá doopravdy.

Godot, Visual Studio, VS Code, Python ani Docker ke hraní **nepotřebuješ**.

---

## Windows 10 / 11

### Způsob A – instalátor (doporučeno, hra i kompilátor najednou)

1. Otevři [Releases](https://github.com/Tapi1106/codemage/releases) a u nejnovější verze rozbal **Assets**.
2. Stáhni **oba** soubory do stejné složky (třeba *Stažené soubory*):
   - `Install-CodeMage.cmd`
   - `Install-CodeMage.ps1`
3. Dvakrát klikni na `Install-CodeMage.cmd`.
   - Když Windows ukáže modré okno **„Systém Windows ochránil váš počítač“**, klikni na **Další informace → Přesto spustit** (instalátor není digitálně podepsaný).
4. Otevře se černé okno a instalátor:
   - stáhne hru (~40 MB) a kompilátor GCC z projektu WinLibs (~250 MB),
   - ověří kontrolní součty obou souborů (aby nebyly poškozené nebo podvržené),
   - zkusí přeložit malý program v C++20,
   - vytvoří zástupce **CodeMage** v nabídce Start.
   Trvá to pár minut podle rychlosti internetu. Na konci napíše **Hotovo** – okno zavřeš libovolnou klávesou.
5. Hru spouštěj z nabídky **Start → CodeMage**. Kompilátor pro 2. dějství je hotový, hra ho najde sama.

Nepotřebuješ práva správce. Vše se uloží do `%LOCALAPPDATA%\CodeMage` (např. `C:\Users\Jmeno\AppData\Local\CodeMage`).
**Odinstalace:** smaž tuto složku a zástupce *CodeMage* z nabídky Start. Uložené hry jsou v `%APPDATA%\Godot\app_userdata\CodeMage`.

### Způsob B – jen hra (ručně, bez kompilátoru)

1. Z [Releases](https://github.com/Tapi1106/codemage/releases) stáhni `CodeMage-Windows-x86_64.zip`.
2. Klikni na archiv pravým tlačítkem → **Extrahovat vše…** → **Extrahovat**.
3. V rozbalené složce `CodeMage` spusť `CodeMage.exe`. Soubory `CodeMage.pck` a `libcpplite…dll` musí zůstat vedle něj.
4. Pro 2. dějství pak doinstaluj kompilátor (viz níže) – nebo použij způsob A.

**Kompilátor na Windows ručně** (stačí jeden):
- WinLibs přes winget – v PowerShellu: `winget install BrechtSanders.WinLibs.POSIX.UCRT`
- MSYS2 (`C:\msys64`) s balíčkem `mingw-w64-ucrt-x86_64-gcc` – hra ho najde sama
- Visual Studio 2022 (i zdarma Community) se sadou **Vývoj desktopových aplikací pomocí C++**

---

## Linux

### 1. Stažení a spuštění hry

1. Z [Releases](https://github.com/Tapi1106/codemage/releases) stáhni `CodeMage-Linux-x86_64.tar.gz`.
2. Rozbal ho – ve správci souborů (pravé tlačítko → *Rozbalit sem*) nebo v terminálu:
   ```sh
   cd ~/Stažené          # nebo ~/Downloads – kam se archiv stáhl
   tar -xzf CodeMage-Linux-x86_64.tar.gz
   ```
3. Spusť hru:
   ```sh
   cd CodeMage
   ./CodeMage.x86_64
   ```
   Když systém hlásí *Permission denied*, nastav spustitelnost: `chmod +x CodeMage.x86_64`.

Potřebuješ grafické prostředí (X11 nebo Wayland) a ovladače grafiky s Vulkanem nebo OpenGL 3.3 – na běžné desktopové distribuci už jsou. Balíček byl ověřen na Ubuntu 24.04.

### 2. Kompilátor pro 2. dějství

Většina distribucí ho má v repozitáři. Do terminálu zadej příkaz pro svou distribuci:

| Distribuce | Příkaz |
|---|---|
| Ubuntu, Debian, Linux Mint, Pop!_OS | `sudo apt install g++` |
| Fedora | `sudo dnf install gcc-c++` |
| Arch, Manjaro, CachyOS, EndeavourOS | `sudo pacman -S gcc` |
| openSUSE | `sudo zypper install gcc-c++` |

Ověření: `g++ --version` musí ukázat verzi **10 nebo novější**. Hra kompilátor najde sama (umí i `clang++`); případně ho vybereš v **Nastavení → Kompilátor C++ → Hledat**. Na Linuxu hra navíc hlídá paměť sanitizerem (Kovárna Paměti, Mistrovské dílo) – s GCC z repozitáře to funguje bez dalšího nastavení.

---

## Když něco nefunguje

- **Hra se nespustí / černé okno (Windows):** aktualizuj ovladače grafiky; v rozbalené složce nesmí chybět `CodeMage.pck` ani `libcpplite…dll`.
- **Instalátor hlásí „Kontrolní součet nesouhlasí“:** stažení se pokazilo – spusť ho znovu.
- **Ve 2. dějství hra píše, že nenašla kompilátor:** nainstaluj ho podle návodu výše a v **Nastavení** klikni na **Hledat**. Na Windows po ruční instalaci restartuj hru.
- **Chyba nebo nápad:** napiš do [Issues](https://github.com/Tapi1106/codemage/issues) – pomůže, když přidáš systém, verzi hry a co jsi zrovna dělal.
