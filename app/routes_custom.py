"""
Custom Model API Routes

Endpoints for training and using custom Markov models
on user-provided Vietnamese text.

- POST   /api/custom/train    : Train model on custom text
- POST   /api/custom/generate : Generate text from custom model
- DELETE /api/custom/clear    : Delete custom model session
"""

from flask import Blueprint, request, jsonify

from .custom_model_session import (
    train_custom_model,
    get_custom_session,
    delete_custom_session,
)
from .interactive_session import create_interactive_session

custom_bp = Blueprint('custom', __name__)


@custom_bp.route("/api/custom/train", methods=["POST"])
def custom_train():
    """
    Train a new Markov model on user-provided text.

    Input: {text: string, order: int}
    Output: {session_id, text_preview, stats: {word_count, state_count, training_time}}
    """
    data = request.get_json() or {}

    text = data.get("text", "")
    order = int(data.get("order", 2))

    if not text:
        return jsonify({"error": "Text is required"}), 400

    try:
        session = train_custom_model(text, order)
        return jsonify(session.to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Training failed: {str(e)}"}), 500


@custom_bp.route("/api/custom/generate", methods=["POST"])
def custom_generate():
    """
    Generate text using a custom trained model.

    Input: {session_id, length: int}
    Output: {text, session_id}
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    length = int(data.get("length", 50))

    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    session = get_custom_session(session_id)
    if not session:
        return jsonify({"error": "Session not found or expired"}), 404

    text = session.generate(length=length)
    if not text:
        return jsonify({"error": "Could not generate text. Try again or use different settings."}), 500

    return jsonify({
        "session_id": session_id,
        "text": text
    })


@custom_bp.route("/api/custom/clear", methods=["DELETE", "POST"])
def custom_clear():
    """
    Delete a custom model session.

    Input: {session_id}
    Output: {success: bool}
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    deleted = delete_custom_session(session_id)
    return jsonify({"success": deleted})


@custom_bp.route("/api/custom/interactive/start", methods=["POST"])
def custom_interactive_start():
    """
    Start interactive mode with a custom trained model.

    Input: {session_id}
    Output: Same as /api/interactive/start
    """
    data = request.get_json() or {}

    session_id = data.get("session_id")
    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    custom_session = get_custom_session(session_id)
    if not custom_session:
        return jsonify({"error": "Custom model session not found or expired"}), 404

    # Create interactive session using custom model
    interactive = create_interactive_session(
        custom_session.model,
        custom_session.state_size
    )

    return jsonify(interactive.to_dict())
