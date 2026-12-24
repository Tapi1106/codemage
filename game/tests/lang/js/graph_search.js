const g = { A: ["B", "C"], B: ["D"], C: ["D", "E"], D: ["F"], E: ["F"], F: [] };
function bfs(od, kam) { const fronta = [[od]], byl = new Set([od]); while (fronta.length) { const cesta = fronta.shift(), v = cesta.at(-1); if (v === kam) return cesta; for (const s of g[v]) if (!byl.has(s)) { byl.add(s); fronta.push([...cesta, s]); } } return null; }
console.log(bfs("A", "F"), bfs("F", "A"));
const dfs = (v, byl = new Set()) => { if (byl.has(v)) return byl; byl.add(v); g[v].forEach(s => dfs(s, byl)); return byl; }; console.log(dfs("A"), [...dfs("C")].join(">"));
const w = { A: { B: 4, C: 1 }, C: { B: 2, D: 7 }, B: { D: 1 }, D: {} }; const d = Object.fromEntries(Object.keys(w).map(k => [k, Infinity])); d.A = 0; const q = new Set(Object.keys(w));
while (q.size) { const u = [...q].reduce((a, b) => d[a] <= d[b] ? a : b); q.delete(u); for (const [v, c] of Object.entries(w[u])) d[v] = Math.min(d[v], d[u] + c); } console.log(d);
const mapa = ["#####", "#S.E#", "#####"]; const [y, x] = mapa.map((r, i) => [i, r.indexOf("S")]).find(([, j]) => j >= 0); console.log(x, y, mapa[y][x + 1], mapa.map(r => r.replaceAll("#", "█")).join("\n"));
