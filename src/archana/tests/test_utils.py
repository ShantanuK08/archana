from archana.constants import ScriptSystem
from archana.utils import (
    detect_script,
    normalize_whitespace,
    strip_combining_marks,
)


def test_detect_script_devanagari():
    assert detect_script("राम") == ScriptSystem.DEVANAGARI


def test_detect_script_iast():
    assert detect_script("dharma") == ScriptSystem.IAST


def test_normalize_whitespace():
    assert normalize_whitespace("a   b") == "a b"


def test_strip_combining_marks():
    assert strip_combining_marks("ā") == "a"