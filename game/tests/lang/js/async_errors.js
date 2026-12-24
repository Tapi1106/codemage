const zpozdi = (ms, f) => new Promise((ok, zle) => setTimeout(() => { try { ok(f()); } catch (e) { zle(e); } }, ms));
async function opakuj(f, kolikrat) { for (let i = 1; ; i++) { try { return await f(i); } catch (e) { console.log(`pokus ${i}: ${e.message}`); if (i === kolikrat) throw new Error("vzdávám to", { cause: e }); } } }
(async () => {
  console.log(await opakuj(i => zpozdi(5, () => { if (i < 3) throw new Error("výpadek"); return "ok po " + i; }), 5));
  try { await opakuj(async () => { throw new Error("vždy"); }, 2); } catch (e) { console.log(e.message, "←", e.cause.message); }
  const limit = (p, ms) => Promise.race([p, new Promise((_, zle) => setTimeout(() => zle(new Error("timeout")), ms))]);
  console.log(await limit(zpozdi(10, () => "stihl"), 500), await limit(zpozdi(500, () => "x"), 10).catch(e => e.message));
  const v = await Promise.allSettled([zpozdi(1, () => 1), Promise.reject("t")]); console.log(v);
})().finally(() => console.log("úplný konec"));
