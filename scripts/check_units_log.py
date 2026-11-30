r"""Development helper: reads the game log and says whether the multiple units were put in the catalog.

Usage: python scripts/check_units_log.py [LOG]
The log is `...\3493540\local\crash_dump\stdout.txt` of the most recently used Steam account unless given.
Looks at the lines the mod writes: `ARCHIPELAGO catalog multiple units: N` and `ARCHIPELAGO multiple units failed: ...`.
"""
import re
import sys
from pathlib import Path

STEAM_ROOT = Path(r"C:\Program Files (x86)\Steam")
TF3_APP_ID = "3493540"
BASE_GAME_UNITS = 13  # the multiple units of the base game; the Deluxe DLC adds one more


def default_log(steam_root: Path = STEAM_ROOT) -> Path | None:
    logs = list((steam_root / "userdata").glob(f"*/{TF3_APP_ID}/local/crash_dump/stdout.txt"))
    return max(logs, key=lambda path: path.stat().st_mtime) if logs else None


def check(text: str) -> tuple[bool, list[str]]:
    """(ok, messages) from the text of the log: only the last game session in it counts."""
    session = text.split("ARCHIPELAGO catalog multiple units:")
    if len(session) < 2:
        failed = re.findall(r"ARCHIPELAGO multiple units failed: (.*)", text)
        return False, [f"multiple units failed: {failed[-1]}" if failed else "no 'catalog multiple units' line: the catalog was not built, or this is the old mod"]
    count = int(re.match(r"\s*(\d+)", session[-1]).group(1))
    messages = [f"{count} multiple units in the catalog"]
    failed = re.findall(r"ARCHIPELAGO multiple units failed: (.*)", session[-1])
    if failed:
        messages.append(f"multiple units failed: {failed[-1]}")
    if count < BASE_GAME_UNITS:
        messages.append(f"expected at least {BASE_GAME_UNITS} (14 with the Deluxe DLC)")
    return count >= BASE_GAME_UNITS and not failed, messages


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_log()
    if path is None or not path.is_file():
        print("log not found: pass its path", file=sys.stderr)
        return 2
    ok, messages = check(path.read_text(encoding="utf-8", errors="replace"))
    print(("OK  " if ok else "FAIL ") + path.name + ": " + "; ".join(messages))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
