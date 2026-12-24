const t = `Byl jednou jeden král.
Král měl tři syny a tři koně!  A co dál?`;
const slova = t.toLowerCase().match(/\p{L}+/gu); console.log(slova.length, slova);
const f = slova.reduce((m, s) => m.set(s, (m.get(s) ?? 0) + 1), new Map()); console.log([...f].filter(([, n]) => n > 1), [...f.keys()].sort((a, b) => a.localeCompare(b, "cs")).slice(0, 5));
console.log(t.split("\n").map((r, i) => `${String(i + 1).padStart(3)}: ${r.trim()}`).join("\n"), t.split(/[.!?]\s*/).filter(Boolean).length);
const titul = s => s.replace(/(^|\s)(\p{L})/gu, (_, m, p) => m + p.toUpperCase()); console.log(titul("malý černý kůň"), "abc".charAt(1), "abc".at(-1), "abc".charCodeAt(0), String.fromCharCode(72, 105), "a-b-c".split("-", 2));
const caesar = (s, k) => s.replace(/[a-z]/gi, c => { const z = c < "a" ? 65 : 97; return String.fromCharCode((c.charCodeAt(0) - z + k + 26) % 26 + z); }); console.log(caesar("Ahoj Svete", 3), caesar(caesar("Ahoj", 3), -3));
console.log("%", encodeURIComponent("a b&č/ď"), decodeURIComponent("%C4%8D"), encodeURI("http://x.cz/ě?a=1&b=2"), "abc".localeCompare("abd"), "ß".toUpperCase(), "İ".length, "x".codePointAt(), "ahoj".substring(3, 1), "ahoj".substr(-2, 1), "ahoj".slice(2, -1));
console.log("tab\tkonec\\", ["tab\t", 'uv"o"z', "it's", `a'b"c`, "nl\n"], "a\u0301".normalize().length, "  x ".trimStart() + "|", "x".concat(1, null), "abcabc".lastIndexOf("b"), "abc".includes("bc", 2));
