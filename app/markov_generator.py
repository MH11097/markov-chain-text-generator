"""
Markov Chain Text Generator for Vietnamese

This module implements a Markov Chain text generator that works with Vietnamese.
It uses markovify library with custom tokenization via underthesea.

## How Markov Chains Work for Text Generation

A Markov Chain models the probability of transitioning from one state to another.
For text generation:
- States are sequences of words (n-grams)
- Transitions are the probabilities of what word comes next

### Order (State Size)
The "order" determines how many previous words we look at:
- Order 1: P(next_word | current_word)
- Order 2: P(next_word | current_word, previous_word)
- Order 3: P(next_word | word_n-1, word_n-2, word_n-3)

Higher order = more coherent but less creative output.
"""

import time
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

import markovify

from .vietnamese_tokenizer import tokenize_for_markov, detokenize


@dataclass
class GenerationResult:
    """Result of text generation."""
    text: str
    generation_time_ms: float
    success: bool
    error: Optional[str] = None


@dataclass
class ModelStats:
    """Statistics about the trained model."""
    state_size: int
    num_states: int
    num_transitions: int
    sample_states: List[str]


class VietnameseMarkovGenerator:
    """
    Markov Chain text generator for Vietnamese.

    This class wraps markovify with Vietnamese tokenization support.
    """

    def __init__(self, state_size: int = 2):
        if not 1 <= state_size <= 4:
            raise ValueError("state_size must be between 1 and 4")

        self.state_size = state_size
        self.model: Optional[markovify.Text] = None
        self._raw_text: str = ""

    def train(self, text: str) -> None:
        """Train the Markov model on Vietnamese text."""
        if len(text.strip()) < 100:
            raise ValueError("Text too short. Need at least 100 characters.")

        self._raw_text = text
        tokenized = tokenize_for_markov(text)
        self.model = markovify.Text(
            tokenized,
            state_size=self.state_size,
            well_formed=False
        )

    def generate(
        self,
        max_words: int = 50,
        start_text: Optional[str] = None,
        tries: int = 100
    ) -> GenerationResult:
        """Generate Vietnamese text using the trained model."""
        if self.model is None:
            return GenerationResult(
                text="", generation_time_ms=0, success=False,
                error="Model not trained. Call train() first."
            )

        start_time = time.perf_counter()

        try:
            if start_text:
                tokenized_start = tokenize_for_markov(start_text)
                sentence = self.model.make_sentence_with_start(
                    tokenized_start, strict=False, tries=tries, max_words=max_words
                )
            else:
                sentence = self.model.make_sentence(tries=tries, max_words=max_words)

            end_time = time.perf_counter()
            generation_time = (end_time - start_time) * 1000

            if sentence is None:
                return GenerationResult(
                    text="", generation_time_ms=generation_time, success=False,
                    error="Could not generate text. Try different settings."
                )

            return GenerationResult(
                text=detokenize(sentence),
                generation_time_ms=generation_time,
                success=True
            )

        except Exception as e:
            end_time = time.perf_counter()
            return GenerationResult(
                text="", generation_time_ms=(end_time - start_time) * 1000,
                success=False, error=str(e)
            )

    def get_stats(self) -> Optional[ModelStats]:
        """Get statistics about the trained model."""
        if self.model is None:
            return None

        chain = self.model.chain
        model_dict = chain.model

        num_states = len(model_dict)
        num_transitions = sum(len(v) for v in model_dict.values())

        sample_states = []
        for state in list(model_dict.keys())[:5]:
            if isinstance(state, tuple):
                sample_states.append(" → ".join(str(s) for s in state))
            else:
                sample_states.append(str(state))

        return ModelStats(
            state_size=self.state_size,
            num_states=num_states,
            num_transitions=num_transitions,
            sample_states=sample_states
        )

    def get_transitions(self, word: str, limit: int = 10) -> Dict[str, float]:
        """Get transition probabilities from a given word/state."""
        if self.model is None:
            return {}

        chain = self.model.chain
        model_dict = chain.model

        transitions = {}
        for state, next_words in model_dict.items():
            if isinstance(state, tuple) and word in state:
                for next_word, count in list(next_words.items())[:limit]:
                    if next_word not in transitions:
                        transitions[next_word] = 0
                    transitions[next_word] += count

        total = sum(transitions.values())
        if total > 0:
            transitions = {k: v/total for k, v in transitions.items()}

        return dict(sorted(transitions.items(), key=lambda x: x[1], reverse=True)[:limit])

    # Educational visualization methods - delegate to education_visualizer module
    def get_training_steps(self, sample_text: str = None) -> List[Any]:
        """Get step-by-step training process for visualization."""
        from .education_visualizer import get_training_steps
        text = sample_text or self._raw_text[:200]
        return get_training_steps(text, self.state_size)

    def get_transition_matrix(self, limit: int = 20) -> Dict[str, Any]:
        """Get transition matrix data for visualization."""
        from .education_visualizer import get_transition_matrix
        return get_transition_matrix(self.model, limit)

    def generate_with_steps(self, max_words: int = 20) -> List[Any]:
        """Generate text with step-by-step details for visualization."""
        from .education_visualizer import generate_with_steps
        return generate_with_steps(self.model, self.state_size, max_words)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize model to dictionary for caching."""
        if self.model is None:
            return {}
        return {"state_size": self.state_size, "chain": self.model.chain.to_json()}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VietnameseMarkovGenerator":
        """Deserialize model from dictionary."""
        generator = cls(state_size=data["state_size"])
        generator.model = markovify.Text.from_json(data["chain"])
        return generator
