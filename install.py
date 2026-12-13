"""Install the helper and both Dolphin service menus for the current user."""

import os
import shutil
import sys
import tempfile
from pathlib import Path


def exec_argument(path: Path) -> str:
    # Desktop entries unescape backslashes before parsing the Exec command.
    value = str(path).replace("%", "%%")
    for character in ('\\', '"', '$', '`'):
        value = value.replace(character, '\\' + character)
    return '"' + value.replace('\\', '\\\\') + '"'


def install_file(target: Path, contents: str, mode: int) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        pending = Path(directory) / target.name
        pending.write_text(contents, encoding="utf-8")
        pending.chmod(mode)
        pending.replace(target)
    print(f"Installed {target}")


def main() -> None:
    if os.geteuid() == 0:
        sys.exit("Run this installer as your desktop user, without sudo.")
    if not shutil.which("kdialog"):
        sys.exit("Install KDialog first, then run this installer again.")

    source = Path(__file__).resolve().parent
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    if not data.is_absolute():
        sys.exit("XDG_DATA_HOME must be an absolute path.")

    helper = data / "dolphin-link/dolphin-link.py"
    menus = data / "kio/servicemenus"
    command = f"{exec_argument(Path(sys.executable))} {exec_argument(helper)}"
    install_file(helper, (source / helper.name).read_text(encoding="utf-8"), 0o644)
    for action in ("pick", "create"):
        name = f"dolphin-link-{action}.desktop"
        template = (source / f"{name}.in").read_text(encoding="utf-8")
        install_file(menus / name, template.replace("@COMMAND@", command), 0o755)


if __name__ == "__main__":
    main()
