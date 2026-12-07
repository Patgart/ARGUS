# SPDX-License-Identifier: AGPL-3.0-only
import os
import sys
from pathlib import Path
from urllib.request import urlopen


def main() -> None:
    if sys.argv[1:] == ["ready"]:
        with urlopen("http://127.0.0.1:8000/api/v1/ready", timeout=4) as response:  # noqa: S310
            if response.status != 200:
                raise SystemExit(1)
    elif sys.argv[1:] == ["scheduler"]:
        # Beat owns this pidfile in its private container tmpfs.
        pid = int(Path("/tmp/beat.pid").read_text())  # noqa: S108
        if pid <= 1:
            raise SystemExit(1)
        os.kill(pid, 0)
    else:
        raise SystemExit("usage: python -m argus.probe ready|scheduler")


if __name__ == "__main__":
    main()
