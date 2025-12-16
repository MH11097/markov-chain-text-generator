"""
Tests for Vietnamese Tokenizer module
"""

import pytest
from app.vietnamese_tokenizer import (
    VietnameseTokenizer,
    tokenize,
    tokenize_for_markov,
    detokenize
)


class TestVietnameseTokenizer:
    """Test VietnameseTokenizer class."""

    def setup_method(self):
        self.tokenizer = VietnameseTokenizer()

    def test_tokenize_simple(self):
        """Test basic tokenization."""
        text = "Tôi đi học"
        tokens = self.tokenizer.tokenize(text)

        assert isinstance(tokens, list)
        assert len(tokens) > 0
        assert "Tôi" in tokens

    def test_tokenize_compound_words(self):
        """Test that compound words are handled."""
        text = "Học sinh đi học"
        result = self.tokenizer.tokenize_for_markov(text)

        # underthesea should identify "học sinh" as compound
        assert "học_sinh" in result.lower() or "học sinh" in result.lower()

    def test_tokenize_for_markov_returns_string(self):
        """Test tokenize_for_markov returns string."""
        text = "Tôi là học sinh"
        result = self.tokenizer.tokenize_for_markov(text)

        assert isinstance(result, str)
        assert len(result) > 0

    def test_detokenize_removes_underscores(self):
        """Test detokenize converts underscores to spaces."""
        tokenized = "Tôi là học_sinh"
        result = self.tokenizer.detokenize(tokenized)

        assert "_" not in result
        assert "học sinh" in result

    def test_round_trip(self):
        """Test tokenize -> detokenize preserves meaning."""
        original = "Học sinh đi học"
        tokenized = self.tokenizer.tokenize_for_markov(original)
        detokenized = self.tokenizer.detokenize(tokenized)

        # Words should be preserved (order may differ due to tokenization)
        for word in ["học", "sinh", "đi"]:
            assert word.lower() in detokenized.lower()


class TestModuleFunctions:
    """Test module-level convenience functions."""

    def test_tokenize_function(self):
        """Test module-level tokenize function."""
        result = tokenize("Tôi đi học")
        assert isinstance(result, list)

    def test_tokenize_for_markov_function(self):
        """Test module-level tokenize_for_markov function."""
        result = tokenize_for_markov("Tôi đi học")
        assert isinstance(result, str)

    def test_detokenize_function(self):
        """Test module-level detokenize function."""
        result = detokenize("học_sinh")
        assert result == "học sinh"


class TestEdgeCases:
    """Test edge cases."""

    def test_empty_string(self):
        """Test handling of empty string."""
        tokenizer = VietnameseTokenizer()
        result = tokenizer.tokenize("")
        assert result == [] or result == [""]

    def test_punctuation(self):
        """Test handling of punctuation."""
        text = "Xin chào! Bạn khỏe không?"
        result = tokenize_for_markov(text)
        assert isinstance(result, str)

    def test_numbers(self):
        """Test handling of numbers."""
        text = "Năm 2024 là năm tốt"
        result = tokenize_for_markov(text)
        assert "2024" in result

    def test_unicode(self):
        """Test handling of Vietnamese unicode."""
        text = "Việt Nam đẹp lắm"
        result = tokenize_for_markov(text)
        assert "Việt" in result or "việt" in result.lower()
