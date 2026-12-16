"""Windows .exe гаргах (12/6 milestone): PyInstaller → дэлгэцгүй шалгалт → туршигчдад өгөх zip.

    python -m pip install -r exe/requirements-build.txt
    python -m exe.build                         # repo-ийн ai/-тай (байхгүй бол алдаа)
    python -m exe.build --ai path/to/folder     # ai/ багц агуулсан хавтас (merge-ээс өмнө)
    python -m exe.build --allow-no-ai           # ai/-гүй — түр босс (PlaceholderBoss)

Гаралт (build/exe/ — .gitignore-д орсон):
    build/exe/dist/OutworldDevourer.exe
    build/exe/OutworldDevourer-v<хувилбар>-windows.zip   (exe + УНШ_README.txt)
Хувилбар нь game.__version__-ээс. Эцэст нь zip-ийн SHA-256-г хэвлэнэ (release-ийн тайлбарт).

Шалгалт (--no-smoke-оор алгасна): exe-г SDL dummy driver-ээр, түр save/settings/log-той
300 кадр ажиллуулж, гарах код 0, log бичигдсэн, (ai/ багтсан бол) босс PlaceholderBoss биш
эсэхийг шалгана. Тоглогчийн жинхэнэ %APPDATA% файлуудад хүрэхгүй.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXE_DIR = REPO / "exe"
APP_NAME = "OutworldDevourer"
README_NAME = "УНШ_README.txt"
DEMO_BAT = '@echo off\r\nstart "" "%~dp0OutworldDevourer.exe" --demo\r\n'
SMOKE_FRAMES = 300


def game_version() -> str:
    ns: dict = {}
    for line in (REPO / "game" / "__init__.py").read_text(encoding="utf-8").splitlines():
        if line.startswith("__version__"):
            exec(line, ns)
    return ns.get("__version__", "0.0.0")


def find_ai(ai_arg) -> Path | None:
    """ai/ багцыг агуулсан хавтас (sys.path-д нэмэх) эсвэл None."""
    if ai_arg:
        root = Path(ai_arg).resolve()
        if root.name == "ai" and (root / "__init__.py").is_file():
            root = root.parent
        if not (root / "ai" / "__init__.py").is_file():
            raise SystemExit(f"--ai: {root} дотор ai/__init__.py алга")
        return root
    return REPO if (REPO / "ai" / "__init__.py").is_file() else None


def pyinstaller_cmd(out: Path, ai_root: Path | None, python: str = sys.executable) -> list:
    sep = ";" if os.name == "nt" else ":"
    cmd = [python, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
           "--name", APP_NAME, "--icon", str(EXE_DIR / "icon.ico"),
           "--paths", str(REPO),
           "--add-data", f"{REPO / 'game' / 'assets'}{sep}game/assets",
           "--collect-submodules", "game", "--collect-submodules", "learning",
           "--distpath", str(out / "dist"), "--workpath", str(out / "work"),
           "--specpath", str(out)]
    if ai_root is not None:
        if ai_root != REPO:
            cmd += ["--paths", str(ai_root)]
        cmd += ["--hidden-import", "ai", "--collect-submodules", "ai"]
    return cmd + [str(EXE_DIR / "launcher.py")]


def render_readme(version: str, date: str | None = None) -> str:
    text = (EXE_DIR / "README_TEST.txt").read_text(encoding="utf-8")
    return text.replace("{version}", version).replace(
        "{date}", date or datetime.date.today().isoformat())


def smoke_test(exe: Path, expect_ai: bool, frames: int = SMOKE_FRAMES) -> dict:
    """exe-г дэлгэцгүй ажиллуулж шалгана. Амжилтгүй бол RuntimeError."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                   OUTWORLD_SETTINGS=str(tmp / "settings.json"),
                   APPDATA=str(tmp / "appdata"))   # launcher-ийн stderr.log, crash.log энд
        cmd = [str(exe), "--skip-menu", "--frames", str(frames),
               "--log-dir", str(tmp / "logs"), "--save", str(tmp / "save.json")]
        proc = subprocess.run(cmd, env=env, timeout=180, capture_output=True)
        crash = tmp / "appdata" / "OutworldDevourer" / "crash.log"
        if proc.returncode != 0 or crash.exists():
            detail = crash.read_text(encoding="utf-8") if crash.exists() else ""
            raise RuntimeError(f"exe гарах код {proc.returncode}\n{detail}")
        return check_smoke_logs(tmp / "logs", expect_ai)


def check_smoke_logs(log_dir: Path, expect_ai: bool) -> dict:
    logs = sorted(Path(log_dir).glob("*.jsonl"))
    if not logs:
        raise RuntimeError("exe тоглолтын log бичсэнгүй")
    with open(logs[-1], encoding="utf-8") as f:
        start = json.loads(f.readline())
    meta = start.get("meta", {})
    if expect_ai and meta.get("boss") == "placeholder":
        raise RuntimeError("ai/ багтсан ч exe түр босстой (PlaceholderBoss) эхэллээ")
    return meta


def make_zip(exe: Path, out: Path, version: str) -> Path:
    path = out / f"{APP_NAME}-v{version}-windows.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(exe, f"{APP_NAME}/{APP_NAME}.exe")
        z.writestr(f"{APP_NAME}/{README_NAME}", render_readme(version))
        z.writestr(f"{APP_NAME}/DEMO.bat", DEMO_BAT)
    return path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m exe.build", description=__doc__.splitlines()[0])
    p.add_argument("--ai", help="ai/ багц агуулсан хавтас (default: repo-ийн ai/)")
    p.add_argument("--allow-no-ai", action="store_true", help="ai/-гүйгээр (түр босстой) build хийх")
    p.add_argument("--out", default=str(REPO / "build" / "exe"))
    p.add_argument("--no-smoke", action="store_true", help="exe-ийн шалгалтыг алгасах")
    args = p.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ai_root = find_ai(args.ai)
    if ai_root is None and not args.allow_no_ai:
        print("ai/ олдсонгүй: --ai <хавтас> өгөх эсвэл --allow-no-ai (түр босс).", file=sys.stderr)
        return 2
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    version = game_version()
    print(f"Outworld Devourer v{version} · ai/: {ai_root or 'байхгүй (түр босс)'}")

    if subprocess.run(pyinstaller_cmd(out, ai_root)).returncode != 0:
        print("PyInstaller амжилтгүй", file=sys.stderr)
        return 1
    exe = out / "dist" / f"{APP_NAME}.exe"
    print(f"exe: {exe} ({exe.stat().st_size / 1e6:.1f} MB)")
    if not args.no_smoke:
        meta = smoke_test(exe, expect_ai=ai_root is not None)
        print(f"шалгалт: OK (босс {meta.get('boss')}, суралцсан {meta.get('learned')})")
    zpath = make_zip(exe, out, version)
    print(f"zip: {zpath} ({zpath.stat().st_size / 1e6:.1f} MB)")
    print(f"SHA-256: {sha256(zpath)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
