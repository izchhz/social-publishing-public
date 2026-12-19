function scanQR(cv, x, y, w, h) {
  const im = cv.getContext("2d").getImageData(x, y, w, h);
  return jsQR(im.data, w, h)?.data;
}
async function checkCode(row, cv, kind) {
  const im = await getImage(row.qr),
    tmp = document.createElement("canvas");
  const side = 500;
  tmp.width = tmp.height = side;
  const c = tmp.getContext("2d", { willReadFrequently: true });
  c.fillStyle = "white";
  c.fillRect(0, 0, side, side);
  const r = 440 / Math.max(im.width, im.height),
    w = im.width * r,
    h = im.height * r;
  c.drawImage(im, (side - w) / 2, (side - h) / 2, w, h);
  const src = scanQR(tmp, 0, 0, side, side);
  const area = kind === "intro" ? [15, 1050, 146, 146] : [2978, 896, 322, 322];
  let dst = scanQR(cv, ...area);
  if (!dst) {
    c.fillRect(0, 0, side, side);
    c.drawImage(cv, ...area, 10, 10, side - 20, side - 20);
    dst = scanQR(tmp, 0, 0, side, side);
  }
  if (!src || !dst) return "未能识别购票码，请使用清晰的常规二维码。";
  if (src !== dst || (row.url && src !== row.url))
    return "购票码与来源不符，请换码。";
  return "";
}
