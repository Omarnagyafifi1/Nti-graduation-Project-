"""Check DNS and TCP from a job container. No database credentials or writes."""

import os
import socket
import sys


def main():
    failed = False
    for target in os.environ["CHECK_ENDPOINTS"].split(","):
        host, port = target.split(":")
        try:
            with socket.create_connection((host, int(port)), timeout=5):
                print(f"OK   {target}")
        except OSError as exc:
            failed = True
            print(f"FAIL {target}: {exc}", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
