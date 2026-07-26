"""
Tests for archana.tokenizer
"""

import pytest

from archana.constants import ScriptSystem, TokenKind
from archana.tokenizer import DefaultTokenizer


@pytest.fixture
def tokenizer():
    return DefaultTokenizer()


def test_empty_string(tokenizer):
    tokens = tokenizer.tokenize("")
    assert tokens == []


def test_whitespace_only(tokenizer):
    tokens = tokenizer.tokenize("      ")
    assert tokens == []


def test_simple_sanskrit_sentence(tokenizer):
    tokens = tokenizer.tokenize("रामः वनं गच्छति।")

    assert len(tokens) == 4

    assert tokens[0].text == "रामः"
    assert tokens[0].kind == TokenKind.WORD

    assert tokens[1].text == "वनं"
    assert tokens[1].kind == TokenKind.WORD

    assert tokens[2].text == "गच्छति"
    assert tokens[2].kind == TokenKind.WORD

    assert tokens[3].text == "।"
    assert tokens[3].kind == TokenKind.PUNCTUATION


def test_multiple_sentences(tokenizer):
    tokens = tokenizer.tokenize(
        "रामः वनं गच्छति। सीता अपि गच्छति॥"
    )

    texts = [t.text for t in tokens]

    assert "रामः" in texts
    assert "सीता" in texts
    assert "।" in texts
    assert "॥" in texts


def test_iast_input(tokenizer):
    tokens = tokenizer.tokenize("rāmaḥ vanaṃ gacchati.")

    assert tokens[0].script == ScriptSystem.IAST
    assert tokens[1].script == ScriptSystem.IAST
    assert tokens[2].script == ScriptSystem.IAST


def test_ascii_input(tokenizer):
    tokens = tokenizer.tokenize("rama gacchati")

    assert len(tokens) == 2

    assert tokens[0].text == "rama"
    assert tokens[1].text == "gacchati"


def test_digits(tokenizer):
    tokens = tokenizer.tokenize("123")

    assert len(tokens) == 1

    assert tokens[0].kind == TokenKind.DIGIT
    assert tokens[0].text == "123"


def test_devanagari_digits(tokenizer):
    tokens = tokenizer.tokenize("१२३")

    assert len(tokens) == 1

    assert tokens[0].kind == TokenKind.DIGIT
    assert tokens[0].text == "१२३"


def test_mixed_input(tokenizer):
    tokens = tokenizer.tokenize("राम 123 abc।")

    texts = [t.text for t in tokens]

    assert texts == [
        "राम",
        "123",
        "abc",
        "।",
    ]


def test_offsets_are_monotonic(tokenizer):
    tokens = tokenizer.tokenize("रामः वनं")

    for i in range(len(tokens) - 1):
        assert tokens[i].end <= tokens[i + 1].start


def test_token_text_not_empty(tokenizer):
    tokens = tokenizer.tokenize("रामः वनं")

    for token in tokens:
        assert token.text != ""


def test_script_detection(tokenizer):
    tokens = tokenizer.tokenize("राम")

    assert tokens[0].script == ScriptSystem.DEVANAGARI


def test_script_detection_iast(tokenizer):
    tokens = tokenizer.tokenize("dharma")

    assert tokens[0].script == ScriptSystem.IAST


def test_newlines(tokenizer):
    tokens = tokenizer.tokenize(
        "रामः\nवनं\nगच्छति।"
    )

    texts = [t.text for t in tokens]

    assert texts == [
        "रामः",
        "वनं",
        "गच्छति",
        "।",
    ]