# SPDX-License-Identifier: AGPL-3.0-only
import os
import sys
from pathlib import Path
from urllib.request import urlopen


def main() -> None:
    if sys.argv[1:] in (["live"], ["ready"]):
        # Container health uses liveness: a dependency outage must not mark the API unhealthy.
        route = "health" if sys.argv[1] == "live" else "ready"
        url = f"http://127.0.0.1:8000/api/v1/{route}"
        with urlopen(url, timeout=4) as response:  # noqa: S310
            if response.status != 200:
                raise SystemExit(1)
    elif sys.argv[1:] == ["scheduler"]:
        # Beat owns this pidfile in its private container tmpfs.
        pid = int(Path("/tmp/beat.pid").read_text())  # noqa: S108
        if pid <= 1:
            raise SystemExit(1)
        os.kill(pid, 0)
    else:
        raise SystemExit("usage: python -m argus.probe live|ready|scheduler")


if __name__ == "__main__":
    main()
