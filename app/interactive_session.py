"""
Interactive Session Management for Markov Chain

Provides session-based interactive text generation where users
can manually select each next word from candidates.
"""

import random
import uuid
import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

from .vietnamese_tokenizer import detokenize


@dataclass
class InteractiveSession:
    """Session state for interactive text generation."""
    session_id: str
    model: Any  # markovify.Text model
    state_size: int
    current_state: List[str]  # Full state including markers for lookups
    generated_words: List[str]  # Words shown to user (no markers)
    created_at: float = field(default_factory=time.time)

    def get_candidates(self, limit: int = 6) -> List[Dict[str, Any]]:
        """Get candidate words with probabilities for current state."""
        if self.model is None:
            return []

        chain = self.model.chain
        model_dict = chain.model

        # Use last state_size words for lookup
        state_tuple = tuple(self.current_state[-self.state_size:])
        if state_tuple not in model_dict:
            return []

        next_words = model_dict[state_tuple]
        total = sum(next_words.values())

        candidates = []
        for word, count in next_words.items():
            if word == "___END__":
                continue
            prob = count / total
            candidates.append({"word": word, "probability": round(prob, 3)})

        candidates.sort(key=lambda x: -x["probability"])
        return candidates[:limit]

    def select_word(self, word: str) -> bool:
        """Add selected word to generated text. Returns True if valid."""
        candidates = self.get_candidates(limit=50)
        valid_words = [c["word"] for c in candidates]

        if word not in valid_words:
            return False

        self.generated_words.append(word)
        self.current_state.append(word)
        return True

    def get_current_text(self) -> str:
        """Get current generated text as string (no markers)."""
        return detokenize(" ".join(self.generated_words))

    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-safe dict."""
        return {
            "session_id": self.session_id,
            "current_text": self.get_current_text(),
            "candidates": self.get_candidates(),
            "word_count": len(self.generated_words),
            "is_complete": len(self.get_candidates()) == 0
        }


# In-memory session storage
_interactive_sessions: Dict[str, InteractiveSession] = {}
SESSION_TIMEOUT = 1800  # 30 minutes


def _cleanup_expired_sessions():
    """Remove sessions older than timeout."""
    now = time.time()
    expired = [sid for sid, sess in _interactive_sessions.items()
               if now - sess.created_at > SESSION_TIMEOUT]
    for sid in expired:
        del _interactive_sessions[sid]


def create_interactive_session(model, state_size: int) -> InteractiveSession:
    """Create new interactive session with given model."""
    _cleanup_expired_sessions()

    session_id = str(uuid.uuid4())
    chain = model.chain
    model_dict = chain.model

    # Find states that have valid next words (not just END)
    valid_states = []
    for state, next_words in model_dict.items():
        if not isinstance(state, tuple) or len(state) != state_size:
            continue
        # Check if this state has real next words (not just END)
        has_real_next = any(w != "___END__" for w in next_words.keys())
        if has_real_next:
            valid_states.append(state)

    # Prefer states that start sentences (contain BEGIN marker)
    begin_states = [s for s in valid_states if "___BEGIN__" in s]
    if begin_states:
        valid_states = begin_states

    # Pick a random valid state
    random.shuffle(valid_states)
    chosen_state = valid_states[0] if valid_states else None

    if chosen_state is None:
        # No valid states found
        session = InteractiveSession(
            session_id=session_id,
            model=model,
            state_size=state_size,
            current_state=[],
            generated_words=[]
        )
    else:
        # current_state = full state tuple (for lookups)
        # generated_words = only non-marker words (for display)
        current_state = list(chosen_state)
        generated_words = [w for w in chosen_state if w not in ("___BEGIN__", "___END__")]

        session = InteractiveSession(
            session_id=session_id,
            model=model,
            state_size=state_size,
            current_state=current_state,
            generated_words=generated_words
        )

    _interactive_sessions[session_id] = session
    return session


def get_interactive_session(session_id: str) -> Optional[InteractiveSession]:
    """Get session by ID, None if not found or expired."""
    _cleanup_expired_sessions()
    return _interactive_sessions.get(session_id)


def reset_interactive_session(session_id: str) -> Optional[InteractiveSession]:
    """Reset session to initial state."""
    session = get_interactive_session(session_id)
    if not session:
        return None

    # Re-create with same model
    new_session = create_interactive_session(session.model, session.state_size)
    # Keep same session ID
    del _interactive_sessions[new_session.session_id]
    new_session.session_id = session_id
    _interactive_sessions[session_id] = new_session
    return new_session


def delete_interactive_session(session_id: str):
    """Delete session."""
    if session_id in _interactive_sessions:
        del _interactive_sessions[session_id]
