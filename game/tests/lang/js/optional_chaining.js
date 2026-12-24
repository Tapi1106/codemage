const o = { a: { b: [1, { c: 5 }] }, f() { return this.a; }, n: null };
console.log(o?.a?.b?.[1]?.c, o.x?.y.z.w, o.n?.x, o.f?.().b.length, o.g?.(), o.x?.[o.y.z], o.a?.b[0]);
const none = undefined;
console.log(none?.x, none?.[0], none?.(), none?.x.y.z(), (none?.x)?.y);
console.log(o.x?.y ?? "náhradní", delete o?.zzz, o.f?.call({ a: "jiné" }));
try { o.x.y; } catch (e) { console.log(e.message); }
try { o.a.x.y; } catch (e) { console.log(e.message); }
try { (o.x?.y).z; } catch (e) { console.log(e.message); }
try { o.a?.g(); } catch (e) { console.log(e.message); }
let side = 0; none?.[side++]; none?.f(side++); console.log(side);
const people = [{ name: "A", pet: { name: "Rex" } }, { name: "B" }];
console.log(people.map((p) => p.pet?.name ?? "nic"), people.find((p) => p.name === "C")?.pet);
