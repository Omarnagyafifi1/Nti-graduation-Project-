"""Create local development secrets from the template without overwriting .env."""

from pathlib import Path
import os
import secrets

ROOT = Path(__file__).resolve().parents[1]


def main():
    template = (ROOT / ".env.example").read_text(encoding="utf-8")
    output = []
    for line in template.splitlines():
        key, separator, value = line.partition("=")
        if separator and not value and key.endswith(("_PASSWORD", "_KEY")):
            line = key + "=" + secrets.token_hex(32)
        output.append(line)
    try:
        fd = os.open(ROOT / ".env", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise SystemExit("An existing .env was preserved. Check it against .env.example.")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(output) + "\n")
    print("Created .env for local development. Keep it private.")


if __name__ == "__main__":
    main()
