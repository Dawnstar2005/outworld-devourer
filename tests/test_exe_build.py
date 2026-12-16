"""exe/: launcher, build script (PyInstaller-ийг ажиллуулахгүй), stress QA."""

import json
import zipfile
from pathlib import Path

import pytest

from exe import build, launcher


def test_launcher_adds_log_dir_only_when_missing(tmp_path):
    argv = launcher.build_argv(["--skip-intro"], str(tmp_path))
    assert argv[:2] == ["--log-dir", str(tmp_path / "logs")] and argv[-1] == "--skip-intro"
    assert launcher.build_argv(["--log-dir", "x"], str(tmp_path)) == ["--log-dir", "x"]
    assert launcher.build_argv(["--log-dir=x"], str(tmp_path)) == ["--log-dir=x"]


def test_launcher_data_dir_and_crash_log(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    d = launcher.data_dir()
    assert Path(d) == tmp_path / "OutworldDevourer" and Path(d).is_dir()
    try:
        raise ValueError("туршилт")
    except ValueError:
        path = launcher.write_crash(d)
    assert "ValueError: туршилт" in Path(path).read_text(encoding="utf-8")


def test_version_matches_game():
    import game
    assert build.game_version() == game.__version__


def test_pyinstaller_cmd_with_and_without_ai(tmp_path):
    ai_root = tmp_path / "aisrc"
    (ai_root / "ai").mkdir(parents=True)
    (ai_root / "ai" / "__init__.py").write_text("", encoding="utf-8")
    assert build.find_ai(str(ai_root)) == ai_root.resolve()
    assert build.find_ai(str(ai_root / "ai")) == ai_root.resolve()      # ai/ хавтсыг өгсөн ч
    with pytest.raises(SystemExit):
        build.find_ai(str(tmp_path / "nope"))
    cmd = build.pyinstaller_cmd(tmp_path / "out", ai_root.resolve(), python="py")
    assert cmd[:3] == ["py", "-m", "PyInstaller"] and cmd[-1].endswith("launcher.py")
    assert "--onefile" in cmd and "--windowed" in cmd
    assert str(ai_root.resolve()) in cmd and "--hidden-import" in cmd
    add = cmd[cmd.index("--add-data") + 1]
    src = add[:-len("game/assets") - 1]                     # "<эх зам><; эсвэл :>game/assets"
    assert add.endswith("game/assets") and Path(src).is_dir()
    no_ai = build.pyinstaller_cmd(tmp_path / "out", None, python="py")
    assert "--hidden-import" not in no_ai and str(ai_root.resolve()) not in no_ai
    assert Path(cmd[cmd.index("--icon") + 1]).is_file()


def test_readme_and_zip(tmp_path):
    text = build.render_readme("9.9.9-test", "2026-12-12")
    assert "v9.9.9-test (2026-12-12)" in text and "{version}" not in text
    exe = tmp_path / "OutworldDevourer.exe"
    exe.write_bytes(b"MZ fake")
    z = build.make_zip(exe, tmp_path, "9.9.9-test")
    assert z.name == "OutworldDevourer-v9.9.9-test-windows.zip"
    with zipfile.ZipFile(z) as f:
        names = set(f.namelist())
        assert names == {"OutworldDevourer/OutworldDevourer.exe",
                         "OutworldDevourer/УНШ_README.txt", "OutworldDevourer/DEMO.bat"}
        assert b"--demo" in f.read("OutworldDevourer/DEMO.bat")
        assert "9.9.9-test" in f.read("OutworldDevourer/УНШ_README.txt").decode("utf-8")
    assert len(build.sha256(z)) == 64


def test_smoke_log_check(tmp_path):
    with pytest.raises(RuntimeError):
        build.check_smoke_logs(tmp_path, expect_ai=False)              # log алга
    log = tmp_path / "a.jsonl"
    log.write_text(json.dumps({"type": "start", "meta": {"boss": "placeholder"}}) + "\n",
                   encoding="utf-8")
    assert build.check_smoke_logs(tmp_path, expect_ai=False)["boss"] == "placeholder"
    with pytest.raises(RuntimeError):
        build.check_smoke_logs(tmp_path, expect_ai=True)
    log.write_text(json.dumps({"type": "start", "meta": {"boss": "lookahead"}}) + "\n",
                   encoding="utf-8")
    assert build.check_smoke_logs(tmp_path, expect_ai=True)["boss"] == "lookahead"


def test_build_refuses_without_ai(monkeypatch, capsys):
    monkeypatch.setattr(build, "find_ai", lambda arg: None)
    assert build.main([]) == 2
    assert "ai/" in capsys.readouterr().err


def test_stress_short_run():
    pytest.importorskip("pygame")
    from exe.stress import run_stress
    r = run_stress(battles=3, placeholder=True)
    assert r.ok and r.battles == 3 and r.logs == 3, r.tracebacks
    assert r.sequence[0].startswith("1-1")
