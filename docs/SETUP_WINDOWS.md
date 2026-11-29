# CodeMage na Windows 11 – instalace od nuly

Návod pro čistý Windows 11 (x64). Příkazy se píšou do **PowerShellu** (Start → „Terminal“).
Po každé instalaci přes `winget` **zavři a znovu otevři terminál**, aby se načetla nová `PATH`.

> Repozitář: `https://github.com/Tapi1106/codemage` (soukromý). Zdroj pravdy je vždy GitHub + složka `docs/`.

---

## 1. Nástroje (winget)

```powershell
winget install --id Git.Git -e
winget install --id GitHub.cli -e
winget install --id Kitware.CMake -e
winget install --id Python.Python.3.12 -e
```

### Godot 4.7.2 (přesně tuhle verzi – projekt i GDExtension jsou pro API 4.7)

Winget nemusí mít přesně 4.7.2, proto ruční stažení oficiálního buildu (stejný soubor používá CI):

```powershell
$dir = "$env:LOCALAPPDATA\Programs\Godot"
New-Item -ItemType Directory -Force $dir | Out-Null
Invoke-WebRequest https://github.com/godotengine/godot/releases/download/4.7.2-stable/Godot_v4.7.2-stable_win64.exe.zip -OutFile "$env:TEMP\godot.zip"
Expand-Archive "$env:TEMP\godot.zip" -DestinationPath $dir -Force
[Environment]::SetEnvironmentVariable("Path", [Environment]::GetEnvironmentVariable("Path", "User") + ";$dir", "User")
```

V `%LOCALAPPDATA%\Programs\Godot` jsou dva soubory:
- `Godot_v4.7.2-stable_win64.exe` – editor a hra,
- `Godot_v4.7.2-stable_win64_console.exe` – stejný program s výpisem do konzole (testy, ladění).

Ověření (v novém terminálu): `Godot_v4.7.2-stable_win64_console.exe --version` → `4.7.2.stable.official…`

### MSVC (volitelné, pro lokální kompilaci)

CI na Windows používá **MSVC**. Pro stejný kompilátor lokálně stačí Visual Studio 2022 Build Tools s workloadem C++. VS Code je editor a MSVC neobsahuje. Příkaz otevře Visual Studio Installer a stáhne kompilátor a Windows SDK:

```powershell
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

Pro samotné hraní a úpravy GDScriptu kompilátor **není potřeba** – knihovnu stáhneš z CI (krok 4).
(MinGW-w64 je doporučený kompilátor pro *hráče* ve 2. dějství – viz D-034; pro vývoj projektu používej MSVC jako CI.)

### Python balíčky (generátory assetů)

```powershell
python -m pip install -r tools\art\requirements.txt    # až po naklonování (krok 3)
```

---

## 2. Claude Code (volitelné)

Pokud používáš Codex, tento krok přeskoč. Existující instalaci Claude Code ověř příkazem `claude --version`. Pro novou instalaci použij:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Pak v novém terminálu `claude --version` a ve složce projektu `claude` (při prvním spuštění se přihlásíš).
Alternativa: `winget install --id Anthropic.ClaudeCode -e --source winget`.

---

## 3. Přihlášení k GitHubu a klon

```powershell
gh auth login            # GitHub.com → HTTPS → přihlásit přes prohlížeč
gh auth setup-git        # git bude používat přihlášení z gh
mkdir $HOME\Projekty; cd $HOME\Projekty
git clone --recurse-submodules https://github.com/Tapi1106/codemage.git
cd codemage
git config core.autocrlf false   # konce řádků řídí .gitattributes (LF), git je nemá přepisovat
```

`--recurse-submodules` stáhne `gdextension/godot-cpp` (potřeba jen pro build GDExtension).
Zapomenutý submodul: `git submodule update --init --recursive`.

---

## 4. GDExtension (interpret cpplite pro Godot)

### a) Stáhnout hotovou knihovnu z CI (rychlé, bez kompilátoru)

```powershell
powershell -ExecutionPolicy Bypass -File tools\fetch_gdextension.ps1
```

Skript najde poslední **úspěšný** běh workflow `build` na `main` a stáhne
`libcpplite.windows.template_debug.x86_64.dll` a `…template_release…dll` do `game\bin\`.
Když se od toho běhu změnily `cpplite/` nebo `gdextension/`, vypíše varování – počkej, až CI doběhne
(`gh run watch`), nebo zkompiluj sám.

### b) Zkompilovat lokálně (MSVC)

```powershell
cmake -S gdextension -B gdextension\build -DGODOTCPP_TARGET=template_debug
cmake --build gdextension\build --config Release --parallel 4 --target cpplite_gdext
```

Výsledná `.dll` se zapíše rovnou do `game\bin\`. První build godot-cpp trvá několik minut.
Testy samotného interpretu:

```powershell
cmake -S cpplite -B cpplite\build
cmake --build cpplite\build --config Release --parallel 4
ctest --test-dir cpplite\build -C Release --output-on-failure
```

---

Pokud už máš GCC z MSYS2 UCRT64 a Ninja v PATH, lokální testy interpretu můžeš spustit také takto:

```powershell
cmake -S cpplite -B cpplite/build-mingw -G Ninja -DCMAKE_CXX_COMPILER=g++ -DCMAKE_BUILD_TYPE=Release
cmake --build cpplite/build-mingw --parallel 4
ctest --test-dir cpplite/build-mingw --output-on-failure
```

## 5. Spuštění hry a testů

```powershell
# první otevření: import assetů (jednou, a po změně assetů)
Godot_v4.7.2-stable_win64_console.exe --headless --editor --path game --quit

