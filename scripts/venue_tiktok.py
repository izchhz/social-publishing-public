"""Run the upstream TikTok client with the selected venue's session."""

import argparse
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import conf


async def main():
    parser = argparse.ArgumentParser(
        prog="social venue VENUE tiktok", description=__doc__
    )
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("login", help="Open the TikTok sign-in window")
    actions.add_parser("check", help="Validate the saved session")
    upload = actions.add_parser("upload-video")
    upload.add_argument("--file", type=Path, required=True)
    upload.add_argument("--title", required=True)
    upload.add_argument("--tags", default="")
    upload.add_argument(
        "--schedule", type=lambda value: datetime.strptime(value, "%Y-%m-%d %H:%M")
    )
    args = parser.parse_args()

    account = (
        conf.BASE_DIR / "cookies" / "tk_uploader" / f"{os.environ['SOCIAL_VENUE']}.json"
    )
    account.parent.mkdir(parents=True, exist_ok=True)
    if args.action == "login":
        conf.LOCAL_CHROME_HEADLESS = False
    from uploader.tk_uploader.main_chrome import TiktokVideo, tiktok_setup

    if args.action == "login":
        await tiktok_setup(str(account), handle=True)
    if not account.is_file() or not await tiktok_setup(str(account), handle=False):
        parser.exit(1, "TikTok login is required for this venue\n")
    if args.action == "upload-video":
        if not args.file.is_file():
            parser.error("video file does not exist")
        if args.schedule and args.schedule <= datetime.now():
            parser.error("the scheduled time must be in the future")
        tags = [tag.strip().lstrip("#") for tag in args.tags.split(",") if tag.strip()]
        await TiktokVideo(
            args.title, str(args.file), tags, args.schedule or 0, str(account)
        ).main()
    else:
        print("TikTok session accepted by the upstream check")


if __name__ == "__main__":
    asyncio.run(main())
