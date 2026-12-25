class Uzel { constructor(h, dalsi = null) { this.hodnota = h; this.dalsi = dalsi; } }
class Seznam {
  constructor(...x) { this.hlava = null; this.delka = 0; x.forEach(v => this.pridej(v)); }
  pridej(v) { const u = new Uzel(v); if (!this.hlava) this.hlava = u; else { let p = this.hlava; while (p.dalsi) p = p.dalsi; p.dalsi = u; } this.delka++; return this; }
  otoc() { let pred = null, p = this.hlava; while (p) [p.dalsi, pred, p] = [pred, p, p.dalsi]; this.hlava = pred; return this; }
  smaz(v) { let p = this.hlava, pred = null; while (p && p.hodnota !== v) [pred, p] = [p, p.dalsi]; if (!p) return false; if (pred) pred.dalsi = p.dalsi; else this.hlava = p.dalsi; this.delka--; return true; }
  *[Symbol.iterator]() { for (let p = this.hlava; p; p = p.dalsi) yield p.hodnota; }
}
const s = new Seznam(1, 2, 3, 4); console.log([...s], s.otoc().delka, [...s], s.smaz(3), s.smaz(9), [...s]); console.log(s, s.hlava);
