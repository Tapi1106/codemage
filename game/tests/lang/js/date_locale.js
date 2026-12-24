const d = new Date(Date.UTC(2024, 2, 7, 9, 5, 3));
for (const l of ["cs-CZ", "en-US", "en-GB", "de-DE", "sk-SK"]) {
  console.log(l, d.toLocaleDateString(l), "|", d.toLocaleTimeString(l), "|", d.toLocaleString(l));
  console.log(d.toLocaleDateString(l, { weekday: "long", year: "numeric", month: "long", day: "numeric" }), "|", d.toLocaleDateString(l, { month: "short", day: "numeric" }));
  console.log(d.toLocaleTimeString(l, { hour: "2-digit", minute: "2-digit" }), "|", d.toLocaleDateString(l, { day: "2-digit", month: "2-digit", year: "numeric" }));
  console.log(d.toLocaleDateString(l, { weekday: "short" }), d.toLocaleDateString(l, { month: "long" }), d.toLocaleString(l, { dateStyle: "medium", timeStyle: "short" }));
  console.log(new Intl.DateTimeFormat(l).format(d), d.toLocaleDateString(l, { month: "long", year: "numeric" }));
}
