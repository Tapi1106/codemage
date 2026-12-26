"""Tabule Mistrů v JavaScriptu: stejné výzvy a výsledky jako v Pythonu."""
from kit import code, load


def fill(c):
    original = {row["id"]: row for row in load("languages/python/master.json")["challenges"]}

    def challenge(challenge_id, params, solution, story=None):
        row = original[challenge_id]
        entry = row["entry"]
        head = "function %s(%s) {\n" % (entry, params)
        if story is None:
            story = (row["story"]["cs"], row["story"]["en"])
        c.challenge(challenge_id, entry, story, head + "    \n}\n",
                    code(solution), row["samples"])

    challenge("m_primes", "a, b", """
        function prvocisla(a, b) {
            let pocet = 0;
            for (let n = Math.max(a, 2); n <= b; n++) {
                let prvni = true;
                for (let i = 2; i * i <= n; i++) {
                    if (n % i === 0) {
                        prvni = false;
                        break;
                    }
                }
                if (prvni) pocet++;
            }
            return pocet;
        }
    """)
    challenge("m_run", "cisla", """
        function usek(cisla) {
            let nej = 0;
            let delka = 0;
            for (let i = 0; i < cisla.length; i++) {
                delka = i > 0 && cisla[i] > cisla[i - 1] ? delka + 1 : 1;
                nej = Math.max(nej, delka);
            }
            return nej;
        }
    """)
    challenge("m_brackets", "text", """
        function zavorky(text) {
            const pary = { ")": "(", "]": "[", "}": "{" };
            const zasobnik = [];
            for (const znak of text) {
                if (znak in pary) {
                    if (zasobnik.pop() !== pary[znak]) return false;
                } else {
                    zasobnik.push(znak);
                }
            }
            return zasobnik.length === 0;
        }
    """)
    challenge("m_pairs", "cisla, soucet", """
        function dvojice(cisla, soucet) {
            const videne = new Map();
            let pocet = 0;
            for (const cislo of cisla) {
                pocet += videne.get(soucet - cislo) ?? 0;
                videne.set(cislo, (videne.get(cislo) ?? 0) + 1);
            }
            return pocet;
        }
    """)
    challenge("m_islands", "mapa", """
        function ostrovy(mapa) {
            const videne = new Set();
            let pocet = 0;
            for (let r = 0; r < mapa.length; r++) {
                for (let s = 0; s < mapa[0].length; s++) {
                    if (mapa[r][s] !== "1" || videne.has(`${r},${s}`)) continue;
                    pocet++;
                    const cekaji = [[r, s]];
                    while (cekaji.length > 0) {
                        const [y, x] = cekaji.pop();
                        const klic = `${y},${x}`;
                        if (mapa[y]?.[x] !== "1" || videne.has(klic)) continue;
                        videne.add(klic);
                        cekaji.push([y + 1, x], [y - 1, x], [y, x + 1], [y, x - 1]);
                    }
                }
            }
            return pocet;
        }
    """)
    challenge("m_maze", "mapa", """
        function cesta(mapa) {
            const fronta = [[0, 0, 0]];
            const videne = new Set(["0,0"]);
            for (let i = 0; i < fronta.length; i++) {
                const [r, s, delka] = fronta[i];
                if (r === mapa.length - 1 && s === mapa[0].length - 1) return delka;
                for (const [dr, ds] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
                    const y = r + dr;
                    const x = s + ds;
                    const klic = `${y},${x}`;
                    if (mapa[y]?.[x] === "." && !videne.has(klic)) {
                        videne.add(klic);
                        fronta.push([y, x, delka + 1]);
                    }
                }
            }
            return -1;
        }
    """, ("Vrať počet kroků nejkratší cesty z levého horního do pravého dolního rohu. Po tečkách smíš chodit vodorovně a svisle. Oba rohy jsou průchozí. Bez cesty vrať -1.",
          "Return the number of steps in the shortest path from the top left to the bottom right. Move horizontally or vertically through cells marked with a dot. Both corner cells are open. Return -1 if there is no path."))
    challenge("m_knapsack", "vahy, hodnoty, kapacita", """
        function batoh(vahy, hodnoty, kapacita) {
            const nej = new Array(kapacita + 1).fill(0);
            for (let i = 0; i < vahy.length; i++) {
                for (let m = kapacita; m >= vahy[i]; m--) {
                    nej[m] = Math.max(nej[m], nej[m - vahy[i]] + hodnoty[i]);
                }
            }
            return nej[kapacita];
        }
    """, ("Vyber předměty tak, aby součet jejich vah nepřekročil kapacitu batohu. Každý předmět smíš vzít nejvýš jednou. Vrať nejvyšší dosažitelný součet hodnot.",
          "Choose items whose total weight fits within the bag's capacity. You can take each item at most once. Return the greatest total value you can carry."))
    challenge("m_lis", "cisla", """
        function podposloupnost(cisla) {
            const delky = [];
            for (let i = 0; i < cisla.length; i++) {
                let delka = 1;
                for (let j = 0; j < i; j++) {
                    if (cisla[j] < cisla[i]) delka = Math.max(delka, delky[j] + 1);
                }
                delky.push(delka);
            }
            return Math.max(0, ...delky);
        }
    """)
