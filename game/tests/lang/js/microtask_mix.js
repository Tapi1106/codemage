setTimeout(() => { console.log("T1"); Promise.resolve().then(() => console.log("M z T1")); }, 0);
setTimeout(() => console.log("T2"), 0);
const p = new Promise((r, j) => { r(1); r(2); j(3); console.log("exec"); });
p.then(v => { console.log("then", v); return p; }).then(v => console.log("then2", v));
p.then(v => ({ then(r) { r("z objektu " + v); } })).then(console.log);
(async () => { try { await Promise.reject("R"); } catch (e) { console.log("chyt", e); } finally { console.log("fin"); } return "ret"; })().then(console.log);
queueMicrotask(() => { console.log("Q1"); queueMicrotask(() => console.log("Q2")); });
async function* g() { yield 1; yield Promise.resolve(2); } (async () => { for await (const x of g()) console.log("g", x); })();
Promise.all([p, 1]).then(x => console.log(x)); Promise.race([]).then(() => console.log("nikdy")); console.log("sync");
