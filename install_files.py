"""File ownership checks for install.sh. Never remove a whole destination tree."""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FOLDERS = ("scripts", "styles", "skills")
MARKER = ".video-edit-lab-files.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    files = {"SKILL.md": ROOT / "skills/video-edit-lab/SKILL.md"}
    for folder in FOLDERS:
        for file in (ROOT / folder).rglob("*"):
            if file.is_file() and not file.is_symlink() and "__pycache__" not in file.parts:
                files[file.relative_to(ROOT).as_posix()] = file
    return files


def replace_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        staged = Path(folder) / "payload"
        shutil.copy2(source, staged)
        os.replace(staged, target)


def update(dest, uninstall=False):
    dest = dest.expanduser()
    if dest.is_symlink():
        raise ValueError("Choose a real destination directory, not a symlink.")
    dest = dest.resolve()
    if dest == ROOT or dest in ROOT.parents or any(dest.is_relative_to(ROOT / name) for name in FOLDERS):
        raise ValueError("Choose a destination separate from the source files.")
    if uninstall and not dest.exists():
        return
    marker = dest / MARKER
    if marker.is_symlink():
        raise ValueError("The install manifest must be a regular file.")
    files = sources()
    old = {}
    legacy = False
    preserve = []
    if marker.exists():
        old = json.loads(marker.read_text(encoding="utf-8"))
        if not isinstance(old, dict):
            raise ValueError("Invalid installation manifest.")
    elif any((dest / name).exists() for name in (*FOLDERS, "SKILL.md")):
        entry = dest / "SKILL.md"
        if (
            not entry.is_file()
            or entry.is_symlink()
            or "name: video-edit-lab" not in entry.read_text(encoding="utf-8").splitlines()[:5]
        ):
            raise ValueError("Unrecognized destination. Choose a dedicated Video Edit Lab directory.")
        legacy = True
        # Legacy installers kept no manifest. Only assume ownership of identical files.
        old = {name: digest(src) for name, src in files.items()}
    elif uninstall:
        return

    targets = {}
    for name in set(files) | set(old):
        rel = Path(name)
        if (
            rel.is_absolute()
            or rel.drive
            or ".." in rel.parts
            or rel.as_posix() != name
            or (name != "SKILL.md" and (len(rel.parts) < 2 or rel.parts[0] not in FOLDERS))
        ):
            raise ValueError("Invalid path in installation manifest.")
        target = dest / rel
        if target.is_symlink() or target.resolve() != target or (target.exists() and not target.is_file()):
            raise ValueError(f"Refusing to replace a linked or non-file path: {target}")
        if target.exists() and digest(target) != old.get(name):
            if uninstall or name not in files:
                print(f"[KEEP] {target}")
                continue
            if digest(files[name]) != digest(target):
                if legacy:
                    preserve.append(name)
                    targets[name] = target
                    continue
                raise ValueError(f"Local file differs. Keep it and install into a fresh directory: {target}")
        targets[name] = target

    if preserve:
        with tempfile.NamedTemporaryFile(
            dir=dest.parent, prefix=".video-edit-lab-preserved-", suffix=".zip", delete=False
        ) as backup:
            with zipfile.ZipFile(backup, "w") as archive:
                for name in sorted(preserve):
                    archive.write(targets[name], name)
        print(f"[BACKUP] Differing legacy files saved to {backup.name}")
    if not uninstall:
        for name, src in files.items():
            replace_file(src, targets[name])
        with tempfile.TemporaryDirectory(dir=dest) as folder:
            tmp = Path(folder) / MARKER
            tmp.write_text(
                json.dumps({k: digest(v) for k, v in files.items()}, sort_keys=True), encoding="utf-8"
            )
            os.replace(tmp, marker)
    else:
        marker.unlink(missing_ok=True)
    for name, target in targets.items():
        if (
            name in old
            and (uninstall or name not in files)
            and target.is_file()
            and digest(target) == old[name]
        ):
            target.unlink()
            folder = target.parent
            while folder != dest and not any(folder.iterdir()):
                folder.rmdir()
                folder = folder.parent
    if uninstall and dest.is_dir() and not any(dest.iterdir()):
        dest.rmdir()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("install", "uninstall"):
        sys.exit("Run install.sh to select a destination.")
    try:
        update(Path(sys.argv[2]), sys.argv[1] == "uninstall")
    except (ValueError, OSError) as exc:
        sys.exit(f"Installation stopped. {exc}")
