/**
 * Learn Tab - Educational Visualization for Markov Chain
 */

// DOM Elements
const tabGenerate = document.getElementById('tab-generate');
const tabLearn = document.getElementById('tab-learn');
const contentGenerate = document.getElementById('content-generate');
const contentLearn = document.getElementById('content-learn');

const learnSampleSelect = document.getElementById('learn-sample-select');
const learnOrderSlider = document.getElementById('learn-order-slider');
const learnOrderValue = document.getElementById('learn-order-value');

const loadTrainingBtn = document.getElementById('load-training-btn');
const generateStepsBtn = document.getElementById('generate-steps-btn');
const loadMatrixBtn = document.getElementById('load-matrix-btn');

const trainingSection = document.getElementById('training-section');
const trainingStepsContainer = document.getElementById('training-steps-container');
const generationStepsContainer = document.getElementById('generation-steps-container');
const matrixContainer = document.getElementById('matrix-container');

// Tab switching
function initTabs() {
    tabGenerate.addEventListener('click', () => switchTab('generate'));
    tabLearn.addEventListener('click', () => switchTab('learn'));
}

function switchTab(tab) {
    if (tab === 'generate') {
        tabGenerate.classList.add('active', 'text-blue-600', 'border-b-2', 'border-blue-600');
        tabGenerate.classList.remove('text-gray-500');
        tabLearn.classList.remove('active', 'text-blue-600', 'border-b-2', 'border-blue-600');
        tabLearn.classList.add('text-gray-500');
        contentGenerate.classList.remove('hidden');
        contentLearn.classList.add('hidden');
    } else {
        tabLearn.classList.add('active', 'text-blue-600', 'border-b-2', 'border-blue-600');
        tabLearn.classList.remove('text-gray-500');
        tabGenerate.classList.remove('active', 'text-blue-600', 'border-b-2', 'border-blue-600');
        tabGenerate.classList.add('text-gray-500');
        contentLearn.classList.remove('hidden');
        contentGenerate.classList.add('hidden');
    }
}

// Initialize Learn tab
function initLearn() {
    // Null guards - elements may not exist on page
    if (!tabGenerate || !tabLearn || !learnOrderSlider) {
        console.warn('Learn tab elements not found, skipping initialization');
        return;
    }

    initTabs();

    if (learnOrderSlider && learnOrderValue) {
        learnOrderSlider.addEventListener('input', () => {
            learnOrderValue.textContent = learnOrderSlider.value;
        });
    }

    if (loadTrainingBtn) loadTrainingBtn.addEventListener('click', loadTrainingSteps);
    if (generateStepsBtn) generateStepsBtn.addEventListener('click', loadGenerationSteps);
    if (loadMatrixBtn) loadMatrixBtn.addEventListener('click', loadTransitionMatrix);
}

// Load Training Steps
async function loadTrainingSteps() {
    const sample = learnSampleSelect.value;
    const order = learnOrderSlider.value;

    loadTrainingBtn.disabled = true;
    loadTrainingBtn.textContent = '⏳ Đang tải...';

    try {
        const response = await fetch(`/api/training-steps?sample=${sample}&order=${order}`);
        const data = await response.json();

        if (data.error) {
            trainingStepsContainer.innerHTML = `<p class="text-red-500">${data.error}</p>`;
            return;
        }

        renderTrainingSteps(data.steps);
        trainingSection.classList.remove('hidden');
    } catch (error) {
        trainingStepsContainer.innerHTML = `<p class="text-red-500">Lỗi: ${error.message}</p>`;
    } finally {
        loadTrainingBtn.disabled = false;
        loadTrainingBtn.textContent = '📖 Xem quá trình Training';
    }
}

function renderTrainingSteps(steps) {
    let html = '<div class="space-y-4">';

    steps.forEach(step => {
        html += `
            <div class="border-l-4 border-blue-500 pl-4 py-2">
                <h3 class="font-bold text-lg text-blue-700">
                    Bước ${step.step_number}: ${step.step_name}
                </h3>
                <p class="text-gray-600 mb-2">${step.description}</p>
                <div class="grid md:grid-cols-2 gap-4">
                    <div class="bg-gray-50 p-3 rounded">
                        <span class="text-xs text-gray-500">Input:</span>
                        <pre class="text-sm overflow-x-auto">${formatData(step.input_data)}</pre>
                    </div>
                    <div class="bg-green-50 p-3 rounded">
                        <span class="text-xs text-gray-500">Output:</span>
                        <pre class="text-sm overflow-x-auto">${formatData(step.output_data)}</pre>
                    </div>
                </div>
            </div>
        `;
    });

    html += '</div>';
    trainingStepsContainer.innerHTML = html;
}

// Load Generation Steps
async function loadGenerationSteps() {
    const sample = learnSampleSelect.value;
    const order = learnOrderSlider.value;

    generateStepsBtn.disabled = true;
    generateStepsBtn.textContent = '⏳ Đang sinh...';

    try {
        const response = await fetch('/api/generate-steps', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sample, order: parseInt(order), length: 10 })
        });
        const data = await response.json();

        if (data.error) {
            generationStepsContainer.innerHTML = `<p class="text-red-500">${data.error}</p>`;
            return;
        }

        renderGenerationSteps(data.steps, data.final_text);
    } catch (error) {
        generationStepsContainer.innerHTML = `<p class="text-red-500">Lỗi: ${error.message}</p>`;
    } finally {
        generateStepsBtn.disabled = false;
        generateStepsBtn.textContent = '▶️ Chạy từng bước';
    }
}

