#!/usr/bin/env python3
"""Build bootanimation.zip and a KernelSU installable module archive.

If ./frames contains at least one PNG, those frames are used. If it is empty
(or absent), the existing ./bootanim animation tree is used as the source.
Run from any directory: python -I build.py
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path
from typing import NoReturn

ROOT = Path(__file__).resolve().parent
FRAMES = ROOT / "frames"
STANDARD = ROOT / "bootanim"
MODULE = ROOT / "module"
ANIMATION_OUT = MODULE / "bootanimation.zip"
OVERLAY_PATHS = (
    MODULE / "product" / "media" / "bootanimation-back.zip",
    MODULE / "system" / "media" / "bootanimation-back.zip",
    MODULE / "data" / "system" / "theme" / "boots" / "bootanimation.zip",
)
MODULE_OUT = ROOT / "bootanim-fix-ksu.zip"
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def fail(message: str) -> NoReturn:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def frame_key(path: Path) -> tuple[int, str]:
    match = re.search(r"(\d+)(?=\.png$)", path.name, re.IGNORECASE)
    return (int(match.group(1)) if match else 1_000_000, path.name.casefold())


def png_frames(folder: Path) -> list[Path]:
    return sorted(
        (p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".png"),
        key=frame_key,
    )


def validate_png(path: Path) -> None:
    try:
        with path.open("rb") as stream:
            if stream.read(8) != PNG_SIG:
                fail(f"not a valid PNG (or empty placeholder): {path.relative_to(ROOT)}")
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")


def read_desc(path: Path) -> bytes:
    try:
        data = path.read_bytes()
    except OSError as exc:
        fail(f"cannot read descriptor {path}: {exc}")
        raise AssertionError("unreachable")
    text = data.decode("ascii", errors="replace")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        fail(f"empty animation descriptor: {path}")
    fields = lines[0].split()
    if len(fields) < 3:
        fail(f"first desc.txt line must be: WIDTH HEIGHT FPS ({path})")
    try:
        width, height, fps = map(int, fields[:3])
    except ValueError:
        fail(f"invalid width/height/fps in {path}")
        raise AssertionError("unreachable")
    if min(width, height, fps) <= 0:
        fail(f"width, height and fps must be positive in {path}")
    if not any(line.split()[-1] == "part0" for line in lines[1:] if line.split()):
        fail(f"desc.txt must contain a part0 playback line: {path}")
    return data if data.endswith(b"\n") else data + b"\n"


def main() -> None:
    if not MODULE.is_dir():
        fail("module/ folder is missing")
    if not (MODULE / "module.prop").is_file():
        fail("module/module.prop is missing")

    custom_frames = png_frames(FRAMES) if FRAMES.is_dir() else []
    if custom_frames:
        desc_path = STANDARD / "desc.txt"
        source_label = f"frames/ ({len(custom_frames)} PNG frames)"
    else:
        desc_path = STANDARD / "desc.txt"
        part0 = STANDARD / "part0"
        if not part0.is_dir():
            fail("frames/ is empty and bootanim/part0 is missing")
        custom_frames = png_frames(part0)
        if not custom_frames:
            fail("frames/ is empty and bootanim/part0 contains no PNG frames")
        source_label = f"bootanim/part0 ({len(custom_frames)} PNG frames)"

    if not desc_path.is_file():
        fail(f"missing descriptor: {desc_path.relative_to(ROOT)}")
    desc = read_desc(desc_path)
    for frame in custom_frames:
        validate_png(frame)

    ANIMATION_OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ANIMATION_OUT, "w") as archive:
        archive.writestr("desc.txt", desc, compress_type=zipfile.ZIP_STORED)
        for index, frame in enumerate(custom_frames):
            archive.writestr(
                f"part0/{index:05d}.png",
                frame.read_bytes(),
                compress_type=zipfile.ZIP_STORED,
            )

    for overlay_path in OVERLAY_PATHS:
        overlay_path.parent.mkdir(parents=True, exist_ok=True)
        overlay_path.write_bytes(ANIMATION_OUT.read_bytes())

    with zipfile.ZipFile(ANIMATION_OUT, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            fail(f"built animation archive failed validation at {bad_member}")

    if MODULE_OUT.exists():
        MODULE_OUT.unlink()
    with zipfile.ZipFile(MODULE_OUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(MODULE.rglob("*")):
            if not path.is_file():
                continue
            name = path.relative_to(MODULE).as_posix()
            compression = zipfile.ZIP_STORED if name == "bootanimation.zip" else zipfile.ZIP_DEFLATED
            archive.write(path, name, compress_type=compression)

    with zipfile.ZipFile(MODULE_OUT, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            fail(f"built module archive failed validation at {bad_member}")
        names = set(archive.namelist())
        for required in (
            "module.prop",
            "bootanimation.zip",
            "product/media/bootanimation-back.zip",
            "system/media/bootanimation-back.zip",
            "data/system/theme/boots/bootanimation.zip",
            "post-fs-data.sh",
            "service.sh",
        ):
            if required not in names:
                fail(f"built module is missing {required}")

    print(f"Animation source: {source_label}")
    print(f"Frames: {len(custom_frames)}")
    print(f"Built animation: {ANIMATION_OUT.relative_to(ROOT)} ({ANIMATION_OUT.stat().st_size} bytes)")
    print(f"Built KSU module: {MODULE_OUT.relative_to(ROOT)} ({MODULE_OUT.stat().st_size} bytes)")
    print("Both ZIP archives passed integrity checks.")


if __name__ == "__main__":
    main()
