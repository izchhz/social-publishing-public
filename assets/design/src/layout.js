// All coordinates are native pixels. Text is positioned on its baseline.
const names = {
  jump: "海报跳转图",
  intro: "公众号开头",
  vj: "VJ 大屏",
  calendar: "演出月历",
  footer: "推文文末",
};
const months =
  "Jan. Feb. Mar. Apr. May June July Aug. Sep. Oct. Nov. Dec.".split(" ");
const sizes = { jump: [800, 500], intro: [750, 1461], vj: [3432, 1456] };
const font = "HarmonyOS Sans SC";
function layout(row, kind, all, measure) {
  const { venue, artist, title, station, date, time, organizer, genre, price } =
    row;
  const big = venue === "main",
    day = date.slice(5).replace("-", "/"),
    month = +date.slice(5, 7),
    list = [];
  const color =
    kind === "vj" ? (big ? "#8ed5ff" : "#fda2ca") : big ? "#1959bf" : "#ae285d";
  const pic = (key, x, y, w, h, idx = 0) => list.push({ key, x, y, w, h, idx });
  function txt(label, value, x, y, size, max, opts = {}) {
    if (!value) return;
    let weight = opts.weight || 900,
      tracking = opts.tracking || 0;
    const ratio = Math.max(
      1,
      ...value
        .split("\n")
        .map((s) => measure(s, size, weight, tracking, opts.vertical) / max),
    );
    const px = Math.floor((size / ratio) * 10) / 10;
    list.push({
      label,
      value,
      x,
      y,
      size: px,
      weight,
      tracking,
      fill: color,
      ...opts,
    });
  }
  const lines = title + "\n" + station;
  if (kind === "jump") {
    pic("poster", 73, 51, 278, 398);
    function balance(s, sz) {
      if (measure(s, sz, 900, 0) <= 382) return s;
      const letters = Array.from(s);
      let score = Infinity,
        best = s;
      for (let i = 1; i < letters.length; i++) {
        const a = letters.slice(0, i).join(""),
          b = letters.slice(i).join("");
        if (
          (/[a-z0-9]$/i.test(a) && /^[a-z0-9]/i.test(b)) ||
          /^[」』、，。】]/.test(b) ||
          /[「『【]$/.test(a)
        )
          continue;
        const cost = Math.max(measure(a, sz, 900, 0), measure(b, sz, 900, 0));
        if (cost < score) {
          score = cost;
          best = a.trimEnd() + "\n" + b.trimStart();
        }
      }
      return best;
    }
    const act = balance(artist, 60),
      heading = measure(title, 32, 900, 0) > 480 ? balance(title, 32) : title;
    txt("艺人名称", act, 389, 109, 60, 382, { leading: 68 });
    txt(
      "演出名",
      heading + "\n" + station,
      389,
      act.includes("\n") ? 226 : 164,
      32,
      382,
      { leading: 38.4 },
    );
    txt("演出日期", day, 386.7, 439, 101, 345);
  } else if (kind === "intro") {
    pic("poster", 95, 236, 560, 470);
    txt("艺人名", artist, 746.7, 90.34, 91, 742, { right: true });
    txt("演出名", lines, 0.13, 154.82, 50, 742, { leading: 57 });
    txt("主办名字", organizer + "\n主办方Organizer:", 715.66, 258.95, 28, 490, {
      vertical: true,
      leading: 33,
    });
    txt("风格", genre, 36, 490, 28, 148, {
      vertical: true,
    });
    txt("日期", day, big ? 12.54 : 13, 828.95, 120, 430);
    txt("时间", time, big ? 13.54 : 18, 902.22, 75.48, 380);
    txt("票价", "TICKET：" + price, 17.39, 952.42, 36, 715);
    txt("地址", "ADDRESS：" + (row.address || ""), 17.39, 997.08, 26, 722, {
      leading: 35,
    });
    pic(
      "qr",
      big ? 17 : 18,
      big ? 1052 : 1053,
      big ? 143 : 142,
      big ? 143 : 142,
    );
    pic("info", 16, 1306, 698, 116);
  } else if (kind === "vj") {
    pic("poster", 1056, 207, 716, 1011);
    txt("艺人名称", artist, 1948.66, 243, 137.5, 1360, { tracking: 50 });
    txt("演出名称", lines, 1948.41, 359.09, 75, 1360, {
      tracking: 50,
      leading: 104.17,
    });
    txt("演出日期", day, 1946.66, 713, 250, 940, { tracking: -18 });
    pic("qr", 2978, 896, 322, 322);
  } else if (kind === "calendar") {
    const h = big ? 436 : 414;
    const black = { fill: "#0a0809", weight: 700 };
    pic("calendar", 0, 0, 750, h);
    txt("月份", month + "月演出月历", 28, big ? 168 : 264, 54, 670, black);
    txt("Month", months[month - 1], big ? 25 : 31, big ? 417 : 390, 54, 176, {
      ...black,
      latin: true,
    });
    all.forEach((e, i) => {
      let y = 454 + i * 287;
      txt("日期", String(+e.date.slice(-2)), 60, y + 50, 54, 100, {
        center: true,
        weight: 700,
        fill: color,
      });
      txt("时间", e.time, 60, y + 80, 20, 102, { ...black, center: true });
      txt("艺人", e.artist, 131, y + 33, 32, 412, black);
      const title = e.title + " " + e.station;
      const two = measure(title, 32, 400, 0) > 410;
      txt(
        "演出",
        two ? e.title + "\n" + e.station : title,
        131,
        y + 72,
        32,
        412,
        { ...black, weight: 400, leading: 38 },
      );
      txt("风格", e.genre, 131, y + (two ? 146 : 109), 20, 410, black);
      txt("票价", e.price, 131, y + 230, 16.6, 410, black);
      pic("poster", 558, y + 4, 164, 229, i);
      if (i < all.length - 1)
        list.push({
          line: true,
          x: 131,
          y: y + 263,
          w: 591,
          h: 2,
          fill: "#111111",
        });
    });
    return {
      size: [750, Math.max(1000, 454 + all.length * 287 - 28)],
      list,
      kind,
    };
  }
  return { size: sizes[kind], list, kind };
}
