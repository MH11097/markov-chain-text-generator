"""
Custom Model Session - Train Markov models on user-provided text

Allows users to paste their own Vietnamese text and train
a temporary model for experimentation.
"""

import uuid
import time
from dataclasses import dataclass, field
from typing import Dict, Any, Optional

import markovify

from .vietnamese_tokenizer import tokenize, detokenize


# Constants
MAX_TEXT_SIZE = 50 * 1024  # 50KB
MIN_TEXT_LENGTH = 200  # chars
SESSION_TIMEOUT = 1800  # 30 minutes


@dataclass
class CustomModelSession:
    """Session holding a user-trained custom model."""
    session_id: str
    model: Any  # markovify.Text
    state_size: int
    text_preview: str  # First 100 chars
    word_count: int
    state_count: int
    training_time: float
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-safe dict."""
        return {
            "session_id": self.session_id,
            "text_preview": self.text_preview,
            "stats": {
                "word_count": self.word_count,
                "state_count": self.state_count,
                "training_time": round(self.training_time, 3)
            }
        }

    def generate(self, length: int = 50) -> Optional[str]:
        """Generate text using the custom model."""
        if self.model is None:
            return None

        try:
            sentence = self.model.make_sentence(
                max_words=length,
                tries=100
            )
            if sentence:
                return detokenize(sentence)
            return None
        except Exception:
            return None


# In-memory session storage
_custom_sessions: Dict[str, CustomModelSession] = {}


def _cleanup_expired_sessions():
    """Remove sessions older than timeout."""
    now = time.time()
    expired = [sid for sid, sess in _custom_sessions.items()
               if now - sess.created_at > SESSION_TIMEOUT]
    for sid in expired:
        del _custom_sessions[sid]


def train_custom_model(text: str, state_size: int) -> CustomModelSession:
    """
    Train a new Markov model on user-provided text.

    Args:
        text: Vietnamese text to train on
        state_size: Order of the Markov Chain (1-4)

    Returns:
        CustomModelSession with trained model

    Raises:
        ValueError: If text too short or too long
    """
    _cleanup_expired_sessions()

    # Validate input
    if len(text) < MIN_TEXT_LENGTH:
        raise ValueError(f"Text too short. Min {MIN_TEXT_LENGTH} chars required.")
    if len(text) > MAX_TEXT_SIZE:
        raise ValueError(f"Text too large. Max {MAX_TEXT_SIZE // 1024}KB allowed.")

    state_size = max(1, min(4, state_size))

    # Tokenize Vietnamese text
    start_time = time.time()
    tokens = tokenize(text)
    tokenized_text = " ".join(tokens)

    # Train model
    model = markovify.Text(tokenized_text, state_size=state_size)
    training_time = time.time() - start_time

    # Get stats
    state_count = len(model.chain.model) if model.chain else 0

    session = CustomModelSession(
        session_id=str(uuid.uuid4()),
        model=model,
        state_size=state_size,
        text_preview=text[:100] + ("..." if len(text) > 100 else ""),
        word_count=len(tokens),
        state_count=state_count,
        training_time=training_time
    )

    _custom_sessions[session.session_id] = session
    return session


def get_custom_session(session_id: str) -> Optional[CustomModelSession]:
    """Get custom session by ID."""
    _cleanup_expired_sessions()
    return _custom_sessions.get(session_id)


def delete_custom_session(session_id: str) -> bool:
    """Delete custom session. Returns True if existed."""
    if session_id in _custom_sessions:
        del _custom_sessions[session_id]
        return True
    return False
