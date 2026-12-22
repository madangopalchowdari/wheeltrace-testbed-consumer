"""Derive the damaged inputs from the real ones. The originals are never changed.

A derived snapshot is marked as synthetic, because PyPI never gave that answer.
"""

import json
import re
from pathlib import Path

LOCKS, SNAPSHOTS = Path("locks"), Path("snapshots")
ONE_WHEEL = "cryptography-44.0.0-cp39-abi3-manylinux_2_28_x86_64.whl"


def lock(folder: str, text: str, name: str = "uv.lock") -> None:
    path = Path("derived") / folder / name
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")


def without(pattern: str, text: str) -> str:
    changed = re.sub(pattern, "", text)
    assert changed != text, "the pattern no longer matches, so the case would prove nothing"
    return changed


def main() -> None:
    complete = (LOCKS / "complete" / "uv.lock").read_text("utf-8")

    # What uv would have written during the upload if nobody had set a cutoff.
    during = (LOCKS / "during-upload" / "uv.lock").read_text("utf-8")
    lock("stale", without(r"\[options\]\nexclude-newer = .*\n\n", during))

    # Several cryptography wheels fit the target. Keep one.
    others = (
        rf"    \{{ url = \"[^\"]*/cryptography-44(?![^\"]*{re.escape(ONE_WHEEL[15:])}).*whl\".*\n"
    )
    lock("one-wheel", without(others, complete))

    lock("future", complete.replace("revision = ", "revision = 9", 1))
    pylock = (LOCKS / "pylock.toml").read_text("utf-8")
    lock("pylock-short", without(r".*greenlet-3.*musllinux.*aarch64.*\n", pylock), "pylock.toml")

    snapshot = json.loads((SNAPSHOTS / "cryptography.json").read_text("utf-8"))
    snapshot["origin"] = "synthetic"
    [item] = [
        item
        for item in snapshot["registry"]["observations"][0]["files"]
        if item["filename"] == ONE_WHEEL
    ]
    item["yanked"] = True
    Path("derived/cryptography-yanked.json").write_text(json.dumps(snapshot), encoding="utf-8")


if __name__ == "__main__":
    main()
