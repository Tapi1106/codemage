const o = { n: 1, inner: { n: 2, get() { return this.n; } }, arrow: () => typeof this, nested() { return [1, 2].map((v) => v * this.n); } };
console.log(o.inner.get(), (0, o.inner.get).call({ n: 9 }), o.nested(), (o.inner.get)());
const { get } = o.inner; try { get(); } catch (e) { console.log(e.message); }
function who() { return this === undefined ? "undefined" : this.id; } console.log(who(), who.call({ id: 3 }), [1].map(who), [1].map(who, { id: 4 }));
const bound = who.bind({ id: 5 }); console.log(bound(), bound.call({ id: 6 }), { id: 7, bound }.bound(), { id: 8, who }.who());
class T { constructor() { this.id = 10; this.fixed = this.show.bind(this); } show() { return this?.id; } } const { show, fixed } = new T(); console.log(show(), fixed());
function make() { return { id: 1, f: () => this }; } console.log(make.call("x").f(), make().f());
console.log([3, 4].map(function (v) { return v * this.k; }, { k: 10 }), Reflectless());
function Reflectless() { return Object.keys({ a: 1 }).length; }
