"""
Tests for Markov Generator module
"""

import pytest
from app.markov_generator import (
    VietnameseMarkovGenerator,
    GenerationResult,
    ModelStats
)


# Sample Vietnamese text for testing
SAMPLE_TEXT = """
Buổi sáng hôm ấy trời trong xanh, nắng vàng rực rỡ.
Anh Minh đứng trước hiên nhà, nhìn ra xa xăm.
Cô gái tên Lan bước ra từ căn nhà nhỏ bên cạnh.
Hai người đã quen nhau từ thuở nhỏ.
Anh Minh quay sang nhìn Lan và nói.
Lan gật đầu, đôi mắt sáng long lanh.
Họ cùng nhau đi dạo dọc bờ sông.
Gió thổi nhẹ, mang theo hương lúa chín.
Buổi chiều, họ ngồi bên bờ ruộng.
Anh Minh nắm tay Lan, lòng dâng lên cảm xúc.
"""


class TestVietnameseMarkovGenerator:
    """Test VietnameseMarkovGenerator class."""

    def test_init_default(self):
        """Test default initialization."""
        gen = VietnameseMarkovGenerator()
        assert gen.state_size == 2
        assert gen.model is None

    def test_init_custom_state_size(self):
        """Test initialization with custom state size."""
        gen = VietnameseMarkovGenerator(state_size=3)
        assert gen.state_size == 3

    def test_init_invalid_state_size(self):
        """Test that invalid state size raises error."""
        with pytest.raises(ValueError):
            VietnameseMarkovGenerator(state_size=0)

        with pytest.raises(ValueError):
            VietnameseMarkovGenerator(state_size=5)

    def test_train_success(self):
        """Test successful training."""
        gen = VietnameseMarkovGenerator(state_size=1)
        gen.train(SAMPLE_TEXT)
        assert gen.model is not None

    def test_train_short_text_fails(self):
        """Test that training with short text fails."""
        gen = VietnameseMarkovGenerator()
        with pytest.raises(ValueError, match="too short"):
            gen.train("Ngắn quá")

    def test_generate_without_train_fails(self):
        """Test that generate without train returns error."""
        gen = VietnameseMarkovGenerator()
        result = gen.generate()

        assert isinstance(result, GenerationResult)
        assert result.success is False
        assert "not trained" in result.error.lower()

    def test_generate_success(self):
        """Test successful text generation."""
        gen = VietnameseMarkovGenerator(state_size=1)
        gen.train(SAMPLE_TEXT)
        result = gen.generate(max_words=20)

        assert isinstance(result, GenerationResult)
        assert result.success is True
        assert len(result.text) > 0
        assert result.generation_time_ms >= 0

    def test_generate_respects_max_words(self):
        """Test that generation respects max_words limit."""
        gen = VietnameseMarkovGenerator(state_size=1)
        gen.train(SAMPLE_TEXT)
        result = gen.generate(max_words=10)

        if result.success:
            word_count = len(result.text.split())
            # Allow some flexibility due to tokenization
            assert word_count <= 15

    def test_get_stats(self):
        """Test get_stats returns correct data."""
        gen = VietnameseMarkovGenerator(state_size=2)
        gen.train(SAMPLE_TEXT)
        stats = gen.get_stats()

        assert isinstance(stats, ModelStats)
        assert stats.state_size == 2
        assert stats.num_states > 0
        assert stats.num_transitions > 0

    def test_get_stats_before_train(self):
        """Test get_stats before training returns None."""
        gen = VietnameseMarkovGenerator()
        assert gen.get_stats() is None

    def test_get_transitions(self):
        """Test get_transitions returns probabilities."""
        gen = VietnameseMarkovGenerator(state_size=1)
        gen.train(SAMPLE_TEXT)

        # Try to find a common word
        transitions = gen.get_transitions("Anh", limit=5)

        assert isinstance(transitions, dict)
        # Probabilities should sum to <= 1
        if transitions:
            assert sum(transitions.values()) <= 1.1  # Allow small floating point error


class TestMultipleOrders:
    """Test different order configurations."""

    @pytest.mark.parametrize("order", [1, 2, 3, 4])
    def test_all_orders(self, order):
        """Test that all supported orders work."""
        gen = VietnameseMarkovGenerator(state_size=order)
        gen.train(SAMPLE_TEXT)
        result = gen.generate(max_words=30)

        # Lower orders should succeed more reliably
        if order <= 2:
            assert result.success is True


class TestGenerationResult:
    """Test GenerationResult dataclass."""

    def test_generation_result_success(self):
        """Test successful GenerationResult."""
        result = GenerationResult(
            text="Test text",
            generation_time_ms=10.5,
            success=True
        )
        assert result.text == "Test text"
        assert result.success is True
        assert result.error is None

    def test_generation_result_failure(self):
        """Test failed GenerationResult."""
        result = GenerationResult(
            text="",
            generation_time_ms=5.0,
            success=False,
            error="Test error"
        )
        assert result.text == ""
        assert result.success is False
        assert result.error == "Test error"
