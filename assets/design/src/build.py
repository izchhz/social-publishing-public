import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def get(n):
    return (root / "src" / n).read_text()


assets = {}
for venue in ("main", "studio"):
    for kind in ("poster", "qr", "calendar", "info", "footer", "vj"):
        key = f"{venue}-{kind}"
        data = (root / "assets" / f"{key}.png").read_bytes()
        assets[key] = "data:image/png;base64," + base64.b64encode(data).decode()
demo = {
    v: json.loads((root / "样张" / (v + ".json")).read_text())
    for v in ("main", "studio")
}
for v, e in demo.items():
    for k in ("poster", "qr"):
        e[k] = assets[v + "-" + k]
js = (
    "/* jsQR 1.4.0\n"
    + get("jsQR.LICENSE")
    + "*/\n"
    + get("jsQR.js")
    + ";\n"
    + get("scan.js")
    + "\nconst assets="
    + json.dumps(assets)
    + ",demo="
    + json.dumps(demo)
    + ";\n"
    + ";\n".join([get("layout.js"), get("render.js"), get("ui.js")])
)
(root / "index.html").write_text(get("index.html").replace("/*SOURCE*/", js))
