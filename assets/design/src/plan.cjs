const fs = require("fs");
const { rows, metrics, kinds } = JSON.parse(fs.readFileSync(0, "utf8"));
function measure(s, size, weight, tracking, v) {
  return [...s].reduce(
    (w, c) =>
      w +
      size *
        ((v && c.codePointAt(0) > 126 ? 1 : metrics[weight][c] || 1) +
          tracking / 1000),
    0,
  );
}
const layout = Function(
  fs.readFileSync(__dirname + "/layout.js", "utf8") + ";return layout",
)();
console.log(
  JSON.stringify(kinds.map((k) => layout(rows[0], k, rows, measure))),
);
