"""Build a new local runtime from pinned upstream revisions."""

import os
import sys
from pathlib import Path
from shutil import copyfile, which
from subprocess import run

assets = Path(__file__).resolve().parents[1] / "assets"
root = Path(os.environ["SOCIAL_RUNTIME"]).expanduser().resolve()


def install_python(name, requirements, source=None):
    env = root / name
    python = env / "bin/python"
    if not python.exists():
        run(["uv", "venv", "--python", "3.11", env], check=True)
    args = ["uv", "pip", "install", "--python", python, "-r", requirements]
    if source:
        args.extend(["-e", source])
    run(args, check=True)


def fetch_source(name, owner, revision):
    dest = root / "upstream" / name
    dest.mkdir(parents=True, exist_ok=True)
    if not (dest / ".git").exists():
        run(["git", "init", "-q", dest], check=True)

    def git(*args):
        run(["git", "-C", dest, *args], check=True)

    head = run(
        ["git", "-C", dest, "rev-parse", "--verify", "HEAD"],
        text=True,
        check=False,
        capture_output=True,
    )
    if head.stdout.strip() != revision:
        git(
            "fetch",
            "--depth=1",
            "https://github.com/" + owner + "/" + name + ".git",
            revision,
        )
        git("checkout", "--detach", revision)
    if name == "social-auto-upload":
        patch = assets / "wechat.patch"
        applied = run(
            ["git", "-C", dest, "apply", "--reverse", "--check", patch],
            check=False,
            capture_output=True,
        )
        if applied.returncode:
            git("apply", patch)


def main():
    if len(sys.argv) != 1:
        raise SystemExit("Usage: social setup   (new runtime only)")
    for tool in ["git", "uv", "node", "npm"]:
        if not which(tool):
            raise SystemExit("Missing executable: " + tool)
    if root == assets.parent or assets.parent in root.parents:
        raise SystemExit("Choose a private runtime outside the skill directory")
    marker = root / ".setup-in-progress"
    if not marker.is_file():
        if root.exists() and any(root.iterdir()):
            raise SystemExit(
                "Runtime already populated. Run social doctor or choose a fresh SOCIAL_PUBLIC_HOME."
            )
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        marker.touch(exist_ok=False)
    owners = {"threads-skills": "sergebulaev", "social-auto-upload": "dreammis"}
    for line in (assets / "versions.txt").read_text().splitlines():
        name, revision = line.split()
        fetch_source(name, owners[name], revision)
    uploader = root / "upstream/social-auto-upload"
    if not (uploader / "conf.py").exists():
        copyfile(uploader / "conf.example.py", uploader / "conf.py")
    (uploader / "cookies").mkdir(exist_ok=True)
    for venue in ["main", "studio"]:
        profile = root / "venues" / venue
        (profile / "uploader/cookies").mkdir(parents=True, exist_ok=True)
        if not (profile / "profile.md").exists():
            copyfile(assets / "profile.md", profile / "profile.md")
        if not (profile / ".env").exists():
            fields = [
                "INSTAGRAM_PLATFORM_ID=",
                "INSTAGRAM_NAME=",
                "XIAOHONGSHU_NAME=",
                "WECHAT_NAME=",
                "TENCENT_NAME=",
                "FACEBOOK_PAGE=",
            ]
            if venue == "main":
                fields.extend(
                    [
                        "THREADS_PLATFORM_ID=",
                        "THREADS_NAME=",
                        "DOUYIN_NAME=",
                        "PUBLORA_API_KEY=",
                    ]
                )
            (profile / ".env").write_text("\n".join(fields) + "\n")
    install_python("threads-venv", assets / "threads-venv.txt")
    install_python("venv", assets / "venv.txt", uploader)
    install_python("design-venv", assets / "design/src/requirements.txt")
    run(
        ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund"],
        cwd=uploader / "utils/article_renderer",
        check=True,
    )
    run(
        [root / "venv/bin/python", "-m", "playwright", "install", "chromium"],
        check=True,
    )
    launcher = Path(__file__).with_name("social")
    for venue in ["main", "studio"]:
        run([launcher, "venue", venue, "threads-memory", "init"], check=True)
    run([launcher, "doctor"], check=True)
    marker.unlink()


if __name__ == "__main__":
    main()
