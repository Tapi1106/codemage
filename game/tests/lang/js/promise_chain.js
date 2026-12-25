const cekej = (ms, v) => new Promise(r => setTimeout(() => r(v), ms));
cekej(20, 1)
  .then(x => { console.log(x); return x + 1; })
  .then(x => { console.log(x); return cekej(5, x * 10); })
  .then(x => { console.log(x); throw new Error("spadlo"); })
  .then(() => console.log("sem ne"))
  .catch(e => { console.log("chyceno:", e.message); return "ok"; })
  .finally(() => { console.log("finally"); return "ignorováno"; })
  .then(x => console.log("výsledek", x));
Promise.reject(new TypeError("t")).catch(e => console.log(e.name)).then(x => console.log(x));
Promise.reject(1).finally(() => console.log("f")).catch(e => console.log("po f", e));
