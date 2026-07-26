"""
Additional tests for archana.tokenizer
"""

import pytest

from archana.exceptions import TokenizationError
from archana.models import Metadata
from archana.tokenizer import DefaultTokenizer
from archana.utils import detect_script


@pytest.fixture
def tokenizer():
    return DefaultTokenizer()


def test_leading_trailing_spaces(tokenizer):
    tokens = tokenizer.tokenize("   रामः   ")

    assert len(tokens) == 1
    assert tokens[0].text == "रामः"


def test_multiple_spaces(tokenizer):
    tokens = tokenizer.tokenize("रामः      वनं")

    assert len(tokens) == 2
    assert tokens[0].text == "रामः"
    assert tokens[1].text == "वनं"


def test_tabs(tokenizer):
    tokens = tokenizer.tokenize("रामः\tवनं")

    assert len(tokens) == 2
    assert tokens[0].text == "रामः"
    assert tokens[1].text == "वनं"


def test_mixed_whitespace(tokenizer):
    tokens = tokenizer.tokenize("रामः \t\n वनं")

    assert len(tokens) == 2
    assert tokens[0].text == "रामः"
    assert tokens[1].text == "वनं"


def test_only_punctuation(tokenizer):
    tokens = tokenizer.tokenize("।।॥")

    assert len(tokens) == 3
    assert all(t.kind.name == "PUNCTUATION" for t in tokens)


def test_invalid_input_none(tokenizer):
    with pytest.raises(TokenizationError):
        tokenizer.tokenize(None)


def test_invalid_input_integer(tokenizer):
    with pytest.raises(TokenizationError):
        tokenizer.tokenize(123)


def test_large_number(tokenizer):
    tokens = tokenizer.tokenize("12345678901234567890")

    assert len(tokens) == 1
    assert tokens[0].text == "12345678901234567890"


def test_large_devanagari_number(tokenizer):
    tokens = tokenizer.tokenize("१२३४५६७८९०")

    assert len(tokens) == 1
    assert tokens[0].text == "१२३४५६७८९०"


def test_token_ids_are_unique(tokenizer):
    tokens = tokenizer.tokenize("राम वन गच्छति")

    ids = [t.id for t in tokens]

    assert len(ids) == len(set(ids))


def test_metadata_exists(tokenizer):
    tokens = tokenizer.tokenize("राम वन")

    for token in tokens:
        assert isinstance(token.metadata, Metadata)


def test_script_matches_detector(tokenizer):
    tokens = tokenizer.tokenize("राम dharma १२३")

    for token in tokens:
        assert token.script == detect_script(token.text)


def test_exact_offsets(tokenizer):
    text = "राम वन"

    tokens = tokenizer.tokenize(text)

    assert tokens[0].start == 0
    assert tokens[0].end == 3

    assert tokens[1].start == 4
    assert tokens[1].end == 6


def test_empty_after_whitespace(tokenizer):
    tokens = tokenizer.tokenize("\n\t    ")

    assert tokens == []


def test_single_character_word(tokenizer):
    tokens = tokenizer.tokenize("अ")

    assert len(tokens) == 1
    assert tokens[0].text == "अ"


def test_long_sentence(tokenizer):
    text = (
        "रामः वनं गच्छति। "
        "सीता अपि वनं गच्छति। "
        "लक्ष्मणः तयोः अनुसरति॥"
    )

    tokens = tokenizer.tokenize(text)

    assert len(tokens) > 10