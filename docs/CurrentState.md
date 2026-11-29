# CurrentState

**Milník:** M4 hotovo (Linux) → začíná M5 – Vertical slice: boss + hackování

## Hotovo
- M0–M3: repo, interpret (197 testů), GDExtension, 2.5D render + pohyb
- M4: kouzla hráče
  - `GameState` (autoload): fáze jazyka, hůlka, grimoár (4 sloty `SpellData` s cache kompilace)
  - `SpellEditor` (Tab, pauza): `CodePanel` – zvýraznění, čísla řádků, auto-indent, doplňování API,
    živá kompilace, vlnovka pod chybou + tooltip, „Řádky: x / limit“, uložení Ctrl+S
  - `SpellCaster` + `SpellHost` + `ActionQueue`: snímek světa → časová osa akcí → přehrání
  - `Projectile` (7 elementů), `Enemy` (idle/chase/attack, slabina ×2), HUD (HP, mana, sloty, konzole)
  - assety: nepřátelé (slime ×2, brouk, boss Strážce Typů 64×64), projektily, jiskry, štít
  - **akceptace:** kouzlo s cyklem vystřelí 5 střel a nepřítel zemře (GUT + demo `tools/m4_demo.gd`)
  - GUT: 44 testů zelených

## Neověřeno
- Windows (CI připravené, repo není na GitHubu), gamepad fyzicky
- Pixelový font zatím systémový fallback (vlastní font přijde s UI skinem)
