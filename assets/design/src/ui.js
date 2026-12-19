const $ = (s) => document.querySelector(s),
  $$ = (s) => document.querySelectorAll(s);
const fields = {
  artist: "艺人",
  title: "演出名称",
  station: "站次",
  time: "开演时间",
  date: "演出日期",
  price: "票价",
  organizer: "主办方",
  genre: "风格",
  address: "场地及地址",
};
let v = "main",
  kind = "jump",
  epoch = 0,
  activeCanvas;
const groups = { main: [{ ...demo.main }], studio: [{ ...demo.studio }] },
  indices = { main: 0, studio: 0 },
  dirty = { main: false, studio: false };
const current = () => groups[v][indices[v]],
  blank = () => ({ venue: v });
const notice = (s, error = true) => {
  $("#note").textContent = s;
  $("#note").classList.toggle("error", error);
};
function download(uri, name) {
  const a = document.createElement("a");
  a.download = name;
  a.href = uri;
  a.click();
}
function options() {
  const sel = $("#events");
  sel.replaceChildren();
  groups[v].forEach((r, i) =>
    sel.add(new Option(i + 1 + " · " + (r.artist || "新场次"), i)),
  );
  sel.value = indices[v];
  $("#batch").hidden = kind !== "calendar" && groups[v].length === 1;
  $("#remove").disabled = groups[v].length === 1;
  $("#add").disabled = groups[v].length >= 36;
}
function refresh() {
  document.body.className = v;
  $("#brand").textContent = v === "main" ? "A" : "B";
  $$("[data-v]").forEach((b) =>
    b.classList.toggle("active", b.dataset.v === v),
  );
  $$("nav button").forEach((b) =>
    b.classList.toggle("active", b.dataset.k === kind),
  );
  const r = current();
  for (let k in fields) $("#" + k).value = r[k] || "";
  for (let k of ["poster", "qr"]) {
    const el = $("#" + k).closest("label"),
      im = el.querySelector("img");
    if (r[k]) im.src = r[k];
    else im.removeAttribute("src");
    el.querySelector("small").textContent = r[k] ? "点击替换" : "选择图片";
  }
  options();
  repaint();
}
function modify(k, value) {
  const r = current();
  if (r.demo && k !== "qr") {
    delete r.qr;
    if (k !== "poster") delete r.poster;
  }
  if (
    (k === "poster" && r.poster) ||
    (["date", "station", "artist", "title"].includes(k) && r[k] && r.qr)
  ) {
    delete r.qr;
    delete r.url;
  }
  if (k === "qr") delete r.url;
  if (r.demo && k === "qr") delete r.poster;
  if (r.demo) delete r.url;
  delete r.demo;
  r[k] = value;
  dirty[v] = true;
  refresh();
}
for (let k in fields) {
  const label = document.createElement("label");
  label.textContent = fields[k];
  if (["artist", "title", "organizer", "genre", "address"].includes(k))
    label.className = "wide";
  const el = document.createElement("input");
  el.id = k;
  el.maxLength = 120;
  if (["date", "time"].includes(k)) el.type = k;
  el.oninput = () => modify(k, el.value);
  label.append(el);
  $(".fields").append(label);
}
for (let [k, title] of [
  ["poster", "演出海报"],
  ["qr", "购票码"],
]) {
  const label = document.createElement("label");
  label.className = "btn upload";
  label.innerHTML =
    '<img alt=""><span>' +
    title +
    '<small></small></span><input type="file" accept="image/jpeg,image/png,image/webp" id="' +
    k +
    '">';
  $(".uploads").append(label);
  $("#" + k).onchange = async (e) => {
    const file = e.target.files[0],
      row = current();
    if (!file) return;
    e.target.value = "";
    try {
      let uri = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      });
      if (!validImage(uri)) throw Error("请使用 PNG、JPEG 或 WebP 文件");
      await getImage(uri);
      if (row === current()) modify(k, uri);
    } catch (err) {
      notice(err.message);
    }
  };
}
function validImage(s) {
  return (
    typeof s === "string" && /^data:image\/(png|jpeg|webp);base64,/i.test(s)
  );
}
for (let k in names) {
  const b = document.createElement("button");
  b.textContent = names[k];
  b.dataset.k = k;
  b.onclick = () => {
    kind = k;
    refresh();
  };
  $("nav").append(b);
}
$$("[data-v]").forEach(
  (b) =>
    (b.onclick = () => {
      v = b.dataset.v;
      refresh();
    }),
);
function replace(rows) {
  if (dirty[v] && !confirm("替换这个场地未保存的资料？")) return;
  groups[v] = rows;
  indices[v] = 0;
  dirty[v] = false;
  if (rows.length > 1) kind = "calendar";
  refresh();
}
$("#empty").onclick = () => replace([blank()]);
$("#example").onclick = () => replace([{ ...demo[v] }]);
$("#events").onchange = (e) => {
  indices[v] = +e.target.value;
  refresh();
};
$("#add").onclick = () => {
  if (current().demo) {
    replace([blank()]);
    notice("示例已清空，请填写第一场演出。", false);
    return;
  }
  indices[v] = groups[v].push(blank()) - 1;
  dirty[v] = true;
  refresh();
};
$("#remove").onclick = () => {
  if (confirm("移除当前场次？")) {
    groups[v].splice(indices[v], 1);
    indices[v] = 0;
    dirty[v] = true;
    refresh();
  }
};
$("#save").onclick = () => {
  const data = groups[v].length > 1 ? groups[v] : current();
  const uri = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
  );
  download(uri, v + "-" + (current().date || "草稿") + ".json");
  setTimeout(() => URL.revokeObjectURL(uri), 5000);
  dirty[v] = false;
};
$("#load").onchange = async (e) => {
  const f = e.target.files[0];
  if (!f) return;
  e.target.value = "";
  try {
    const data = JSON.parse(await f.text()),
      rows = Array.isArray(data) ? data : [data];
    if (!rows.length || rows.length > 36) throw Error("一次导入 1–36 场");
    for (let r of rows) {
      if (r.venue !== v) throw Error("请先切换至资料所属场地，按场地分别导入");
      for (let k of [...Object.keys(fields), "poster", "qr"])
        if (
          r[k] !== undefined &&
          (typeof r[k] !== "string" ||
            (!["poster", "qr"].includes(k) &&
              (/[\r\n]/.test(r[k]) || r[k].length > 120)))
        )
          throw Error("字段格式有误");
      if (
        (r.date &&
          (!/^\d{4}-\d{2}-\d{2}$/.test(r.date) ||
            new Date(r.date).toISOString().slice(0, 10) !== r.date)) ||
        (r.time && !/^([01]\d|2[0-3]):[0-5]\d$/.test(r.time))
      )
        throw Error("请检查日期和时间");
      for (let k of ["poster", "qr"])
        if (r[k]) {
          if (!validImage(r[k]))
            throw Error("请选择本工具保存的含图 JSON 文件");
          await getImage(r[k]);
        }
    }
    replace(rows);
  } catch (err) {
    notice(err.message);
  }
};
async function repaint() {
  const n = ++epoch;
  $("#export").disabled = true;
  const rows =
    kind === "calendar"
      ? [...groups[v]].sort((a, b) =>
          ((a.date || "") + a.time).localeCompare((b.date || "") + b.time),
        )
      : [current()];
  const req =
    kind === "footer" ? [] : ["artist", "title", "station", "date", "poster"];
  if (["calendar", "intro"].includes(kind)) req.push("time", "price", "genre");
  if (["intro", "vj"].includes(kind)) req.push("qr");
  if (kind === "intro") req.push("organizer", "address");
  const missing = req.filter((k) => rows.some((r) => !r[k]?.trim()));
  const mixed =
    kind === "calendar" &&
    new Set(rows.map((r) => r.date?.slice(0, 7))).size !== 1;
  const test = rows.some((r) => r.demo);
  try {
    await document.fonts.ready;
    const data = rows.map((r) =>
      Object.fromEntries(
        ["venue", ...Object.keys(fields), "poster", "qr"].map((k) => [
          k,
          r[k] || (k === "date" ? "0000-00-00" : ""),
        ]),
      ),
    );
    const canvas = await render(kind, data);
    if (n !== epoch) return;
    activeCanvas = canvas;
    $(".stage").replaceChildren(canvas);
    $("#meta").textContent = canvas.width + " × " + canvas.height + " px";
    const small =
      kind !== "footer" &&
      layout(data[0], kind, data, measure).list.some(
        (t) => t.size && (t.size < 15 || (kind === "vj" && t.size < 50)),
      );
    let issue = mixed
      ? "月历只能收录同年同月的演出。"
      : missing.length
        ? "请补齐" +
          missing
            .map((k) => fields[k] || (k === "poster" ? "海报" : "购票码"))
            .join("、")
        : "";
    if (!issue && ["intro", "vj"].includes(kind)) {
      issue = await checkCode(rows[0], canvas, kind);
      if (n !== epoch) return;
    }
    notice(
      issue ||
        (kind === "footer"
          ? "文末使用本地底图，请核对信息。"
          : test
            ? "虚构样张，仅供试排。修改示例会清除示例海报和购票码。"
            : small
              ? "部分文字已缩小，请检查可读性。"
              : ["intro", "vj"].includes(kind)
                ? "成图与原图的二维码内容一致，请核对实际购票页面。"
                : "本地预览。导出后请核对站次和海报。"),
      !!issue || small,
    );
    $("#export").disabled = !!issue;
  } catch (err) {
    if (n === epoch) {
      $(".stage").replaceChildren();
      notice(err.message);
    }
  }
}
$("#export").onclick = () => {
  const r = current(),
    prefix =
      (r.demo && kind !== "footer" ? "示例-" : "") +
      v +
      "-" +
      (kind === "calendar" ? r.date.slice(0, 7) : r.date || "") +
      "-" +
      kind;
  download(
    kind === "footer" ? assets[v + "-footer"] : activeCanvas.toDataURL(),
    prefix + ".png",
  );
};
window.addEventListener("beforeunload", (e) => {
  if (dirty.main || dirty.studio) {
    e.preventDefault();
    e.returnValue = "";
  }
});
refresh();
