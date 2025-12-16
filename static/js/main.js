/**
 * Main JavaScript for Markov Chain Text Generator - Generate Tab
 */

// DOM Elements
const sampleSelect = document.getElementById('sample-select');
const orderSlider = document.getElementById('order-slider');
const orderValue = document.getElementById('order-value');
const lengthSlider = document.getElementById('length-slider');
const lengthValue = document.getElementById('length-value');
const generateBtn = document.getElementById('generate-btn');
const resultsSection = document.getElementById('results-section');
const resultsContainer = document.getElementById('results-container');
const showGraphBtn = document.getElementById('show-graph-btn');

// Initialize
function init() {
    if (!orderSlider || !lengthSlider) return;

    orderSlider.addEventListener('input', () => {
        orderValue.textContent = orderSlider.value;
    });

    lengthSlider.addEventListener('input', () => {
        lengthValue.textContent = lengthSlider.value;
    });

    generateBtn.addEventListener('click', handleGenerate);

    if (showGraphBtn) {
        showGraphBtn.addEventListener('click', () => showGraph());
    }
}

async function handleGenerate() {
    const sample = sampleSelect.value;
    const order = parseInt(orderSlider.value);
    const length = parseInt(lengthSlider.value);

    setLoading(true);

    try {
        const result = await generateText(sample, order, length);
        displayResult(result, order);
        resultsSection.classList.remove('hidden');
    } catch (error) {
        displayError(error.message);
    } finally {
        setLoading(false);
    }
}

async function generateText(sample, order, length) {
    const response = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sample, order, length })
    });

    if (!response.ok) throw new Error('Lỗi khi sinh văn bản');
    return response.json();
}

function displayResult(result, order) {
    const stats = result.stats || {};
    const statusClass = result.success ? 'success' : 'error';

    resultsContainer.innerHTML = `
        <div class="result-card ${statusClass}">
            <div class="order-label">Order ${order}</div>
            ${result.success
                ? `<p class="generated-text">${escapeHtml(result.text)}</p>`
                : `<p class="text-red-600">${escapeHtml(result.error)}</p>`
            }
            <div class="mt-3 flex flex-wrap gap-2">
                <span class="stats-badge">📊 ${stats.num_states || 0} states</span>
                <span class="stats-badge">🔗 ${stats.num_transitions || 0} transitions</span>
                <span class="stats-badge">⏱️ ${stats.generation_time_ms || 0}ms</span>
            </div>
        </div>
    `;
}

function displayError(message) {
    resultsContainer.innerHTML = `
        <div class="result-card error">
            <p class="text-red-600">❌ ${escapeHtml(message)}</p>
        </div>
    `;
    resultsSection.classList.remove('hidden');
}

function setLoading(loading) {
    generateBtn.disabled = loading;
    generateBtn.innerHTML = loading
        ? '<div class="spinner"></div><span>Đang xử lý...</span>'
        : '<span>🎲</span><span>Sinh văn bản</span>';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

document.addEventListener('DOMContentLoaded', init);
