# Credits

## Kód třetích stran
| Knihovna | Licence | Použití |
|---|---|---|
| [Godot Engine](https://godotengine.org) 4.7.2 | MIT | engine |
| [godot-cpp](https://github.com/godotengine/godot-cpp) 10.0.0 | MIT | C++ bindingy GDExtension |
| [doctest](https://github.com/doctest/doctest) 2.5.3 | MIT | unit testy interpretu |
| [GUT](https://github.com/bitwes/Gut) 9.7.1 | MIT | unit testy GDScriptu (`game/addons/gut`) |

## Fonty třetích stran
Fonty přibalené k testovacímu doplňku GUT (`game/addons/gut/`), používá je jen rozhraní testů, ne hra.
Všechny jsou pod licencí [SIL Open Font License 1.1](game/addons/gut/fonts/OFL.txt).

| Font | Autor | Soubory |
|---|---|---|
| Anonymous Pro | Mark Simonson | `game/addons/gut/fonts/AnonymousPro-*.ttf` |
| Courier Prime | Alan Dague-Greene (Quote-Unquote Apps) | `game/addons/gut/fonts/CourierPrime-*.ttf` |
| Lobster Two | Pablo Impallari, Igino Marini | `game/addons/gut/fonts/LobsterTwo-*.ttf` |
| Source Code Pro | Adobe | `game/addons/gut/source_code_pro.fnt` |

## doctest
`game/data/compiler/doctest.h` – [doctest](https://github.com/doctest/doctest) 2.4.11, © 2016–2023 Viktor Kirilov,
licence MIT (text je v hlavičce souboru). Hra ho přibaluje do projektů questů Dílny Nástrojů (unit testy).

## Assety
Grafika, modely, font, zvuky a záložní hudba (`game/assets/audio/`) jsou generovány skripty v `tools/art/`
(vlastní tvorba projektu). Hudba v `game/assets/music/` se distribuuje pro CodeMage a je mimo licenci MIT projektu.

## Licence projektu
Vlastní kód, data a assety CodeMage jsou pod licencí MIT – viz [LICENSE](LICENSE). Kód a fonty třetích
stran si ponechávají své licence uvedené výše.
