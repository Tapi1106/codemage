# CurrentState

**Milník:** M5 hotovo (automaticky ověřeno) → čeká se na playtest + vzorový screenshot, pak M6

## Hotovo
- M0–M4: repo, interpret (197 testů), GDExtension, 2.5D render, pohyb, kouzla hráče
- **Přestavba 2.5D (D-020):** perspektiva 55°/FOV 30°, zdi 3 kostky, 3D stromy/sloupy/pochodně,
  OmniLight3D, GPUParticles3D; před/po v `docs/screenshots/before_after_2_5d.png`
- M5: boss Strážce Typů (`scenes/main/boss_r1.tscn`), 3 hackovatelná kouzla v `data/boss_spells/`
  (`Celočíselný úder`, `Dělení osudu`, `Typová obnova`), `[EDIT]` řádky, Hack Points (token diff),
  zpomalení času na 5 %, limit v reálném čase, zamčené řádky, bonus za celočíselné dělení,
  „crash“ kouzla dělením nulou omráčí bosse; boss imunní vůči běžným kouzlům
- GUT: 59 testů zelených, mj. „boss jde porazit jen hackováním“

## Neověřeno
- „Hra je zábavná“ – potřebuje lidský playtest: `godot --path game res://scenes/main/boss_r1.tscn`
- Shoda vzhledu se vzorovým obrázkem uživatele (obrázek nedorazil)
- Windows (CI připravené, repo není na GitHubu), gamepad fyzicky
