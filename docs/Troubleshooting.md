# Troubleshooting

## Context7 – „Monthly quota exceeded“ (2026-11-29)
Context7 MCP vrací vyčerpanou kvótu. Náhrada: číst primární zdroje přímo
(README, `doc/`, CMake soubory z tagu godot-cpp, `godot --doctool` / `--dump-extension-api`
z nainstalovaného Godotu 4.7.2 – to je nejpřesnější zdroj API pro danou verzi).

## Bez sudo – Godot instalován uživatelsky
Godot 4.7.2 stažen z oficiálního GitHub release, ověřen SHA512,
v `~/.local/opt/godot/`, symlink `~/.local/bin/godot`.
