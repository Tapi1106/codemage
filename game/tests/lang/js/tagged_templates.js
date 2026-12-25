function zvyrazni(casti, ...hodnoty) { return casti.reduce((a, c, i) => a + c + (i < hodnoty.length ? `[${hodnoty[i]}]` : ""), ""); }
const j = "Ema", n = 5; console.log(zvyrazni`Ahoj ${j}, máš ${n * 2} bodů`, zvyrazni`prázdné`);
const raw = c => c.raw; console.log(raw`a\nb${1}c`, String.raw`C:\nova\${j}`, `a\tb`, `víc
řádků ${`vnořená ${j}`}`);
const html = (c, ...v) => String.raw({ raw: c }, ...v.map(x => String(x).replace(/</g, "&lt;"))); console.log(html`<p>${"<b>"}</p>`);
console.log(`${[1, 2]}`, `${{}}`, `${null} ${undefined}`, `${(() => 1)()}`, "\u{1F600}".length, [..."😀a"].length, "\x41\u0042", 'it\'s', "a\
b");
