"""
Vietnamese Tokenizer Module

Wrapper around underthesea for Vietnamese word segmentation.
Vietnamese requires proper word segmentation since words can be multi-syllable
(e.g., "học sinh" is one word meaning "student", not two words).
"""

from typing import List
from underthesea import word_tokenize


class VietnameseTokenizer:
    """
    Tokenizer for Vietnamese text using underthesea.

    Vietnamese is different from English because:
    - Words can contain multiple syllables separated by spaces
    - "học sinh" (student) is ONE word, not two
    - Simple space-splitting would break the meaning

    This tokenizer uses underthesea to properly segment Vietnamese text.
    """

    # Separator used to join tokenized words (underscore preserves word boundaries)
    WORD_SEPARATOR = "_"

    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize Vietnamese text into words.

        Args:
            text: Raw Vietnamese text

        Returns:
            List of Vietnamese words

        Example:
            >>> tokenizer = VietnameseTokenizer()
            >>> tokenizer.tokenize("Tôi là học sinh")
            ['Tôi', 'là', 'học_sinh']
        """
        # word_tokenize returns words with spaces replaced by underscores
        # for multi-syllable words (e.g., "học sinh" -> "học_sinh")
        return word_tokenize(text, format="text").split()

    def tokenize_for_markov(self, text: str) -> str:
        """
        Tokenize text and return as space-separated string for Markov model.

        This format is needed because markovify splits by spaces.
        Multi-syllable Vietnamese words are joined with underscores.

        Args:
            text: Raw Vietnamese text

        Returns:
            Space-separated tokenized text

        Example:
            >>> tokenizer = VietnameseTokenizer()
            >>> tokenizer.tokenize_for_markov("Tôi là học sinh")
            'Tôi là học_sinh'
        """
        return word_tokenize(text, format="text")

    def detokenize(self, tokenized_text: str) -> str:
        """
        Convert tokenized text back to readable Vietnamese.

        Replaces underscores back to spaces within compound words.

        Args:
            tokenized_text: Text with underscores from tokenization

        Returns:
            Human-readable Vietnamese text

        Example:
            >>> tokenizer = VietnameseTokenizer()
            >>> tokenizer.detokenize('Tôi là học_sinh')
            'Tôi là học sinh'
        """
        return tokenized_text.replace(self.WORD_SEPARATOR, " ")


# Module-level convenience functions
_tokenizer = VietnameseTokenizer()


def tokenize(text: str) -> List[str]:
    """Tokenize Vietnamese text into words."""
    return _tokenizer.tokenize(text)


def tokenize_for_markov(text: str) -> str:
    """Tokenize text for Markov model input."""
    return _tokenizer.tokenize_for_markov(text)


def detokenize(text: str) -> str:
    """Convert tokenized text back to readable Vietnamese."""
    return _tokenizer.detokenize(text)
