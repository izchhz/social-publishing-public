const cache = new Map();
const getImage = (src) => {
  if (!src) return;
  if (!cache.has(src))
    cache.set(
      src,
      new Promise((resolve, reject) => {
        const im = new Image();
        im.onload = () => resolve(im);
        im.onerror = () => reject(Error("图片读取失败，请换用 PNG 或 JPEG"));
        im.src = src;
      }),
    );
  return cache.get(src);
};
function fontSet(c, size, weight, tracking, latin = false) {
  c.font =
    weight +
    " " +
    size +
    'px "' +
    (latin ? "Plus Jakarta Sans" : font) +
    '", sans-serif';
  c.letterSpacing = (size * tracking) / 1000 + "px";
  c.fontKerning = "normal";
}
function measure(s, size, weight, tracking, vertical) {
  const c = mctx;
  fontSet(c, size, weight, tracking);
  return vertical
    ? segments(s).reduce(
        (w, t) => w + (t.rot ? c.measureText(t.s).width : size),
        0,
      )
    : c.measureText(s).width;
}
const mctx = document.createElement("canvas").getContext("2d");
function segments(s) {
  return (s.match(/[\x20-\x7e]+|[^\x20-\x7e]/gu) || []).map((s) => ({
    s,
    rot: /^[\x20-\x7e]/.test(s),
  }));
}
async function render(kind, all) {
  const row = all[0],
    v = row.venue,
    cv = document.createElement("canvas"),
    c = cv.getContext("2d");
  if (kind === "footer") {
    let im = await getImage(assets[v + "-footer"]);
    cv.width = im.width;
    cv.height = im.height;
    c.drawImage(im, 0, 0);
    return cv;
  }
  const plan = layout(row, kind, all, measure);
  [cv.width, cv.height] = plan.size;
  if (kind === "vj") {
    c.fillStyle = "black";
    c.fillRect(0, 0, cv.width, cv.height);
    c.drawImage(await getImage(assets[v + "-vj"]), 0, 0);
  }
  if (kind === "calendar") {
    c.fillStyle = "#e5e5e5";
    c.fillRect(0, 0, cv.width, cv.height);
  }
  for (let t of plan.list) {
    const { x, y, w, h, key, size } = t;
    c.save();
    if (key) {
      const im = await getImage(all[t.idx][key] || assets[v + "-" + key]);
      if (im) {
        const pad = key === "qr" ? (kind === "vj" ? 30 : 8) : 0,
          r = Math.min((w - pad * 2) / im.width, (h - pad * 2) / im.height),
          a = Math.round(r * im.width),
          b = Math.round(r * im.height);
        c.imageSmoothingEnabled = key !== "qr";
        c.imageSmoothingQuality = "high";
        if (key === "qr") {
          c.fillStyle = "white";
          c.fillRect(x, y, w, h);
        }
        c.drawImage(
          im,
          x + Math.round((w - a) / 2),
          y + Math.round((h - b) / 2),
          a,
          b,
        );
      }
    } else if (t.line) {
      c.fillStyle = t.fill;
      c.fillRect(x, y, w, h);
    } else {
      fontSet(c, size, t.weight, t.tracking, t.latin);
      c.fillStyle = t.fill;
      c.textAlign = t.right ? "right" : t.center ? "center" : "left";
      t.value.split("\n").forEach((s, i) => {
        const off = (t.leading || size * 1.2) * i;
        if (t.vertical) {
          let k = y;
          for (let g of segments(s)) {
            c.save();
            c.translate(x - off, k);
            if (g.rot) {
              c.rotate(Math.PI / 2);
              c.fillText(g.s, 0, size * 0.37);
              k += c.measureText(g.s).width;
            } else {
              c.textAlign = "center";
              c.fillText(g.s, 0, size * 0.88);
              k += size;
            }
            c.restore();
          }
        } else c.fillText(s, x, y + off);
      });
    }
    c.restore();
  }
  return cv;
}
