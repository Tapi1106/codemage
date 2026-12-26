function cena(kusy, zaKus) {
    return kusy * zaKus + 3;
}

function konecnaCena(kusy, zaKus) {
    if (kusy <= 0) return 0;
    const castka = cena(kusy, zaKus);
    if (castka >= 500) return Math.floor(castka * 80 / 100);
    if (castka >= 100) return Math.floor(castka * 90 / 100);
    return castka;
}

function vydrzi(zasoba, spotreba, dodavka) {
    let dny = 0;
    while (dny < 365 && zasoba + dodavka >= spotreba) {
        zasoba += dodavka - spotreba;
        dny++;
    }
    return dny;
}

class Chyba extends Error {}

class Sklad {
    constructor() {
        this.zbozi = [];
        this.prodeje = [];
    }

    kopie() {
        const novy = new Sklad();
        novy.zbozi = this.zbozi.map(z => ({ ...z }));
        novy.prodeje = [...this.prodeje];
        return novy;
    }

    najdi(nazev) {
        const nalezene = this.zbozi.find(z => z.nazev === nazev);
        if (!nalezene) throw new Chyba(`Neznam: ${nazev}`);
        return nalezene;
    }

    pridej(nazev, kusy, zaKus) {
        let zbozi = this.zbozi.find(z => z.nazev === nazev);
        if (zbozi) {
            zbozi.kusy += kusy;
            zbozi.zaKus = zaKus;
        } else {
            zbozi = { nazev, kusy, zaKus, minimum: 0 };
            this.zbozi.push(zbozi);
        }
        return zbozi;
    }

    vydej(nazev, kusy) {
        const zbozi = this.najdi(nazev);
        if (zbozi.kusy < kusy) throw new Chyba(`Nedostatek: ${nazev}, zbyva ${zbozi.kusy} ks`);
        zbozi.kusy -= kusy;
        return zbozi;
    }

    utrata(zakaznik) {
        return this.prodeje.filter(p => p.zakaznik === zakaznik).reduce((soucet, p) => soucet + p.castka, 0);
    }
}

function popis(zbozi) {
    return `${zbozi.nazev}: ${zbozi.kusy} ks po ${zbozi.zaKus}`;
}

function podleAbecedy(a, b) {
    return a < b ? -1 : a > b ? 1 : 0;
}

function rozdel(radek) {
    const slova = [];
    let slovo = "";
    let vUvozovkach = false;
    let rozepsane = false;
    for (const znak of radek) {
        if (znak === '"') {
            vUvozovkach = !vUvozovkach;
            rozepsane = true;
        } else if (znak === " " && !vUvozovkach) {
            if (rozepsane) slova.push(slovo);
            slovo = "";
            rozepsane = false;
        } else {
            slovo += znak;
            rozepsane = true;
        }
    }
    if (vUvozovkach) throw new Chyba("Chyba: chybi uvozovka");
    if (rozepsane) slova.push(slovo);
    return slova;
}

function kladna(...texty) {
    const cisla = texty.map(text => {
        if (!/^-?[0-9]+$/.test(text)) throw new Chyba(`Chyba: ${text} neni cislo`);
        return Number(text);
    });
    if (cisla.some(c => c <= 0)) throw new Chyba("Chyba: cislo musi byt kladne");
    return cisla;
}

function nejvic(prodeje) {
    const kusy = new Map();
    for (const p of prodeje) kusy.set(p.nazev, (kusy.get(p.nazev) ?? 0) + p.kusy);
    return [...kusy].sort((a, b) => b[1] - a[1] || podleAbecedy(a[0], b[0]));
}

let sklad = new Sklad();
const historie = [];
let predDavkou = null;
let chybaVDavce = false;

function konecDavky() {
    if (predDavkou === null) throw new Chyba("Chyba: zadna davka nebezi");
    const pred = predDavkou;
    predDavkou = null;
    return pred;
}

const razeni = {
    nazev: (a, b) => podleAbecedy(a.nazev, b.nazev),
    kusy: (a, b) => b.kusy - a.kusy,
    cena: (a, b) => b.zaKus - a.zaKus,
};

