"""Let uv write every lock and let WheelTrace capture the snapshots. Needs the network.

    WHEELTRACE=/path/to/wheeltrace python refresh_locks.py

Run it by hand and review the difference. Nothing here edits a lock.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
WHEELTRACE = os.environ.get("WHEELTRACE", "wheeltrace")
PROJECT = (HERE / "pyproject.toml").read_text("utf-8")
LINUX_ONLY = "environments = [\"sys_platform == 'linux' and platform_machine == 'x86_64'\"]\n"
# greenlet 3.1.1 was uploaded on 2024-09-20 from 17:07 to 18:21 UTC.
VARIANTS = {
    "complete": PROJECT,
    "linux-only": PROJECT + LINUX_ONLY,
    "python-313": PROJECT.replace(">=3.12", ">=3.13"),
    "during-upload": PROJECT.replace('"cryptography==44.0.0", ', "")
    + 'exclude-newer = "2024-09-20T17:40:00Z"\n',
}


def main() -> None:
    for name, text in VARIANTS.items():
        folder = HERE / "locks" / name
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as temporary:
            (Path(temporary) / "pyproject.toml").write_text(text, encoding="utf-8")
            subprocess.run(["uv", "lock", "--quiet"], cwd=temporary, check=True)
            shutil.copy(Path(temporary) / "uv.lock", folder / "uv.lock")
            if name == "complete":
                shutil.copy(folder / "uv.lock", HERE / "uv.lock")
                subprocess.run(
                    ["uv", "export", "--quiet", "--frozen", "--format", "pylock.toml",
                     "--no-header", "--output-file", HERE / "locks" / "pylock.toml"],
                    cwd=temporary, check=True, stdout=subprocess.DEVNULL)  # fmt: skip
    for project, version in (("cryptography", "44.0.0"), ("greenlet", "3.1.1")):
        subprocess.run(
            [WHEELTRACE, "capture", "--project", project, "--version-id", version, "--online",
             "--output", HERE / "snapshots" / f"{project}.json", "--force", "--quiet"],
            check=True)  # fmt: skip


if __name__ == "__main__":
    main()
