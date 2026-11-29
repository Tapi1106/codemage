# Stylová analýza vzoru: *We Steal From Old People: The Game* (Steam app 5051080)

Zdroje (jen lokální reference, **ne** assety hry): `header.jpg`, `screenshots/ss_01–10.jpg` (1920×1080),
`trailer/frame_01–10_*.jpg` (10 snímků z oficiálního traileru přes ffmpeg, HLS stream ze Steam API).
Obrázky jsou chráněné autorským právem – jsou v `.gitignore` a slouží jen k porovnání stylu.

## 1. Kamera
- **Perspektiva**, střední FOV (odhad ~40–50°), sklon cca **35–50° od vodorovné roviny**
  (v soubojích ~45°, ve „street“ záběrech traileru nižší ~30–35°; ss_02 výš, ~50°).
- Kamera je **blízko**: hráčova postava má na výšku zhruba **1/5–1/4 výšky obrazovky** (~200–260 px z 1080).
  Vidět je jen okolí několika metrů – ulice, chodník, kus budovy; obzor většinou mimo záběr.
- Silná perspektiva: vzdálené postavy jsou výrazně menší, sbíhající se čáry silnice.

## 2. Postavy
- **2D pixel-art sprity jako billboardy** ve 3D (vzpřímené, typ FIXED_Y), s **černým/tmavým obrysem**.
- Sprity mají relativně **vysoké rozlišení** (odhad 40–64 px na výšku postavy) a jsou zobrazené
  **zvětšené** – u postav blízko kamery je 1 pixel spritu ≈ **6–10 px obrazovky**; pixel tedy **není**
  svázaný s pixelem renderu, mění se s hloubkou (perspektiva).
- Pod postavami **měkký tmavý elipsový stín** (blob) + postavy vrhají i reálný stín od slunce.
- Výrazné, saturované barvy postav, čitelné siluety, karikaturní proporce (velká hlava).

## 3. Prostředí
- **Plnohodnotná 3D scéna v nativním rozlišení** – hladké hrany, antialiasing, **žádná pixelizace světa**.
- **Low-poly stylizované modely**: silnice, obrubníky, chodníky, budovy s okny, lavičky, lampy, stromy
  (kmen + zaoblená low-poly koruna), auta, ploty. Čisté geometrické tvary, mírné zkosení hran.
- Textury **minimální**: většinou plné barvy / jemné přechody; místy jemná „pixelová“ šumová textura
  (tráva v ss_01, asfalt) – drobné čtverečky, ne 16×16 dlaždice.
- Kořist = 3D kostičky (stavebnicové bloky) rozházené po zemi.

## 4. Render, barvy, světlo
- Rozlišení renderu = **nativní** (1080p). Pixelové jsou jen sprity a UI font.
- Paleta **bohatá, teplá, saturovaná** (oranžová, tyrkysová silnice, zlatá tráva), plynulé odstíny –
  žádná pevná malá paleta.
- **Cel/toon shading** s měkkými přechody (2–3 tóny), silné slunce „zlaté hodiny“, výrazné ale měkčí stíny.
- **Atmosférická mlha / opar** v dálce v barvě oblohy (oranžovo-červený nádech v ss_01, ss_07).
- Obloha téměř není vidět; pozadí = opar.
- Obrysy: 3D objekty **bez** silného outline (max. jemné tmavé hrany); sprity mají outline.

## 5. UI a efekty
- UI v nativním rozlišení: tmavě modro-fialové **zaoblené panely s tlustým obrysem**, portrét hráče
  vlevo dole s HP (červená) a staminou (modrá), schopnosti vpravo dole (kulaté ikony), měna/čas vpravo nahoře.
- Font: tučný **pixelový/monospace** pro čísla a popisky, kreslené ikony.
- Efekty: **pixelové sprity ve 3D** (bílé hvězdicové záblesky, pixelové úlomky, „+“ jiskry),
  plovoucí čísla poškození pixelovým fontem, **hladké barevné kruhy na zemi** (AoE, dosah).
- Dialogy: portrét + jméno v zeleném štítku + text v tmavém panelu.

## 6. Rozdíly oproti aktuálnímu stavu CodeMage
| Oblast | Vzor | CodeMage teď |
|---|---|---|
| Render | nativní rozlišení, hladká 3D | celé 3D v 480×270 + kvantizace na 32 barev |
| Prostředí | low-poly modely, plné barvy | kostky GridMap s texturami 16×16 (Minecraft-like) |
| Kamera | blízko, postava ≈ 1/4 výšky obrazu, ~45° | daleko, postava ≈ 1/9 výšky, 55°, FOV 30° |
| Sprity | velké (40–64 px), zvětšené ~6–10× | 32 px, 1 px spritu = 1 px renderu |
| Barvy | teplé, saturované, plynulé | pevná 32barevná paleta |
| Světlo | zlatá hodina, opar/mlha | denní bílé světlo, bez mlhy |
| Stíny | měkké blob + reálné | blob + tvrdé stíny |
| UI | zaoblené tmavé panely, pixel font, portrét | hranaté panely, systémový font |
| Efekty | pixelové sprity záblesků, čísla poškození, kruhy na zemi | 3D částice 4×4 px, bez čísel |
