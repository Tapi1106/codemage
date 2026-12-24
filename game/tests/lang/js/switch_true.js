function znamka(b) { switch (true) { case b >= 90: return 1; case b >= 75: return 2; case b >= 50: return 3; default: return 5; } }
console.log([95, 80, 50, 10].map(znamka));
function den(n) { switch (n) { case 6: case 7: return "víkend"; case "1": return "text"; default: return "všední"; case 1: return "pondělí"; } }
console.log(den(6), den(1), den(3), den("1"));
let v = ""; switch (2) { case 1: v += "1"; case 2: v += "2"; case 3: v += "3"; break; case 4: v += "4"; } console.log(v);
switch (3) { case 3: { const x = "blok"; console.log(x); } }
