"""
Educational Visualization API Routes

Endpoints for step-by-step algorithm visualization:
- GET  /api/training-steps    : Training process breakdown
- POST /api/generate-steps    : Generation with step details
- GET  /api/transition-matrix : Probability matrix data
"""

from flask import Blueprint, request, jsonify

from .routes import _get_model, SAMPLES

education_bp = Blueprint('education', __name__)


@education_bp.route("/api/training-steps")
def get_training_steps():
    """
    Get step-by-step training process for educational visualization.

    Shows: Tokenization → N-grams → Transition counts → Probabilities
    """
    sample_id = request.args.get("sample", "truyen_ngan")
    order = int(request.args.get("order", 2))

    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    try:
        generator = _get_model(sample_id, order)
        steps = generator.get_training_steps()

        return jsonify({
            "sample": sample_id,
            "order": order,
            "steps": [
                {
                    "step_number": s.step_number,
                    "step_name": s.step_name,
                    "description": s.description,
                    "input_data": s.input_data,
                    "output_data": s.output_data
                }
                for s in steps
            ]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@education_bp.route("/api/generate-steps", methods=["POST"])
def generate_steps():
    """
    Generate text with step-by-step details for educational visualization.

    Shows each step: current state → candidates → random selection → next word
    """
    data = request.get_json()

    sample_id = data.get("sample", "truyen_ngan")
    order = int(data.get("order", 2))
    length = int(data.get("length", 15))

    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    try:
        generator = _get_model(sample_id, order)
        steps = generator.generate_with_steps(max_words=length)

        return jsonify({
            "sample": sample_id,
            "order": order,
            "steps": [
                {
                    "step_number": s.step_number,
                    "current_state": s.current_state,
                    "candidates": s.candidates,
                    "selected_word": s.selected_word,
                    "random_value": s.random_value,
                    "cumulative_text": s.cumulative_text
                }
                for s in steps
            ],
            "final_text": steps[-1].cumulative_text if steps else ""
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@education_bp.route("/api/transition-matrix")
def get_transition_matrix():
    """
    Get transition matrix data for visualization.

    Returns matrix showing P(next_word | state) for top states.
    """
    sample_id = request.args.get("sample", "truyen_ngan")
    order = int(request.args.get("order", 2))
    limit = int(request.args.get("limit", 15))

    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    try:
        generator = _get_model(sample_id, order)
        matrix = generator.get_transition_matrix(limit=limit)

        return jsonify({
            "sample": sample_id,
            "order": order,
            **matrix
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@education_bp.route("/api/dataset-preview")
def get_dataset_preview():
    """
    Get preview (first 50 words) of a dataset.
    
    Used for input section preview in split-view UI.
    """
    sample_id = request.args.get("sample", "truyen_ngan")
    
    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400
    
    try:
        generator = _get_model(sample_id, 1)  # Order doesn't matter for preview
        text = generator._original_text if hasattr(generator, '_original_text') else ""
        
        # Fallback: load from file
        if not text:
            from pathlib import Path
            DATA_DIR = Path(__file__).parent.parent / "data" / "samples"
            filepath = DATA_DIR / SAMPLES[sample_id]["file"]
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        
        # Get first 50 words
        words = text.split()
        preview_words = words[:50]
        preview = " ".join(preview_words)
        if len(words) > 50:
            preview += "..."
        
        return jsonify({
            "preview": preview,
            "word_count": len(words)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@education_bp.route("/api/tokenize", methods=["POST"])
def tokenize_text():
    """
    Tokenize text for visualization step.
    
    Takes custom text or loads from sample.
    """
    data = request.get_json()
    
    custom_text = data.get("text")
    sample_id = data.get("sample", "truyen_ngan")
    
    try:
        if custom_text:
            text = custom_text
        else:
            if sample_id not in SAMPLES:
                return jsonify({"error": f"Unknown sample: {sample_id}"}), 400
            
            from pathlib import Path
            DATA_DIR = Path(__file__).parent.parent / "data" / "samples"
            filepath = DATA_DIR / SAMPLES[sample_id]["file"]
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        
        # Simple tokenization (split by whitespace)
        tokens = text.split()
        
        return jsonify({
            "tokens": tokens,
            "count": len(tokens)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500
