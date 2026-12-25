const cekej = ms => new Promise(r => setTimeout(r, ms));
async function nacti(id) { await cekej(10 * id); if (id === 3) throw new RangeError("id " + id); return { id, jmeno: `mág ${id}` }; }
async function hlavni() {
  console.log(await nacti(1));
  try { await nacti(3); } catch (e) { console.log(e.name, e.message); } finally { console.log("hotovo"); }
  const vse = await Promise.all([1, 2].map(nacti));
  console.log(vse.map(x => x.jmeno));
  for (const id of [2, 1]) { const x = await nacti(id); console.log("postupně", x.id); }
  return "konec";
}
hlavni().then(console.log);
console.log(hlavni, nacti(1), typeof hlavni());
