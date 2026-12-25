const e = "😀b";
console.log(e.length, e.charCodeAt(0), e.codePointAt(0), e.codePointAt(1), e[0].length, e[0] + e[1] === "😀");
console.log(e.indexOf("\ude00"), "😀".indexOf("", 1), e.slice(1).length, e.split("").length, [...e].length);
console.log(JSON.stringify(e[0]), JSON.stringify("a\0b"), [e[0]], ["\0a"], ["\u0007"]);
console.log(/^.$/.test("😀"), /^.$/u.test("😀"), "😀".match(/./g).length, "😀".match(/./gu).length);
console.log("😀".replaceAll("", "-").length, "a\0b".length, "a\0b".charCodeAt(1), "a\0b" === "a" + String.fromCharCode(0) + "b");
console.log("\ud83d" + "\ude00", "\ud83d".concat("\ude00"), ["\ud83d", "\ude00"].join(""), `${"\ud83d"}${"\ude00"}`);
console.log(String.fromCharCode(0xd83d, 0xde00), String.fromCodePoint(128512), "\u{1F600}" === "😀");
console.log("😀" < "￮", "\ud83d" < "", ["～", "😀"].sort().join());
console.log("😀".isWellFormed(), "😀"[0].isWellFormed(), "a\ud83d".toWellFormed().charCodeAt(1));
try { encodeURIComponent("\ud83d") } catch (x) { console.log(x.name, x.message) }
console.log("😀".padStart(5, "ab"), "ab".padEnd(5, "😀").length, "😀".at(-1) === "\ude00");
console.log("x😀y".search(/y/), "x😀y".lastIndexOf("y"), /y/.exec("x😀y").index, "x😀y".replace(/y/, "$`").length);
const m = new Map([["\ud83d", 1]]);
console.log(m.get("😀"[0]), { ["😀"[0]]: 2 }["\ud83d"], Object.keys({ "😀": 1 }));
console.log("😀".split("").join(""), "🌊".slice(0, 1).charCodeAt(0), String.fromCharCode(0).charCodeAt(0), "\0".length);
console.log("😀".substring(1, 2) === "\ude00", "a😀".lastIndexOf("\ud83d"), "😀😀".split("\ud83d").length, "x😀".includes("\ude00"));
console.log(["b", "a\0", "a1", "a"].sort().map((t) => t.length), "\0" < "\x01");
console.log(/\ud83d/.test("😀"), /\ud83d/u.test("😀"), /[😀]/u.exec("a😀").index, "a😀b".replace(/[^a-z]/g, "?"), "a😀b".replace(/[^a-z]/gu, "?"));
