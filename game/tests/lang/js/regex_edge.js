console.log(/(?:)/.source, new RegExp(""), "abc".replace(/(?<x>b)/, "[$<x>]"), "abc".replace(/b/, "$&$&$$$`$'"));
console.log("aaa".replace(/a*?/g, "-"), "abc".split(""), "abc".split(/(?:)/), "".split(","), "".split(""));
console.log(/(a)|(b)/.exec("b"), /(z)?a/.exec("a"));
const s = /a/y; s.lastIndex = 1; console.log(s.test("ba"), s.lastIndex, s.test("ba"), s.lastIndex);
const g = /a/g; console.log(g.test("aa"), g.test("aa"), g.test("aa"));
try { new RegExp("("); } catch (e) { console.log(e.name, e.message); }
try { new RegExp("a", "gg"); } catch (e) { console.log(e.name, e.message); }
try { "a".replaceAll(/a/, "b"); } catch (e) { console.log(e.name, e.message); }
try { "a".matchAll(/a/); } catch (e) { console.log(e.name, e.message); }
console.log("x".match(/(?<n>y)?x/).groups, /[.*+?^${}()|[\]\\]/g.test("a.b"), "a.b*c".replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
console.log(/(?<=\$)\d+/.exec("cena $42")[0], /(?<!\$)\b\d+/.exec("$42 17")[0], "ab12".replace(/([a-z]+)(\d+)/, (c, a, b, i, s) => [c, a, b, i, s].join("|")));
