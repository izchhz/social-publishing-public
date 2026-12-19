import argparse
import base64
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import qrcode
import zxingcpp
from PIL import Image, ImageFont, ImageOps

root = Path(__file__).resolve().parents[1]
src = root / "src"
assets = root / "assets"
share = (
    Path(os.environ["SOCIAL_TEMPLATE_ROOT"])
    if os.environ.get("SOCIAL_TEMPLATE_ROOT")
    else None
)


def check(cond, msg):
    if not cond:
        raise SystemExit(msg)


def readimg(s):
    f = (
        io.BytesIO(base64.b64decode(s.split(",", 1)[1], validate=True))
        if s.startswith("data:image/")
        else args.input.resolve().parent / s
    )
    return ImageOps.exif_transpose(Image.open(f)).convert("RGBA")


def datauri(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def decode(im):
    codes = [
        x.text
        for x in zxingcpp.read_barcodes(im.convert("RGB"))
        if x.format == zxingcpp.BarcodeFormat.QRCode
    ]
    check(len(codes) == 1, "购票码无法唯一识别，请检查原码与分辨率")
    return codes[0]


def runjsx(app, script, data, work):
    p = work / "run.jsx"
    p.write_text(
        chr(65279)
        + "var JOB="
        + json.dumps(data, ensure_ascii=True)
        + ";\n"
        + (src / script).read_text()
    )
    code = (
        'with timeout of 600 seconds\ntell application "'
        + app
        + '" to do javascript file "'
        + str(p)
        + '"\nend timeout'
    )
    r = subprocess.run(
        ["osascript", "-e", code], check=False, capture_output=True, text=True
    )
    if "MRAP" in r.stdout and app == "Adobe Illustrator":
        r = subprocess.run(
            ["osascript", "-e", code], check=False, capture_output=True, text=True
        )
    check(r.stdout.strip() == "OK", r.stderr + r.stdout)


def adobe(rows, imgs, out, work, kinds):
    out.mkdir()
    metrics = {}
    if set(kinds) - {"calendar"}:
        check(
            share and share.is_dir(),
            "Adobe 路线需要设置 SOCIAL_TEMPLATE_ROOT 指向自备母版目录",
        )
    chars = set(
        json.dumps(rows, ensure_ascii=False)
        + "主办方Organizer:ADDRESS：TICKET：/月演出月历"
    )
    for weight, style in [(900, "Black"), (700, "Bold"), (400, "Regular")]:
        font = ImageFont.truetype(
            str(
                Path.home() / "Library/Fonts" / ("HarmonyOS_Sans_SC_" + style + ".ttf")
            ),
            1000,
        )
        metrics[weight] = {c: font.getlength(c) / 1000 for c in chars}
    plans = json.loads(
        subprocess.check_output(
            ["node", src / "plan.cjs"],
            input=json.dumps(
                {
                    "metrics": metrics,
                    "rows": rows,
                    "kinds": [k for k in kinds if k != "footer"],
                }
            ).encode(),
        )
    )
    jobs = []
    for plan in plans:
        kind = plan["kind"]
        plan["dest"] = str(out / kind)
        if kind != "calendar":
            template = share / venue / (kind + ".psd")
            check(template.is_file(), "缺少母版 " + str(template))
            plan["template"] = shutil.copyfile(template, str(work / (kind + ".psd")))
            jobs.append(plan)
        for p in plan["list"]:
            key = p.get("key")
            if key == "calendar":
                p["file"] = str(assets / (venue + "-calendar.png"))
            if key not in ("qr", "poster"):
                continue
            im = imgs[p["idx"]][key]
            w, h = p["w"], p["h"]
            scale = min(w / im.width, h / im.height)
            a, b = round(im.width * scale), round(im.height * scale)
            if kind != "calendar":
                if key == "qr":
                    pad = 30 if kind == "vj" else 8
                    im = ImageOps.expand(
                        im, border=round(im.width * pad / (a - 2 * pad)), fill="white"
                    )
                im = im.resize(
                    (a, b),
                    Image.Resampling.NEAREST
                    if key == "qr"
                    else Image.Resampling.LANCZOS,
                )
                if key == "qr":
                    bg = Image.new("RGB", im.size, "white")
                    bg.paste(im, mask=im.getchannel("A"))
                    im = bg
            p.update(
                px=p["x"] + round((w - a) / 2),
                py=p["y"] + round((h - b) / 2),
                file=str(work / f"{kind}-{key}-{p['idx']}.png"),
            )
            im.save(p["file"])
    if jobs:
        runjsx("Adobe Photoshop 2026", "photoshop.jsx", jobs, work)
    for plan in plans:
        if plan["kind"] == "calendar":
            runjsx("Adobe Illustrator", "illustrator.jsx", plan, work)
    if "footer" in kinds:
        shutil.copyfile(share / venue / "footer.psd", out / "footer.psd")
        shutil.copyfile(assets / (venue + "-footer.png"), out / "footer.png")


def web(rows, imgs, out, kinds):
    from playwright.sync_api import sync_playwright

    out.mkdir()
    payload = [
        dict(row, **{k: datauri(im) for k, im in pair.items()})
        for row, pair in zip(rows, imgs)
    ]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.goto((root / "index.html").as_uri())
        page.evaluate("async()=>{await document.fonts.ready}")
        for k in kinds:
            if k == "footer":
                shutil.copyfile(assets / (venue + "-footer.png"), out / "footer.png")
                continue
            png = page.evaluate(
                "async ([k,rows])=>(await render(k,rows)).toDataURL()", [k, payload]
            )
            (out / (k + ".png")).write_bytes(base64.b64decode(png.split(",")[1]))
            if k == "vj":
                Image.open(out / "vj.png").convert("RGB").save(
                    out / "vj.jpg", quality=98, subsampling=0
                )
        browser.close()


def main():
    global args, venue
    ap = argparse.ArgumentParser(
        description="本地宣发制图，接受单场 JSON 或同场地同月份的演出数组"
    )
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--route", choices=["adobe", "web", "both"], default="web")
    ap.add_argument(
        "--kind",
        choices=["jump", "intro", "vj", "calendar", "footer", "all"],
        default="all",
    )
    args = ap.parse_args()
    data = json.loads(args.input.read_text())
    events = data if isinstance(data, list) else [data]
    check(0 < len(events) <= 36, "每批 1 到 36 场")
    venue = events[0]["venue"]
    check(venue in ("main", "studio"), "未知场地")
    kinds = (
        ["jump", "intro", "vj", "calendar", "footer"]
        if args.kind == "all"
        else [args.kind]
    )
    if len(events) > 1:
        check(args.kind in ("all", "calendar"), "多场文件用于月历")
        kinds = ["calendar"]
    rows = []
    imgs = []
    for e in sorted(events, key=lambda e: (e["date"], e.get("time", ""))):
        check(
            e["venue"] == venue and e["date"][:7] == events[0]["date"][:7],
            "请按场地和月份分开",
        )
        check(
            date.fromisoformat(e["date"]).isoformat() == e["date"],
            "日期请用 YYYY-MM-DD",
        )
        req = ["artist", "title", "station"] if kinds != ["footer"] else []
        if set(kinds) & {"intro", "calendar"}:
            req += ["price", "time", "genre"]
            check(
                re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", e.get("time", "")),
                "请填 24 小时制 HH:MM",
            )
        if "intro" in kinds:
            req += ["organizer", "address"]
        for key in req:
            check(
                isinstance(e.get(key), str)
                and e[key].strip()
                and not re.search(r"[\r\n]", e[key]),
                "缺少字段或换行 " + key,
            )
        pair = {}
        if kinds != ["footer"]:
            pair["poster"] = readimg(e["poster"])
        if set(kinds) & {"intro", "vj"}:
            url = e.get("url", "")
            if e.get("qr"):
                pair["qr"] = readimg(e["qr"])
            else:
                check(url.startswith(("https://", "http://")), "请提供购票二维码或链接")
                pair["qr"] = qrcode.make(url).convert("RGBA")
            decoded = decode(pair["qr"])
            check(not url or decoded == url, "二维码与指定链接不一致，停止制图")
        rows.append({k: e[k] for k in ["venue", "date", "demo", *req] if k in e})
        imgs.append(pair)
    out = args.output.resolve()
    check(not out.exists(), "目标目录已存在，换一个新目录以保留原版本")
    out.mkdir(parents=True)
    (out / "待校验.txt").write_text("生成或校验未完成，不可发布。")
    with tempfile.TemporaryDirectory() as td:
        if args.route != "web":
            adobe(rows, imgs, out / "Adobe", Path(td), kinds)
        if args.route != "adobe":
            web(rows, imgs, out / "HTML5", kinds)
    checks = []
    for route in (
        ["Adobe", "HTML5"]
        if args.route == "both"
        else ["Adobe"]
        if args.route == "adobe"
        else ["HTML5"]
    ):
        for k in kinds:
            suffixes = (
                [".png"]
                + ([".jpg"] if k == "vj" else [])
                + ([(".ai" if k == "calendar" else ".psd")] if route == "Adobe" else [])
            )
            for suffix in suffixes:
                check(
                    (out / route / (k + suffix)).is_file(),
                    "缺少产物 " + route + " " + k + suffix,
                )
    for png in sorted(list(out.glob("*/*.png")) + list(out.glob("*/*.jpg"))):
        im = Image.open(png)
        k = png.stem
        expected = {
            "jump": (800, 500),
            "intro": (750, 1461),
            "vj": (3432, 1456),
            "calendar": (750, max(1000, 426 + 287 * len(rows))),
        }
        if k in expected:
            check(im.size == expected[k], f"尺寸异常 {png}")
        if k in ("jump", "intro"):
            check("A" in im.getbands() and im.getpixel((0, 0))[-1] == 0, "透明度异常")
        if k in ("intro", "vj"):
            qr = im.crop(
                (10, 1045, 166, 1201) if k == "intro" else (2970, 888, 3308, 1226)
            )
            check(decode(qr) == decoded, "成图二维码不符 " + str(png))
        checks.append(
            str(png.relative_to(out))
            + " "
            + str(im.size)
            + (" 码值一致" if k in ("intro", "vj") else "")
        )
    (out / "校验.txt").write_text(
        ("虚构样例，禁止发布\n" if any(r.get("demo") for r in rows) else "")
        + venue
        + "\n"
        + "\n".join(checks)
    )
    (out / "待校验.txt").unlink()
    print("\n".join(checks))


if __name__ == "__main__":
    main()
