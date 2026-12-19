"""Route content and platform sessions to the selected venue."""

import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path

VENUES = {"main": "主场地", "studio": "分场地"}
SHARED_VENUE = "main"
CREDENTIALS = (
    "PUBLORA_API_KEY",
    "THREADS_PLATFORM_ID",
    "INSTAGRAM_PLATFORM_ID",
    "APIFY_TOKEN",
    "PIXFARO_TOKEN",
    "PIXFARO_API_KEY",
)


def fixed_options(parser, arguments, *names):
    for argument in arguments:
        option = argument.split("=", 1)[0]
        if option == "--" or (
            option.startswith("--") and any(name.startswith(option) for name in names)
        ):
            parser.error(f"{option} is managed by the venue profile")


def save_draft(parser, venue_dir, arguments):
    save = argparse.ArgumentParser(prog=f"{parser.prog} {venue_dir.name} draft")
    save.add_argument("slug", help="A stable name for all versions of the same draft")
    save.add_argument("--file", type=Path, required=True)
    args = save.parse_args(arguments)
    if not re.fullmatch(r"[\w-]{1,80}", args.slug):
        save.error("use letters, digits, underscores or hyphens for the draft name")
    if args.file.suffix.lower() not in {".txt", ".md"}:
        save.error("use a UTF-8 .txt or .md source file")
    text = args.file.read_text(encoding="utf-8")
    if not text.strip():
        save.error("the draft is empty")
    draft_dir = venue_dir / "drafts" / args.slug
    draft_dir.mkdir(parents=True, exist_ok=True)
    revision = datetime.now().astimezone().strftime("%Y%m%dT%H%M%S-%f")
    destination = draft_dir / (revision + args.file.suffix.lower())
    with destination.open("x", encoding="utf-8") as draft:
        draft.write(text)
    print(destination)


def main():
    from dotenv import dotenv_values

    parser = argparse.ArgumentParser(prog="social venue", description=__doc__)
    parser.add_argument("venue", choices=VENUES)
    parser.add_argument(
        "command",
        choices=(
            "status",
            "draft",
            "open",
            "sau",
            "threads",
            "instagram",
            "threads-memory",
            "tiktok",
        ),
    )
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    launch = str(Path(__file__).with_name("social"))
    runtime = Path(os.environ["SOCIAL_RUNTIME"])
    profiles = runtime / "venues"
    venue_dir = profiles / args.venue
    profiles_by_venue = {
        name: dotenv_values(profiles / name / ".env", interpolate=False)
        for name in VENUES
    }
    values = profiles_by_venue[args.venue]
    primary_values = profiles_by_venue[SHARED_VENUE]
    environment = {**os.environ, "SOCIAL_VENUE": args.venue}

    if args.command == "status":
        if args.args:
            parser.error("status takes no arguments")
        cookies = venue_dir / "uploader" / "cookies"
        sessions = sorted(
            p.stem.rsplit("_", 1)[0] for p in cookies.glob(f"*_{args.venue}.json")
        )
        if (cookies / "tk_uploader" / f"{args.venue}.json").is_file():
            sessions.append("tiktok")
        print(f"{VENUES[args.venue]} [{args.venue}]")
        print(f"Profile: {venue_dir / 'profile.md'}")
        print(f"Drafts: {venue_dir / 'drafts'}")
        print(f"Session directory: {cookies}")
        print("Saved sessions (run check to validate):", ", ".join(sessions) or "none")
        douyin_session = (
            profiles
            / SHARED_VENUE
            / "uploader"
            / "cookies"
            / f"douyin_{SHARED_VENUE}.json"
        )
        print(
            f"Douyin destination: {VENUES[SHARED_VENUE]}",
            "(session saved)" if douyin_session.is_file() else "(login required)",
        )
        print(
            f"Threads destination: {VENUES[SHARED_VENUE]}",
            "(bound)" if primary_values.get("THREADS_PLATFORM_ID") else "(unbound)",
        )
        print(
            "Instagram account configured:",
            "yes" if values.get("INSTAGRAM_PLATFORM_ID") else "no",
        )
        return
    if args.command == "draft":
        save_draft(parser, venue_dir, args.args)
        return
    if args.command == "open":
        platforms = [arg for arg in args.args if not arg.startswith("-")]
        if platforms:
            platform = platforms[0]
            destination = SHARED_VENUE if platform == "douyin" else args.venue
            environment["SOCIAL_VENUE"] = destination
            profile = profiles_by_venue[destination]
            environment["EXPECTED_ACCOUNT"] = profile.get(platform.upper() + "_NAME") or ""
        python = runtime / "venv/bin/python"
        os.execve(
            python,
            [str(python), str(Path(__file__).with_name("creator.py")), *args.args],
            environment,
        )
    if args.command == "sau":
        if len(args.args) < 2:
            parser.error("give the platform followed by its action")
        platform, action, *options = args.args
        if platform == "article":
            os.execve(launch, [launch, "sau", *args.args], environment)
        fixed_options(parser, options, "--account")
        publishing_venue = SHARED_VENUE if platform == "douyin" else args.venue
        environment["SOCIAL_VENUE"] = publishing_venue
        scope = [platform, action, "--account", publishing_venue]
        if platform == "facebook-page":
            fixed_options(parser, options, "--page", "--page-id")
            if action.startswith("upload-"):
                page = values.get("FACEBOOK_PAGE")
                if not page and "--help" not in options and "-h" not in options:
                    parser.error(f"set FACEBOOK_PAGE in {venue_dir / '.env'}")
                if page:
                    scope.extend(["--page", page])
        os.execve(launch, [launch, "sau", *scope, *options], environment)
    if args.command == "tiktok":
        os.execve(
            launch,
            [
                launch,
                "sau-python",
                str(Path(__file__).with_name("venue_tiktok.py")),
                *args.args,
            ],
            environment,
        )

    if args.command in {"threads", "instagram"}:
        fixed_options(parser, args.args, "--account")
        target = primary_values if args.command == "threads" else values
        if args.command == "instagram":
            primary_ig = primary_values.get("INSTAGRAM_PLATFORM_ID")
            studio_ig = profiles_by_venue["studio"].get("INSTAGRAM_PLATFORM_ID")
            if primary_ig and studio_ig and primary_ig == studio_ig:
                parser.error("both venues are mapped to the same Instagram account")
        environment.update({key: target.get(key) or "" for key in CREDENTIALS})
        environment["PUBLORA_API_KEY"] = (
            target.get("PUBLORA_API_KEY") or primary_values.get("PUBLORA_API_KEY") or ""
        )
    os.execve(launch, [launch, args.command, *args.args], environment)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        raise SystemExit(1)
