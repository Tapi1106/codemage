for (let i = 0, j = 10; i < j; i += 3, j--) console.log(i, j);
let n = 3; while (n--) console.log("n", n);
do { n += 2; } while (n < 5); console.log(n);
for (;;) { if (++n > 8) break; if (n % 2) continue; console.log("sudé", n); }
const kind = (v) => { switch (v) { case 1: return "jedna"; case "1": return "text"; case 2: case 3: return "dva či tři"; default: return "jiné"; } };
console.log([1, "1", 2, 3, 4, NaN].map(kind));
switch (3) { case 1: console.log("1"); case 3: console.log("3"); case 4: console.log("4"); break; default: console.log("d"); }
switch (9) { default: console.log("výchozí"); case 5: console.log("propad"); break; case 6: console.log("6"); }
outerLoop(); function outerLoop() { for (let y = 0; y < 3; y++) { for (let x = 0; x < 3; x++) { if (x === 1) break; console.log(y, x); } if (y === 1) return; } }
const grade = (p) => p >= 90 ? "A" : p >= 70 ? "B" : p >= 50 ? "C" : "F";
console.log([95, 75, 55, 10].map(grade).join(""));
let s = ""; for (const c in "abc") s += c; for (const c of "abc") s += c; console.log(s);
if (0) ; else if ("") console.log("ne"); else console.log("else");
let t = 1, u = (t++, t * 2); console.log(t, u, (1, 2, 3));
let k = 5; console.log(k++ + ++k, k, k-- - --k, k, -k, +k, - -k, !k);
const primes = []; for (let i = 2; primes.length < 10; i++) if (primes.every((p) => i % p)) primes.push(i); console.log(primes);
