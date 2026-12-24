async function a() { console.log("a1"); await b(); console.log("a2"); }
async function b() { console.log("b1"); await null; console.log("b2"); }
async function c() { return Promise.resolve("c"); }
async function d() { return "d"; }
a().then(() => console.log("a hotovo"));
c().then(console.log);
d().then(console.log);
Promise.resolve().then(() => console.log("t1")).then(() => console.log("t2")).then(() => console.log("t3")).then(() => console.log("t4"));
const slib = { then(r) { console.log("then volán"); r("thenable"); } };
(async () => console.log(await slib))();
Promise.resolve(slib).then(v => console.log("res", v));
console.log("konec");
