#!/usr/bin/env python3
"""Копирует PNG из указанного файла. Без --source берёт последние N снимков
Claude in Chrome (zoom с save_to_disk) по порядку съёмки."""

import argparse
import glob
import os
import shutil
import struct
import sys
import tempfile

import rp_cli


def png_size(path):
    """Ширина и высота из заголовка PNG (чанк IHDR сразу после сигнатуры)."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def temp_dirs():
    """Где расширение оставляет снимки: системная временная папка (+ папки пользователей macOS в /var/folders)."""
    dirs = {tempfile.gettempdir(), "/tmp"}
    dirs.update(glob.glob("/var/folders/*/*/T"))
    for var in ("TMPDIR", "TEMP", "TMP"):
        if os.environ.get(var):
            dirs.add(os.environ[var])
    return dirs


def latest_shots(count):
    shots = set()
    for tmp in temp_dirs():
        shots.update(glob.glob(os.path.join(tmp, "claude-chrome-screenshots-*", "*.png")))
    if len(shots) < count:
        sys.exit(f"нашлось {len(shots)} снимков, нужно {count}")
    return sorted(shots, key=os.path.getmtime)[-count:]


if __name__ == "__main__":
    rp_cli.utf8_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", help="путь к PNG из браузера")
    parser.add_argument("dest", nargs="+", help="куда записать снимок")
    args = parser.parse_args()
    if args.source and len(args.dest) != 1:
        parser.error("для --source укажите один путь назначения")
    shots = [args.source] if args.source else latest_shots(len(args.dest))
    for src, dst in zip(shots, args.dest):
        size = png_size(src)
        if not size:
            sys.exit(f"{src}: нет заголовка PNG")
        os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
        if not os.path.exists(dst) or not os.path.samefile(src, dst):
            shutil.copyfile(src, dst)
        print(f"{os.path.basename(src)} → {dst} ({size[0]}×{size[1]})")