const prikazy = {
    pridej: { udaju: 3, meni: true, spust(nazev, kusy, zaKus) {
        const zbozi = sklad.pridej(nazev, ...kladna(kusy, zaKus));
        console.log(`Pridano: ${nazev}, ${zbozi.kusy} ks`);
    } },
    odeber: { udaju: 2, meni: true, spust(nazev, kusy) {
        const [pocet] = kladna(kusy);
        sklad.vydej(nazev, pocet);
        console.log(`Odebrano: ${nazev}, ${pocet} ks`);
    } },
    vypis: { udaju: 0, spust() {
        sklad.zbozi.forEach(z => console.log(popis(z)));
        if (sklad.zbozi.length === 0) console.log("Sklad je prazdny.");
    } },
    hodnota: { udaju: 0, spust() {
        console.log(`Hodnota skladu: ${sklad.zbozi.reduce((s, z) => s + z.kusy * z.zaKus, 0)}`);
    } },
    minimum: { udaju: 2, meni: true, spust(nazev, kusy) {
        const [pocet] = kladna(kusy);
        sklad.najdi(nazev).minimum = pocet;
        console.log(`Hlidam: ${nazev}, minimum ${pocet} ks`);
    } },
    dokup: { udaju: 0, spust() {
        const chybi = sklad.zbozi.filter(z => z.kusy < z.minimum);
        chybi.forEach(z => console.log(`${z.nazev}: chybi ${z.minimum - z.kusy} ks`));
        if (chybi.length === 0) console.log("Neni co dokoupit.");
    } },
    vydrzi: { udaju: 2, spust(nazev, spotreba) {
        const [denne] = kladna(spotreba);
        console.log(`${nazev} vydrzi ${vydrzi(sklad.najdi(nazev).kusy, denne, 0)} dni`);
    } },
    serad: { udaju: 1, meni: true, spust(podle) {
        if (!(podle in razeni)) throw new Chyba(`Chyba: neznam razeni ${podle}`);
        sklad.zbozi.sort(razeni[podle]);
        console.log(`Serazeno: ${podle}`);
    } },
    hledej: { udaju: 1, spust(text) {
        const nalezene = sklad.zbozi.filter(z => z.nazev.includes(text));
        nalezene.forEach(z => console.log(popis(z)));
        if (nalezene.length === 0) console.log("Nic nenalezeno.");
    } },
    export: { udaju: 0, spust() {
        sklad.zbozi.forEach(z => console.log([z.nazev, z.kusy, z.zaKus, z.minimum].join(";")));
        console.log(`Polozek: ${sklad.zbozi.length}`);
    } },
    import: { udaju: 1, meni: true, spust(pocet) {
        const [radku] = kladna(pocet);
        let nacteno = 0;
        for (let i = 0; i < radku; i++) {
            const radek = readline();
            const casti = radek.split(";");
            if (casti.length !== 4 || !casti.slice(1).every(c => /^[0-9]+$/.test(c))) {
                console.log(`Preskoceno: ${radek}`);
                continue;
            }
            const [nazev, ...cisla] = casti;
            const [kusy, zaKus, minimum] = cisla.map(Number);
            const zname = sklad.zbozi.find(z => z.nazev === nazev);
            if (zname) Object.assign(zname, { kusy, zaKus, minimum });
            else sklad.zbozi.push({ nazev, kusy, zaKus, minimum });
            nacteno++;
        }
        console.log(`Nacteno: ${nacteno}`);
    } },
    prodej: { udaju: 3, meni: true, spust(zakaznik, nazev, kusy) {
        const [pocet] = kladna(kusy);
        const zbozi = sklad.vydej(nazev, pocet);
        const verny = sklad.utrata(zakaznik) >= 1000;
        let castka = konecnaCena(pocet, zbozi.zaKus);
        if (verny) castka = Math.floor(castka * 90 / 100);
        sklad.prodeje.push({ zakaznik, nazev, kusy: pocet, castka });
        console.log(`Prodano: ${zakaznik}, ${nazev}, ${pocet} ks za ${castka}${verny ? " (verny zakaznik)" : ""}`);
    } },
    ucet: { udaju: 1, spust(zakaznik) {
        const nakupy = sklad.prodeje.filter(p => p.zakaznik === zakaznik);
        nakupy.forEach(p => console.log(`${p.nazev} ${p.kusy} ks ${p.castka}`));
        console.log(nakupy.length ? `Celkem: ${sklad.utrata(zakaznik)}` : `Zakaznik ${zakaznik} nic nekoupil.`);
    } },
    top: { udaju: 1, spust(pocet) {
        const [mist] = kladna(pocet);
        nejvic(sklad.prodeje).slice(0, mist).forEach(([nazev, kusy], i) => console.log(`${i + 1}. ${nazev} ${kusy} ks`));
        if (sklad.prodeje.length === 0) console.log("Zatim se nic neprodalo.");
    } },
    zpet: { udaju: 0, spust() {
        if (predDavkou !== null) throw new Chyba("Chyba: v davce nejde vracet");
        if (historie.length === 0) {
            console.log("Neni co vratit.");
            return;
        }
        const krok = historie.pop();
        sklad = krok.pred;
        console.log(`Vraceno: ${krok.prikaz}`);
    } },
    davka: { udaju: 0, spust() {
        if (predDavkou !== null) throw new Chyba("Chyba: davka uz bezi");
        predDavkou = sklad.kopie();
        chybaVDavce = false;
        console.log("Davka zacala.");
    } },
    potvrd: { udaju: 0, spust() {
        const pred = konecDavky();
        if (chybaVDavce) {
            sklad = pred;
            console.log("Davka ma chyby, nic se nezmenilo.");
        } else {
            historie.push({ prikaz: "davka", pred });
            console.log("Davka potvrzena.");
        }
    } },
    zrus: { udaju: 0, spust() {
        sklad = konecDavky();
        console.log("Davka zrusena.");
    } },
    prehled: { udaju: 0, spust() {
        const zakaznici = [...new Set(sklad.prodeje.map(p => p.zakaznik))]
            .sort((a, b) => sklad.utrata(b) - sklad.utrata(a) || podleAbecedy(a, b));
        for (const jmeno of zakaznici) {
            const nakupy = sklad.prodeje.filter(p => p.zakaznik === jmeno);
            console.log(`${jmeno} | nakupu ${nakupy.length} | celkem ${sklad.utrata(jmeno)} | nejvic ${nejvic(nakupy)[0][0]}`);
        }
        console.log(zakaznici.length ? `Trzba: ${sklad.prodeje.reduce((s, p) => s + p.castka, 0)}` : "Zatim se nic neprodalo.");
    } },
    test: { udaju: 0, spust() {
        testy.forEach(test => test());
        console.log(`Testy v poradku: ${testy.length}`);
    } },
};