function renderGenerationSteps(steps, finalText) {
    let html = `
        <div class="mb-4 p-3 bg-green-100 rounded-lg">
            <span class="font-bold">Kết quả cuối:</span> ${escapeHtml(finalText)}
        </div>
        <div class="space-y-3">
    `;

    steps.forEach(step => {
        const candidatesHtml = Object.entries(step.candidates)
            .map(([word, prob]) => {
                const width = Math.round(prob * 100);
                const isSelected = word === step.selected_word;
                return `
                    <div class="flex items-center gap-2 ${isSelected ? 'font-bold text-green-700' : ''}">
                        <span class="w-20 truncate">${escapeHtml(word)}</span>
                        <div class="flex-1 bg-gray-200 rounded h-4">
                            <div class="bg-${isSelected ? 'green' : 'blue'}-500 h-4 rounded" style="width: ${width}%"></div>
                        </div>
                        <span class="w-12 text-right">${(prob * 100).toFixed(0)}%</span>
                        ${isSelected ? '✓' : ''}
                    </div>
                `;
            }).join('');

        html += `
            <div class="border rounded-lg p-3 ${step.step_number === steps.length ? 'border-green-500 bg-green-50' : ''}">
                <div class="flex justify-between items-center mb-2">
                    <span class="font-bold text-purple-700">Bước ${step.step_number}</span>
                    <span class="text-sm text-gray-500">🎲 Random: ${step.random_value}</span>
                </div>
                <div class="mb-2">
                    <span class="text-sm text-gray-600">State:</span>
                    <code class="bg-gray-100 px-2 py-1 rounded">${step.current_state.join(' → ')}</code>
                </div>
                <div class="mb-2">
                    <span class="text-sm text-gray-600">Candidates:</span>
                    <div class="mt-1 space-y-1">${candidatesHtml}</div>
                </div>
                <div class="text-sm">
                    <span class="text-gray-600">Văn bản:</span>
                    <span class="italic">${escapeHtml(step.cumulative_text)}</span>
                </div>
            </div>
        `;
    });

    html += '</div>';
    generationStepsContainer.innerHTML = html;
}

// Load Transition Matrix
async function loadTransitionMatrix() {
    const sample = learnSampleSelect.value;
    const order = learnOrderSlider.value;

    loadMatrixBtn.disabled = true;
    loadMatrixBtn.textContent = '⏳ Đang tải...';

    try {
        const response = await fetch(`/api/transition-matrix?sample=${sample}&order=${order}&limit=10`);
        const data = await response.json();

        if (data.error) {
            matrixContainer.innerHTML = `<p class="text-red-500">${data.error}</p>`;
            return;
        }

        renderTransitionMatrix(data);
    } catch (error) {
        matrixContainer.innerHTML = `<p class="text-red-500">Lỗi: ${error.message}</p>`;
    } finally {
        loadMatrixBtn.disabled = false;
        loadMatrixBtn.textContent = 'Tải ma trận';
    }
}

function renderTransitionMatrix(data) {
    if (data.data.length === 0) {
        matrixContainer.innerHTML = '<p class="text-gray-500">Không có dữ liệu</p>';
        return;
    }

    let html = `
        <p class="text-sm text-gray-600 mb-2">
            Mỗi ô hiển thị P(cột | hàng) - xác suất từ tiếp theo khi ở trạng thái hàng
        </p>
        <div class="overflow-x-auto">
            <table class="min-w-full border-collapse text-sm">
                <thead>
                    <tr>
                        <th class="border p-2 bg-gray-100">State ↓ / Next →</th>
                        ${data.columns.map(col => `<th class="border p-2 bg-gray-50">${escapeHtml(col)}</th>`).join('')}
                    </tr>
                </thead>
                <tbody>
    `;

    data.data.forEach(row => {
        html += `<tr><td class="border p-2 font-medium bg-gray-50">${escapeHtml(row.state)}</td>`;
        data.columns.forEach(col => {
            const prob = row.transitions[col] || 0;
            const intensity = Math.round(prob * 255);
            const bgColor = prob > 0 ? `rgba(34, 197, 94, ${prob})` : 'white';
            html += `<td class="border p-2 text-center" style="background-color: ${bgColor}">${prob > 0 ? prob.toFixed(2) : '-'}</td>`;
        });
        html += '</tr>';
    });

    html += '</tbody></table></div>';
    matrixContainer.innerHTML = html;
}

// Helpers
function formatData(data) {
    if (typeof data === 'string') return escapeHtml(data);
    return escapeHtml(JSON.stringify(data, null, 2));
}

function escapeHtml(text) {
    if (typeof text !== 'string') text = String(text);
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize when DOM ready
document.addEventListener('DOMContentLoaded', initLearn);
