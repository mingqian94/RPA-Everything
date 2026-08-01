"""Word showcase argument compatibility tests."""

import pytest

from showcase.office.word_report.word_report import parse_paragraphs


def test_word_report_accepts_repeated_plain_text_paragraphs():
    assert parse_paragraphs("", ["First paragraph", "Second paragraph"]) == [
        "First paragraph",
        "Second paragraph",
    ]


def test_word_report_keeps_json_data_compatibility():
    assert parse_paragraphs('["First", "Second"]', []) == ["First", "Second"]


def test_word_report_requires_exactly_one_input_style():
    with pytest.raises(ValueError, match="either --data or --paragraph"):
        parse_paragraphs("", [])
    with pytest.raises(ValueError, match="not both"):
        parse_paragraphs('["First"]', ["Second"])
