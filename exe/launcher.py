"""Outworld Devourer — Windows .exe-ийн эхлэх цэг (PyInstaller, exe/build.py).

- Тоглолтын log, профайл: %APPDATA%/OutworldDevourer/logs (exe-ийн хавтас бичигдэхгүй байж болно)
- Ахиц, тохиргоо: %APPDATA%/OutworldDevourer/save.json, settings.json (game/campaign.py, settings.py)
- --windowed үед консол байхгүй тул stdout/stderr-ийг stderr.log-д бичнэ
- Алдаа гарвал crash.log-д бичиж, Windows-ийн цонхоор мэдэгдэнэ

Энэ файл exe-д ганцаараа (багцын гадна) ажилладаг тул game/ болон exe/-ээс импортлохгүй
(зөвхөн game.app.main-ийг дуудна).
"""

import os
import sys
import time
import traceback

APP_DIR_NAME = "OutworldDevourer"


def data_dir() -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(base, APP_DIR_NAME)
    os.makedirs(path, exist_ok=True)
    return path


def build_argv(argv: list, data: str) -> list:
    """Тоглоомын аргумент: --log-dir өгөөгүй бол %APPDATA%/OutworldDevourer/logs."""
    if any(a == "--log-dir" or a.startswith("--log-dir=") for a in argv):
        return list(argv)
    return ["--log-dir", os.path.join(data, "logs")] + list(argv)


def write_crash(data: str) -> str:
    path = os.path.join(data, "crash.log")
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"\n=== {time.strftime('%Y-%m-%d %H:%M:%S')} ===\n")
        traceback.print_exc(file=f)
    return path


def run() -> int:
    data = data_dir()
    if sys.stderr is None:          # --windowed: консолгүй үед stdout/stderr-ийг файлд
        sys.stderr = open(os.path.join(data, "stderr.log"), "w", encoding="utf-8", buffering=1)
    if sys.stdout is None:
        sys.stdout = sys.stderr
    try:
        from game.app import main
        return main(build_argv(sys.argv[1:], data))
    except SystemExit:
        raise
    except BaseException:
        path = write_crash(data)
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(
                None, f"Алдаа гарлаа. Дэлгэрэнгүйг энэ файлаас харна уу:\n{path}",
                "Outworld Devourer", 0x10)
        except Exception:
            pass
        return 1


if __name__ == "__main__":
    sys.exit(run())
