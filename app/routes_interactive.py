"""
Interactive Mode API Routes

Endpoints for interactive text generation where users
manually select each next word from candidates.

- POST /api/interactive/start    : Start interactive session
- POST /api/interactive/select   : Select next word
- POST /api/interactive/reset    : Reset session
"""

from flask import Blueprint, request, jsonify

from .routes import _get_model, SAMPLES
from .interactive_session import (
    create_interactive_session,
    get_interactive_session,
    reset_interactive_session,
)

interactive_bp = Blueprint('interactive', __name__)


@interactive_bp.route("/api/interactive/start", methods=["POST"])
def interactive_start():
    """
    Start a new interactive text generation session.

    Input: {sample, order} OR {custom_text, order}
    Output: {session_id, current_text, candidates, word_count, is_complete}
    """
    data = request.get_json() or {}

    order = int(data.get("order", 2))
    custom_text = data.get("custom_text")
    sample_id = data.get("sample", "truyen_ngan")

    try:
        if custom_text:
            # Train a new model from custom text
            from .markov_generator import VietnameseMarkovGenerator
            generator = VietnameseMarkovGenerator(state_size=order)
            generator.train(custom_text)
            model = generator.model
        else:
            # Use cached model from sample
            if sample_id not in SAMPLES:
                return jsonify({"error": f"Unknown sample: {sample_id}"}), 400
            generator = _get_model(sample_id, order)
            model = generator.model

        session = create_interactive_session(model, order)
        return jsonify(session.to_dict())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@interactive_bp.route("/api/interactive/select", methods=["POST"])
def interactive_select():
    """
    Select next word in interactive session.

    Input: {session_id, selected_word}
    Output: {session_id, current_text, candidates, word_count, is_complete}
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    selected_word = data.get("selected_word")

    if not session_id:
        return jsonify({"error": "session_id required"}), 400
    if not selected_word:
        return jsonify({"error": "selected_word required"}), 400

    session = get_interactive_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404

    if not session.select_word(selected_word):
        return jsonify({"error": f"Invalid word: {selected_word}"}), 400

    return jsonify(session.to_dict())


@interactive_bp.route("/api/interactive/reset", methods=["POST"])
def interactive_reset():
    """
    Reset interactive session to start fresh.

    Input: {session_id}
    Output: {session_id, current_text, candidates, word_count, is_complete}
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    session = reset_interactive_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404

    return jsonify(session.to_dict())


@interactive_bp.route("/api/interactive/candidates", methods=["POST"])
def interactive_candidates():
    """
    Get current candidates for a session (for visualization).

    Input: {session_id}
    Output: {candidates: [...], current_state: [...]}
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    session = get_interactive_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404

    return jsonify({
        "candidates": session.get_candidates(),
        "current_state": session.current_state,
        "current_text": session.get_current_text(),
        "word_count": len(session.generated_words)
    })
