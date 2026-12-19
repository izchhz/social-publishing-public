"""Open the official dashboard in the matching venue context."""

import argparse
import os
import time
from pathlib import Path
from urllib.parse import urlsplit

from patchright.sync_api import Error, sync_playwright

DASHBOARDS = {
    "wechat": "https://mp.weixin.qq.com/",
    "xiaohongshu": "https://creator.xiaohongshu.com/new/note-manager",
    "douyin": "https://creator.douyin.com/creator-micro/home",
    "tencent": "https://channels.weixin.qq.com/platform/post/list",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=DASHBOARDS)
    parser.add_argument(
        "--verify", action="store_true", help="Verify the visible profile and close"
    )
    args = parser.parse_args()
    venue = os.environ["SOCIAL_VENUE"]
    if venue not in {"main", "studio"} or (
        args.platform == "douyin" and venue != "main"
    ):
        parser.error("Invalid destination")
    url = DASHBOARDS[args.platform]
    expected = os.environ.get("EXPECTED_ACCOUNT", "")
    if args.verify and not expected:
        parser.error(f"请先在目标场地的 .env 设置 {args.platform.upper()}_NAME")
    profile = Path(os.environ["SOCIAL_RUNTIME"]) / "venues" / venue / "uploader"
    state = profile / "cookies" / f"{args.platform}_{venue}.json"
    if not state.is_file():
        raise SystemExit("缺少登录，请用对应场地的 login 命令。")
    print(venue, args.platform, flush=True)
    with sync_playwright() as pw:
        channel = "chrome" if args.platform == "tencent" else "chromium"
        browser = pw.chromium.launch(headless=args.verify, channel=channel)
        context = browser.new_context(
            storage_state=state, locale="zh-CN", viewport={"width": 1440, "height": 930}
        )
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=45000)
        if args.verify:
            account = page.get_by_text(expected, exact=args.platform != "douyin").first
            account.wait_for(state="visible", timeout=18000)
            if (
                urlsplit(page.url).hostname != urlsplit(url).hostname
                or "login" in urlsplit(page.url).path
            ):
                raise SystemExit("请核对平台登录。")
            print("已在后台找到目标名称或账号，请在发布前复核头像和身份。")
        else:
            print("请核对页面右上角的账号。关闭窗口后结束。", flush=True)
            while browser.is_connected() and context.pages:
                try:
                    context.pages[0].wait_for_timeout(600)
                except Error:
                    time.sleep(0.2)
        browser.close()


if __name__ == "__main__":
    try:
        main()
    except Error:
        raise SystemExit(
            "页面关闭或未能核对账号，请检查浏览器、网络和平台登录。"
        ) from None