function over(podminka, zprava) {
    if (!podminka) throw new Error(`Test selhal: ${zprava}`);
}

const testy = [
    () => over(konecnaCena(1, 97) === 90, "sleva od 100"),
    () => over(konecnaCena(0, 50) === 0, "nula kusu"),
    () => {
        const pokus = new Sklad();
        pokus.pridej("mec", 3, 40);
        over(pokus.pridej("mec", 2, 45).kusy === 5, "pridani scita");
    },
    () => over(rozdel('pridej "stary mec" 3').length === 3, "uvozovky"),
    () => over(nejvic([{ nazev: "b", kusy: 1 }, { nazev: "a", kusy: 1 }])[0][0] === "a", "shoda podle abecedy"),
];

function proved(radek) {
    const [jmeno, ...udaje] = rozdel(radek);
    if (jmeno === undefined) return;
    if (!Object.hasOwn(prikazy, jmeno)) throw new Chyba(`Neznamy prikaz: ${jmeno}`);
    const prikaz = prikazy[jmeno];
    if (udaje.length < prikaz.udaju) throw new Chyba("Chyba: chybi udaje");
    const pred = prikaz.meni && predDavkou === null ? sklad.kopie() : null;
    prikaz.spust(...udaje);
    if (pred !== null) historie.push({ prikaz: jmeno, pred });
}

let radek = readline();
while (radek !== "konec") {
    try {
        proved(radek);
    } catch (chyba) {
        if (!(chyba instanceof Chyba)) throw chyba;
        chybaVDavce = true;
        console.log(chyba.message);
    }
    radek = readline();
}
console.log("Konec.");
