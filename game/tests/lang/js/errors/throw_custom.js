class NeniMana extends Error { constructor(kolik) { super(`Chybí ${kolik} many`); this.name = "NeniMana"; } }
let mana = 5;
const kouzli = cena => { if (cena > mana) throw new NeniMana(cena - mana); mana -= cena; return mana; };
console.log(kouzli(3)); console.log(kouzli(9)); console.log("sem ne");
