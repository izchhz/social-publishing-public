"""Run SAU with a private working and storage directory for the selected venue."""

import os
import runpy
import sys
from pathlib import Path

from venues import VENUES


def main():
    venue = os.environ.get("SOCIAL_VENUE")
    if venue not in VENUES:
        raise SystemExit("Select a venue before starting this uploader")
    runtime = Path(os.environ["SOCIAL_RUNTIME"]).resolve()
    source = runtime / "upstream" / "social-auto-upload"
    state = runtime / "venues" / venue / "uploader"
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    assets = state / "utils"
    try:
        assets.symlink_to(source / "utils", target_is_directory=True)
    except FileExistsError:
        if not assets.is_symlink() or assets.resolve() != (source / "utils").resolve():
            raise RuntimeError(f"Unexpected uploader assets path: {assets}")

    sys.path.insert(0, str(source))
    import conf

    # SAU uses BASE_DIR for account files and some tools resolve paths from cwd.
    conf.BASE_DIR = state
    os.chdir(state)
    mode = sys.argv.pop(1)
    if mode == "sau":
        from sau_cli import main as cli_main

        return cli_main()
    if mode == "script":
        sys.argv.pop(0)
        script = sys.argv[0]
        runpy.run_path(script, run_name="__main__")
        return 0
    raise SystemExit(f"Unknown SAU mode: {mode}")


if __name__ == "__main__":
    raise SystemExit(main())
