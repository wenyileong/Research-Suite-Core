import json
import re
import stat

import pytest

from rscore.launcher import i18n
from rscore.launcher import tools as tl


def make_program(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return path


def test_settings_round_trip(tmp_path):
    cfg = tmp_path / "sub" / "launcher.json"
    s = tl.Settings(language="zh-Hans", tool_paths={"lab": "C:/x/taxnetlab.exe"})
    s.save(cfg)
    loaded = tl.Settings.load(cfg)
    assert loaded == s
    assert json.loads(cfg.read_text(encoding="utf-8"))["version"] == 1


def test_settings_missing_or_bad(tmp_path):
    assert tl.Settings.load(tmp_path / "none.json") == tl.Settings()
    bad = tmp_path / "launcher.json"
    bad.write_text("{not json", encoding="utf-8")
    assert tl.Settings.load(bad) == tl.Settings()
    assert (tmp_path / "launcher.json.bak").exists()


def test_settings_ignore_unknown_values(tmp_path):
    cfg = tmp_path / "launcher.json"
    cfg.write_text(json.dumps({"language": "fr", "tool_paths": {"lab": "a", "evil": "b", "ashare": 3}}))
    s = tl.Settings.load(cfg)
    assert s.language == "en" and s.tool_paths == {"lab": "a"}


def test_windows_requires_exe(tmp_path):
    exe = make_program(tmp_path / "tool.exe")
    other = make_program(tmp_path / "tool.bat")
    assert tl.is_program(exe, "win32")
    assert not tl.is_program(other, "win32")
    assert not tl.is_program(tmp_path / "missing.exe", "win32")


def test_find_order(tmp_path):
    lab = tl.TOOLS_BY_KEY["lab"]
    base = tmp_path / "bundle" / "ResearchSuite"
    base.mkdir(parents=True)
    local = tmp_path / "local"
    installed = make_program(local / "Programs" / "International Tax Network Lab" / "taxnetlab.exe")
    found = tl.find(lab, tl.Settings(), base=base, local_appdata=local, platform="linux")
    assert found == tl.Found(installed, "installed")

    beside = make_program(tmp_path / "bundle" / "TaxNetLab" / "taxnetlab.exe")
    found = tl.find(lab, tl.Settings(), base=base, local_appdata=local, platform="linux")
    assert found == tl.Found(beside, "beside")

    saved = make_program(tmp_path / "elsewhere" / "taxnetlab.exe")
    found = tl.find(lab, tl.Settings(tool_paths={"lab": str(saved)}), base=base, local_appdata=local,
                    platform="linux")
    assert found == tl.Found(saved, "saved")


def test_saved_location_that_vanished_falls_back(tmp_path):
    lab = tl.TOOLS_BY_KEY["lab"]
    settings = tl.Settings(tool_paths={"lab": str(tmp_path / "gone" / "taxnetlab.exe")})
    assert tl.find(lab, settings, base=tmp_path, local_appdata=None, platform="linux") is None


def test_subfolder_of_launcher_is_searched(tmp_path):
    rb = tl.TOOLS_BY_KEY["rulebench"]
    exe = make_program(tmp_path / "ResearchSuite" / "tools" / "JAF_Rule_Bench.exe")
    found = tl.find(rb, tl.Settings(), base=tmp_path / "ResearchSuite", local_appdata=None, platform="linux")
    assert found == tl.Found(exe, "beside")


def test_launch_refuses_non_programs(tmp_path):
    with pytest.raises(tl.LaunchError):
        tl.launch(tmp_path / "missing.exe")


def test_every_language_has_every_string():
    placeholders = re.compile(r"{(\w+)}")
    for lang in tl.LANGUAGES:
        table = i18n.STRINGS[lang]
        assert set(table) == set(i18n.EN), lang
        for key, value in table.items():
            assert set(placeholders.findall(value)) == set(placeholders.findall(i18n.EN[key])), (lang, key)
    for tool in tl.TOOLS:
        assert f"{tool.key}_name" in i18n.EN and f"{tool.key}_desc" in i18n.EN


def test_no_dashes_in_interface_text():
    for table in i18n.STRINGS.values():
        for value in table.values():
            assert "\u2014" not in value and "\u2013" not in value


def test_registry_comes_before_the_usual_install_folder(tmp_path, monkeypatch):
    lab = tl.TOOLS_BY_KEY["lab"]
    assert lab.registry == ("Software\\InternationalTaxNetworkLab", "InstallDir")
    local = tmp_path / "local"
    make_program(local / "Programs" / "International Tax Network Lab" / "taxnetlab.exe")
    recorded = make_program(tmp_path / "D" / "Lab" / "taxnetlab.exe")
    monkeypatch.setattr(tl, "_registry_dir", lambda key, value: recorded.parent)
    found = tl.find(lab, tl.Settings(), base=tmp_path / "suite", local_appdata=local, platform="linux")
    assert found == tl.Found(recorded, "registry")


def test_lab_arguments(tmp_path):
    project = tmp_path / "study.sqlite"
    assert tl.tool_args("lab", language="zh-Hans") == ["--language", "zh-Hans"]
    assert tl.tool_args("lab", language="en", project=project) == ["--language", "en-GB"]  # not created yet
    project.write_bytes(b"")
    assert tl.tool_args("lab", language="en", project=project) == [
        "--import", str(project.resolve()), "--language", "en-GB"]
    assert tl.tool_args("scraper", language="zh-Hans", project=project) == []
    assert tl.tool_args("rulebench", project=project) == []


@pytest.mark.skipif(__import__("sys").platform == "win32" or not __import__("shutil").which("sh"),
                    reason="needs a POSIX shell script as the stand-in tool; Windows runs only .exe files")
def test_launch_passes_arguments_without_a_shell(tmp_path):
    out = tmp_path / "args.txt"
    prog = make_program(tmp_path / "tool")
    prog.write_text(f'#!/bin/sh\nfor a in "$@"; do echo "$a" >> "{out}"; done\n')
    tl.launch(prog, ["--import", str(tmp_path / "a b; echo no.sqlite"), "--language", "zh-Hans"]).wait(10)
    assert out.read_text().splitlines() == ["--import", str(tmp_path / "a b; echo no.sqlite"), "--language",
                                            "zh-Hans"]


def test_every_language_has_every_note():
    from rscore.importers import ashare
    placeholders = re.compile(r"{(\w+)}")
    assert set(i18n.NOTES_EN) == set(ashare.NOTES_EN)
    for lang in tl.LANGUAGES:
        table = i18n.NOTES[lang]
        assert set(table) == set(i18n.NOTES_EN), lang
        for code, value in table.items():
            assert set(placeholders.findall(value)) == set(placeholders.findall(i18n.NOTES_EN[code])), (lang, code)
            assert "—" not in value and "–" not in value


def test_report_notes():
    new = {"notes": ["ignored"], "note_codes": [{"code": "unmasked_person_names", "params": {"n": 2}},
                                                {"code": "not_pseudonymised", "params": {}}]}
    assert i18n.report_notes("zh-Hans", new)[0].startswith("该发布中有2个")
    assert i18n.report_notes("en", new)[1].startswith("The release is not pseudonymised")
    assert i18n.report_notes("zh-Hans", {"notes": ["An old English note"]}) == ["An old English note"]
    assert i18n.note_text("zh-Hans", "some_future_note") == "some future note"
    assert "?" in i18n.note_text("en", "unmasked_person_names", {})