# hra
Godot_v4.7.2-stable_win64.exe --path game

# editor
Godot_v4.7.2-stable_win64.exe --path game --editor

# všechny GUT testy (~1 min)
Godot_v4.7.2-stable_win64_console.exe --headless --path game -s res://addons/gut/gut_cmdln.gd -gexit

# jeden soubor testů
Godot_v4.7.2-stable_win64_console.exe --headless --path game -s res://addons/gut/gut_cmdln.gd -gconfig= -gtest=res://tests/test_prologue.gd -gexit
```

Uložené hry a nastavení: `%APPDATA%\Godot\app_userdata\CodeMage\` (export grimoáru v podsložce `export\`).

Generátory (volitelné – výsledky jsou v gitu, viz D-035):

```powershell
python tools\art\build_all.py           # grafika, modely, zvuk, font
python tools\data\region1_content.py    # questy, Kodex, dialogy Regionu 1
python tools\data\onboarding_content.py # prolog, tooltipy, Strom Znalostí
python tools\maps\build_maps.py         # mapy
```

---

## 6. Práce na dvou počítačích (Linux + Windows)

1. **Před prací vždy:** `git pull` (u změn v `cpplite/`/`gdextension/` pak buď počkat na CI a spustit
   `tools\fetch_gdextension.ps1`, nebo zkompilovat).
2. **Po práci vždy:** `git add -A`, `git commit`, `git push`. Nenechávej nic jen lokálně.
3. **Zdroj pravdy je `docs/` v repozitáři** (CurrentState, Decisions, WorkLog…). Obsidian vault je jen kopie
   (`python tools/sync_obsidian.py`, cílová složka jde změnit proměnnou `CODEMAGE_OBSIDIAN_DIR`) – needituj ho ručně.
4. Na jednom počítači najednou. Když git pull hlásí konflikt, vyřeš ho dřív, než začneš novou práci.
5. Zkompilované knihovny (`game/bin/*.dll`, `*.so`) a `.godot/` se do gitu nedávají – každý počítač má svoje.

---

## 7. Časté problémy

| Problém | Řešení |
|---|---|
| `winget` / `gh` / `cmake` „není rozpoznán“ | Zavři a otevři terminál (nová `PATH`). U Godotu zkontroluj krok 1 (PATH uživatele). |
| Godot: *Can't open dynamic library* / `CppLiteRuntime` neexistuje | Chybí `.dll` v `game\bin\` – krok 4. Název musí být `libcpplite.windows.template_debug.x86_64.dll`. |
| Godot hlásí chyby `class_name … not found` po pullu | Spusť import: `… --headless --editor --path game --quit`. |
| Skript hlásí `Unexpected token '}'` ve Windows PowerShellu 5.1 | Použij aktuální `tools/fetch_gdextension.ps1` z gitu. Skript je uložený jako UTF-8 s BOM, aby PowerShell 5.1 načetl české texty. |
| Skript `.ps1` nejde spustit (ExecutionPolicy) | Spouštěj přes `powershell -ExecutionPolicy Bypass -File …`, nebo jednou `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. |
| `gh run download`: *no artifact* / 404 | `gh auth status` (přihlášení), artefakty CI vyprší po 90 dnech – spusť CI znovu: `gh workflow run build`. |
| Git ukazuje změněné všechny soubory | Konce řádků: `git config core.autocrlf false`, pak `git add --renormalize .` (nemá nic změnit). |
| CMake nenajde kompilátor | Build Tools s workloadem „Desktop development with C++“ (VCTools); spouštěj z nového terminálu. |
| Godot test „visí“ | Viz `docs/Troubleshooting.md` – GUT čekání při pozastavené hře; jednotlivé soubory s `-gconfig=`. |
| Čeština v konzoli rozbitá | Windows Terminal + `chcp 65001`; skripty v `tools/` si výstup přepínají na UTF-8 samy. |
