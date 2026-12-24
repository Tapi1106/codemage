vnejsi:
for (let i = 0; i < 4; i++) {
  for (let j = 0; j < 4; j++) {
    if (j === 2) continue vnejsi;
    if (i === 2) break vnejsi;
    console.log(i, j);
  }
}
blok: { console.log("dovnitř"); if (true) break blok; console.log("ne"); }
let n = 0;
smycka: while (true) { do { n++; if (n > 5) break smycka; } while (n % 3); console.log("n", n); }
hledej: for (const radek of [[1, 2], [3, 4], [5, 6]]) for (const x of radek) { if (x === 4) { console.log("nalezeno"); break hledej; } }
