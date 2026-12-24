const studenti = [{ jmeno: "Adam", znamky: [1, 2, 3], trida: "A" }, { jmeno: "Bára", znamky: [1, 1], trida: "B" }, { jmeno: "Cyril", znamky: [5, 4, 4, 3], trida: "A" }, { jmeno: "Dana", znamky: [], trida: "B" }];
const prumer = z => z.length ? z.reduce((a, b) => a + b) / z.length : NaN;
const s = studenti.map(({ jmeno, znamky, ...rest }) => ({ jmeno, prumer: prumer(znamky), ...rest })); console.log(s);
console.log(s.filter(x => !Number.isNaN(x.prumer)).sort((a, b) => a.prumer - b.prumer || a.jmeno.localeCompare(b.jmeno)).map((x, i) => `${i + 1}. ${x.jmeno} ${x.prumer.toFixed(1)}`).join("\n"));
const tridy = studenti.reduce((a, x) => { (a[x.trida] ||= []).push(x.jmeno); return a; }, {}); console.log(tridy);
console.log(Object.entries(tridy).flatMap(([t, j]) => j.map(x => `${t}:${x}`)), studenti.find(x => x.jmeno[0] === "C")?.znamky.at(-1), studenti.findLast(x => x.trida === "A").jmeno);
console.log(Math.max(...studenti.flatMap(x => x.znamky)), [...new Set(studenti.flatMap(x => x.znamky))].sort(), studenti.some(x => x.znamky.includes(5)), studenti.every(x => x.znamky.length));
console.log(studenti.map(x => x.jmeno.length).toSorted((a, b) => b - a), studenti.toSpliced(1, 2).length, studenti.with(0, null)[0], studenti.map(x => x.jmeno).toReversed());
