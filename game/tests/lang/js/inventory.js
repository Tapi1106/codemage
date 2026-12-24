class Item { constructor(name, price, count = 1) { Object.assign(this, { name, price, count }); } get total() { return this.price * this.count; } }
class Shop { #items = new Map(); add(item) { const old = this.#items.get(item.name); if (old) old.count += item.count; else this.#items.set(item.name, item); return this; } remove(name, n) { const i = this.#items.get(name); if (!i) throw new Error(`${name} není skladem`); if (i.count < n) throw new RangeError(`chybí ${n - i.count} ks`); i.count -= n; if (!i.count) this.#items.delete(name); } get value() { return [...this.#items.values()].reduce((s, i) => s + i.total, 0); } list() { return [...this.#items.values()].map(({ name, count }) => `${name} x${count}`); } }
const shop = new Shop().add(new Item("lektvar", 12.5, 4)).add(new Item("meč", 100)).add(new Item("lektvar", 12.5));
console.log(shop.value, shop.list(), shop);
for (const [n, c] of [["lektvar", 2], ["štít", 1], ["meč", 3], ["meč", 1]]) try { shop.remove(n, c); console.log("ok", n); } catch ({ name, message }) { console.log(name, message); }
console.log(shop.list(), shop.value.toFixed(2));
const groups = [["fire", 3], ["ice", 1], ["fire", 5]].reduce((g, [k, v]) => { (g[k] ??= []).push(v); return g; }, {}); console.log(groups);
