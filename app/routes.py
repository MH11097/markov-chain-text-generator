"""
Flask Routes for Markov Chain Text Generator API

Endpoints:
- GET  /              : Main page
- GET  /api/samples   : List available samples
- POST /api/generate  : Generate text with single order
- POST /api/compare   : Generate text with multiple orders for comparison
- GET  /api/graph     : Get transition graph data
"""

import os
import time
from typing import Dict, Any
from pathlib import Path

from flask import Blueprint, render_template, request, jsonify

from .markov_generator import VietnameseMarkovGenerator, GenerationResult
from .graph_builder import build_transition_graph

main_bp = Blueprint('main', __name__)

# Cache for trained models: {(sample_name, order): generator}
_model_cache: Dict[tuple, VietnameseMarkovGenerator] = {}

# Sample data directory
DATA_DIR = Path(__file__).parent.parent / "data" / "samples"

# Sample metadata (8 datasets)
SAMPLES = {
    # Classic literature
    "truyen_kieu": {"name": "Truyện Kiều - Nguyễn Du", "file": "truyen_kieu.txt"},
    "so_do": {"name": "Số Đỏ - Vũ Trọng Phụng", "file": "so_do.txt"},
    # Lyrics by genre
    "lyrics_nhac_tre": {"name": "V-Pop Hits", "file": "lyrics_nhac_tre.txt"},
    "lyrics_tru_tinh": {"name": "Ballad Trữ tình", "file": "lyrics_tru_tinh.txt"},
    "lyrics_rap_viet": {"name": "Rap Việt Underground", "file": "lyrics_rap_viet.txt"},
    # News categories
    "news_general": {"name": "Thời sự tổng hợp", "file": "news_general.txt"},
    "news_society": {"name": "Đời sống xã hội", "file": "news_society.txt"},
    "news_economy": {"name": "Kinh tế & Tài chính", "file": "news_economy.txt"},
}


def _load_sample(sample_id: str) -> str:
    """Load sample text from file."""
    if sample_id not in SAMPLES:
        raise ValueError(f"Unknown sample: {sample_id}")

    filepath = DATA_DIR / SAMPLES[sample_id]["file"]
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def _get_model(sample_id: str, order: int) -> VietnameseMarkovGenerator:
    """Get or create a trained model from cache."""
    cache_key = (sample_id, order)

    if cache_key not in _model_cache:
        text = _load_sample(sample_id)
        generator = VietnameseMarkovGenerator(state_size=order)
        generator.train(text)
        _model_cache[cache_key] = generator

    return _model_cache[cache_key]


@main_bp.route("/")
def index():
    """Serve main page."""
    return render_template("index.html")


@main_bp.route("/api/samples")
def get_samples():
    """Get list of available samples."""
    samples = [
        {"id": key, "name": val["name"]}
        for key, val in SAMPLES.items()
    ]
    return jsonify({"samples": samples})


@main_bp.route("/api/generate", methods=["POST"])
def generate():
    """
    Generate text using Markov Chain.

    Request body:
    {
        "sample": "truyen_ngan",
        "order": 2,
        "length": 50,
        "start_text": null  // optional
    }
    """
    data = request.get_json()

    sample_id = data.get("sample", "truyen_ngan")
    order = int(data.get("order", 2))
    length = int(data.get("length", 50))
    start_text = data.get("start_text")

    # Validate
    if order < 1 or order > 4:
        return jsonify({"error": "Order must be 1-4"}), 400
    if length < 10 or length > 200:
        return jsonify({"error": "Length must be 10-200"}), 400
    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    try:
        generator = _get_model(sample_id, order)
        result = generator.generate(max_words=length, start_text=start_text)
        stats = generator.get_stats()

        return jsonify({
            "success": result.success,
            "text": result.text,
            "error": result.error,
            "stats": {
                "order": stats.state_size if stats else order,
                "num_states": stats.num_states if stats else 0,
                "num_transitions": stats.num_transitions if stats else 0,
                "generation_time_ms": round(result.generation_time_ms, 2)
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@main_bp.route("/api/compare", methods=["POST"])
def compare():
    """
    Generate text with multiple orders for comparison.

    Request body:
    {
        "sample": "truyen_ngan",
        "orders": [1, 2, 3],
        "length": 50
    }
    """
    data = request.get_json()

    sample_id = data.get("sample", "truyen_ngan")
    orders = data.get("orders", [1, 2, 3])
    length = int(data.get("length", 50))

    # Validate
    if not isinstance(orders, list) or len(orders) == 0:
        return jsonify({"error": "Orders must be a non-empty list"}), 400
    if any(o < 1 or o > 4 for o in orders):
        return jsonify({"error": "All orders must be 1-4"}), 400
    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    results = []

    for order in orders:
        try:
            generator = _get_model(sample_id, order)
            result = generator.generate(max_words=length)
            stats = generator.get_stats()

            results.append({
                "order": order,
                "success": result.success,
                "text": result.text,
                "error": result.error,
                "stats": {
                    "num_states": stats.num_states if stats else 0,
                    "num_transitions": stats.num_transitions if stats else 0,
                    "generation_time_ms": round(result.generation_time_ms, 2)
                }
            })
        except Exception as e:
            results.append({
                "order": order,
                "success": False,
                "text": "",
                "error": str(e),
                "stats": {}
            })

    return jsonify({"results": results})


@main_bp.route("/api/graph")
def get_graph():
    """Get transition graph data for visualization."""
    sample_id = request.args.get("sample", "truyen_ngan")
    order = int(request.args.get("order", 2))
    word = request.args.get("word")
    max_nodes = int(request.args.get("max_nodes", 20))

    if sample_id not in SAMPLES:
        return jsonify({"error": f"Unknown sample: {sample_id}"}), 400

    try:
        generator = _get_model(sample_id, order)
        if generator.model is None:
            return jsonify({"error": "Model not trained"}), 500

        graph = build_transition_graph(generator.model, start_word=word, max_nodes=max_nodes)
        return jsonify(graph.to_dict())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


