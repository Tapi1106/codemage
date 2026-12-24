class Fronta { #posledni = Promise.resolve(); pridej(f) { const p = this.#posledni.then(f); this.#posledni = p.catch(() => { }); return p; } }
const q = new Fronta(), spi = ms => new Promise(r => setTimeout(r, ms));
q.pridej(async () => { await spi(30); console.log("první"); return 1; }).then(x => console.log("→", x));
q.pridej(() => { throw new Error("druhý"); }).catch(e => console.log("→", e.message));
q.pridej(() => console.log("třetí"));
async function pool(ulohy, n) { const out = []; let i = 0; await Promise.all(Array.from({ length: n }, async (_, w) => { while (i < ulohy.length) { const j = i++; out[j] = await ulohy[j](); console.log("dělník", w, "úloha", j); } })); return out; }
pool([100, 300, 100].map((ms, i) => async () => { await spi(ms); return i * i; }), 2).then(console.log);
