async function* zdroj(n) { for (let i = 0; i < n; i++) { await null; yield i; } }
(async () => {
  for await (const x of zdroj(3)) console.log(x);
  for await (const x of [Promise.resolve("a"), "b"]) console.log(x);
  const g = zdroj(2);
  console.log(await g.next(), await g.next(), await g.next());
  try { for await (const x of [Promise.reject(new Error("zle"))]) console.log(x); } catch (e) { console.log(e.message); }
  const o = { async *[Symbol.asyncIterator]() { yield 1; yield 2; } };
  for await (const x of o) { console.log("o", x); break; }
  console.log(zdroj, zdroj(1));
})();
