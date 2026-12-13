"""Dolphin service menu helper for linking a picked local file."""

import errno
import json
import os
import stat
import subprocess
import sys
import tempfile
from contextlib import suppress
from pathlib import Path


def pick_source(path, selection):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("Pick a regular file.")

    selection.parent.mkdir(mode=0o700, exist_ok=True)
    # Replace the whole record so two Dolphin windows never read a partial pick.
    with tempfile.TemporaryDirectory(dir=selection.parent) as temporary:
        pending = Path(temporary) / selection.name
        pending.write_text(json.dumps([str(path), info.st_dev, info.st_ino]), encoding="utf-8")
        pending.replace(selection)
    return f"Picked source:\n{path}"


def create_link(action, destination, selection):
    try:
        saved = selection.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ValueError("Right-click a file and choose Pick source first.") from None

    try:
        source_path, device, inode = json.loads(saved)
        source = Path(source_path)
    except (ValueError, TypeError):
        raise ValueError("Pick the source again. The saved selection is unreadable.") from None

    try:
        info = source.lstat()
    except (FileNotFoundError, NotADirectoryError):
        raise ValueError(f"The picked file is no longer at this path. Pick it again.\n{source}") from None

    if not stat.S_ISREG(info.st_mode) or (info.st_dev, info.st_ino) != (device, inode):
        raise ValueError(f"The picked file was replaced. Pick it again.\n{source}")
    if not destination.is_dir():
        raise ValueError("Right-click a destination folder or blank space inside it.")

    link = destination / source.name
    try:
        if action == "hardlink":
            os.link(source, link, follow_symlinks=False)
        else:
            link.symlink_to(source)
    except FileExistsError:
        raise ValueError(f"This name is already in use:\n{link}") from None
    except OSError as error:
        if action == "hardlink" and error.errno == errno.EXDEV:
            raise ValueError("A hard link needs the same mounted filesystem. Choose Symlink to link across filesystems.") from None
        raise

    kind = "hard link" if action == "hardlink" else "symlink"
    return f"Created {kind}:\n{link}"


def main():
    dialog = ["kdialog", "--title", "Dolphin Links"]
    try:
        runtime_dir = os.environ.get("XDG_RUNTIME_DIR")
        if not runtime_dir:
            raise ValueError("The desktop session did not provide a directory for saving the selection.")
        selection = Path(runtime_dir) / "dolphin-link" / "source.json"

        action = sys.argv[1] if len(sys.argv) > 1 else None
        if action == "pick":
            # A new pick supersedes the old one even if Dolphin passes an invalid path.
            with suppress(FileNotFoundError):
                selection.unlink()

        if len(sys.argv) != 3 or action not in {"pick", "hardlink", "symlink"}:
            raise ValueError("Dolphin did not provide one source file or destination folder. Try right-clicking the item directly.")
        path = Path(sys.argv[2])
        if not path.is_absolute():
            raise ValueError("Choose a local file or folder in Dolphin.")
        if action == "pick":
            message = pick_source(path, selection)
        else:
            message = create_link(action, path, selection)
    except (OSError, ValueError) as error:
        subprocess.run([*dialog, "--error", str(error)], check=False)
        return 1

    subprocess.run([*dialog, "--passivepopup", message, "5"], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
