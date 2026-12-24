for (const l of ["cs-CZ", "en-US", "de-DE", "sk-SK"]) {
  console.log(l, (1234567.891).toLocaleString(l), (0.256).toLocaleString(l, { style: "percent" }), (-5).toLocaleString(l), (1e21).toLocaleString(l));
  console.log((1234.5).toLocaleString(l, { style: "currency", currency: "CZK" }), (99.999).toLocaleString(l, { style: "currency", currency: "EUR" }), (-3).toLocaleString(l, { style: "currency", currency: "USD" }));
  console.log((3.14159).toLocaleString(l, { maximumFractionDigits: 2 }), (5).toLocaleString(l, { minimumFractionDigits: 2 }), (1.005).toLocaleString(l, { maximumFractionDigits: 2 }), (12345n).toLocaleString(l));
}
const f = new Intl.NumberFormat("cs-CZ", { style: "currency", currency: "CZK", maximumFractionDigits: 0 });
console.log([1500, 20.4, 0].map(f.format), NaN.toLocaleString("cs"), Infinity.toLocaleString("cs"), (0).toLocaleString("cs"), (999.9995).toLocaleString("cs"));
const pr = new Intl.PluralRules("cs"); console.log([0, 1, 2, 4, 5, 1.5, 22].map(n => pr.select(n)));
