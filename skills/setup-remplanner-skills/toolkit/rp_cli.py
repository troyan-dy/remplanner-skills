"""Общее поведение команд в терминале и при запуске из агента."""

import glob
import os
import sys


def utf8_output():
    # В Windows вывод в канал агента часто идёт в cp1251, где нет символов → и ✗.
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def plan_paths(args):
    """PowerShell и запуск без оболочки передают маски как обычные аргументы."""
    paths = []
    for arg in args:
        if os.path.isfile(arg) or not glob.has_magic(arg):
            paths.append(arg)
            continue
        matches = sorted(glob.glob(arg))
        if not matches:
            raise SystemExit(f"нет планов по маске {arg}")
        paths.extend(matches)
    return paths
