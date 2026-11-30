import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_units_log", Path(__file__).resolve().parent.parent / "scripts" / "check_units_log.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def test_all_units_found():
    ok, messages = module.check("ARCHIPELAGO catalog multiple units: 14\nARCHIPELAGO catalog dates freed by the mod: 335 of 335")
    assert ok and "14" in messages[0]


def test_too_few_units_fails():
    assert module.check("ARCHIPELAGO catalog multiple units: 0")[0] is False


def test_failure_line_is_reported():
    ok, messages = module.check("ARCHIPELAGO multiple units failed: boom")
    assert not ok and "boom" in messages[0]


def test_missing_line_fails():
    assert module.check("nothing")[0] is False


def test_only_the_last_session_counts():
    ok, _ = module.check("ARCHIPELAGO catalog multiple units: 0\nARCHIPELAGO catalog multiple units: 13")
    assert ok
