"""Check the ten venue destinations once. Print only non-sensitive outcomes."""

import json
import os
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

launcher = Path(__file__).with_name("social")
targets = {
    "main": ["xiaohongshu", "wechat", "instagram", "threads", "douyin", "tencent"],
    "studio": ["xiaohongshu", "wechat", "instagram", "tencent"],
}


def check(venue, platform):
    publora = platform in {"instagram", "threads"}
    profile = Path(os.environ["SOCIAL_RUNTIME"]) / "venues" / venue
    expected = dotenv_values(profile / ".env", interpolate=False).get(
        platform.upper() + "_NAME"
    )
    if not expected:
        return "未设置核验名称"
    args = [platform, "check"] if publora else ["open", platform, "--verify"]
    try:
        result = subprocess.run(
            [launcher, "venue", venue, *args],
            text=True,
            check=False,
            capture_output=True,
            timeout=90,
        )
        if result.returncode:
            return "需复核登录或网络"
        if publora:
            data = json.loads(result.stdout)
            if data.get("username") != expected or data.get("status") != "ok":
                return "账号或授权不符"
        return "检查通过"
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return "检查未完成"


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("Usage: social check-accounts")
    failed = False
    for venue, platforms in targets.items():
        for platform in platforms:
            status = check(venue, platform)
            print(venue, platform, status, flush=True)
            if status != "检查通过":
                failed = True
    raise SystemExit(int(failed))
