"""
Educational Visualization Module for Markov Chain

Provides step-by-step visualization of training and generation processes
to help learners understand how Markov Chain works.
"""

import random
from dataclasses import dataclass, asdict
from typing import Dict, Any, List, Optional

from .vietnamese_tokenizer import tokenize, detokenize


@dataclass
class TrainingStep:
    """A single step in the training process for visualization."""
    step_number: int
    step_name: str
    description: str
    input_data: Any
    output_data: Any

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class GenerationStep:
    """A single step in the generation process for visualization."""
    step_number: int
    current_state: List[str]
    candidates: Dict[str, float]  # word -> probability
    selected_word: str
    random_value: float
    cumulative_text: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def get_training_steps(text: str, state_size: int) -> List[TrainingStep]:
    """
    Get step-by-step breakdown of training process for educational visualization.

    Args:
        text: Sample text to demonstrate training
        state_size: Order of the Markov Chain

    Returns:
        List of TrainingStep showing: tokenization → n-grams → transitions → probabilities
    """
    if not text:
        return []

    # Use first 200 chars for demo
    demo_text = text[:200]

    # Step 1: Tokenization
    tokens = tokenize(demo_text)
    step1 = TrainingStep(
        step_number=1,
        step_name="Tokenization",
        description="Tách văn bản thành các từ (word segmentation)",
        input_data=demo_text[:100] + ("..." if len(demo_text) > 100 else ""),
        output_data=tokens[:10]
    )

    # Step 2: Build N-grams
    ngrams = []
    for i in range(len(tokens) - state_size):
        state = tuple(tokens[i:i + state_size])
        next_word = tokens[i + state_size]
        ngrams.append({"state": list(state), "next": next_word})

    step2 = TrainingStep(
        step_number=2,
        step_name=f"Build {state_size}-grams",
        description=f"Tạo các chuỗi {state_size} từ liên tiếp (states)",
        input_data=tokens[:10],
        output_data=ngrams[:5]
    )

    # Step 3: Count Transitions
    transition_counts: Dict[str, Dict[str, int]] = {}
    for ng in ngrams:
        state_key = " → ".join(ng["state"])
        if state_key not in transition_counts:
            transition_counts[state_key] = {}
        next_word = ng["next"]
        transition_counts[state_key][next_word] = transition_counts[state_key].get(next_word, 0) + 1

    transitions_list = []
    for state, nexts in list(transition_counts.items())[:5]:
        for word, count in nexts.items():
            transitions_list.append({"from": state, "to": word, "count": count})

    step3 = TrainingStep(
        step_number=3,
        step_name="Count Transitions",
        description="Đếm số lần chuyển đổi từ state sang từ tiếp theo",
        input_data=ngrams[:5],
        output_data=transitions_list[:8]
    )

    # Step 4: Calculate Probabilities
    probabilities = []
    for state, nexts in list(transition_counts.items())[:3]:
        total = sum(nexts.values())
        for word, count in nexts.items():
            prob = round(count / total, 2)
            probabilities.append({"from": state, "to": word, "probability": prob})

    step4 = TrainingStep(
        step_number=4,
        step_name="Calculate Probabilities",
        description="Tính xác suất chuyển đổi P(next|state)",
        input_data=transitions_list[:5],
        output_data=probabilities[:8]
    )

    return [step1, step2, step3, step4]


def get_transition_matrix(model, limit: int = 20) -> Dict[str, Any]:
    """
    Get transition matrix data for visualization.

    Args:
        model: Trained markovify model
        limit: Max number of rows to return

    Returns:
        Dict with rows (states), columns (next words), and probability data
    """
    if model is None:
        return {"rows": [], "columns": [], "data": []}

    chain = model.chain
    model_dict = chain.model

    all_next_words = set()
    state_transitions = {}

    for state, next_words in list(model_dict.items())[:limit * 2]:
        if state == "___BEGIN__" or not isinstance(state, tuple):
            continue
        state_key = " → ".join(str(s) for s in state if s != "___BEGIN__")
        if not state_key:
            continue

        total = sum(next_words.values())
        state_transitions[state_key] = {}

        for word, count in next_words.items():
            if word == "___END__":
                continue
            all_next_words.add(word)
            state_transitions[state_key][word] = round(count / total, 3)

    columns = sorted(list(all_next_words))[:15]
    rows = list(state_transitions.keys())[:limit]

    data = []
    for row in rows:
        row_data = {"state": row, "transitions": {}}
        for col in columns:
            row_data["transitions"][col] = state_transitions.get(row, {}).get(col, 0)
        data.append(row_data)

    return {"rows": rows, "columns": columns, "data": data}


def generate_with_steps(model, state_size: int, max_words: int = 20) -> List[GenerationStep]:
    """
    Generate text with step-by-step details for educational visualization.

    Args:
        model: Trained markovify model
        state_size: Order of the Markov Chain
        max_words: Maximum words to generate

    Returns:
        List of GenerationStep showing each decision in the generation process
    """
    if model is None:
        return []

    chain = model.chain
    model_dict = chain.model

    steps = []
    generated_words = []

    # Find a starting state - try states with BEGIN marker first, then any tuple
    start_states = [s for s in model_dict.keys()
                   if isinstance(s, tuple) and "___BEGIN__" in s]
    if not start_states:
        start_states = [s for s in model_dict.keys() if isinstance(s, tuple)]

    if not start_states:
        return []

    # Try multiple states until we find one that works
    current_state = None
    random.shuffle(start_states)
    for candidate in start_states[:10]:  # Try up to 10 candidates
        filtered = [w for w in candidate if w != "___BEGIN__"]
        if filtered:
            current_state = list(filtered)
            break

    if not current_state:
        # Fallback: use first word from any state
        for s in start_states:
            words = [w for w in s if w not in ("___BEGIN__", "___END__")]
            if words:
                current_state = [words[0]]
                break

    if not current_state:
        return []

    generated_words.extend(current_state)

    for step_num in range(max_words):
        state_tuple = tuple(current_state[-state_size:])

        if state_tuple not in model_dict:
            break

        next_words = model_dict[state_tuple]
        total = sum(next_words.values())

        candidates = {}
        for word, count in next_words.items():
            if word != "___END__":
                candidates[word] = round(count / total, 3)

        if not candidates:
            break

        rand_val = random.random()
        cumulative = 0
        selected = None

        for word, prob in candidates.items():
            cumulative += prob
            if rand_val <= cumulative:
                selected = word
                break

        if selected is None:
            selected = list(candidates.keys())[0]

        generated_words.append(selected)

        steps.append(GenerationStep(
            step_number=step_num + 1,
            current_state=list(current_state[-state_size:]),
            candidates=dict(sorted(candidates.items(), key=lambda x: -x[1])[:5]),
            selected_word=selected,
            random_value=round(rand_val, 3),
            cumulative_text=detokenize(" ".join(generated_words))
        ))

        current_state.append(selected)

        if len(steps) >= max_words:
            break

    return steps
