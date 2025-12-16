/**
 * Interactive Mode - User manually selects each word
 */

// DOM Elements
const startInteractiveBtn = document.getElementById('start-interactive-btn');
const resetInteractiveBtn = document.getElementById('reset-interactive-btn');
const finishInteractiveBtn = document.getElementById('finish-interactive-btn');
const interactiveSession = document.getElementById('interactive-session');
const interactivePlaceholder = document.getElementById('interactive-placeholder');
const interactiveText = document.getElementById('interactive-text');
const interactiveCandidates = document.getElementById('interactive-candidates');
const interactiveWordCount = document.getElementById('interactive-word-count');
const interactiveStatus = document.getElementById('interactive-status');

// Session state
let currentSessionId = null;

function initInteractive() {
    if (!startInteractiveBtn) return;

    startInteractiveBtn.addEventListener('click', startInteractiveSession);
    if (resetInteractiveBtn) resetInteractiveBtn.addEventListener('click', resetInteractiveSession);
    if (finishInteractiveBtn) finishInteractiveBtn.addEventListener('click', finishInteractiveSession);
}

async function startInteractiveSession() {
    // Get settings from learn tab controls
    const learnSampleSelect = document.getElementById('learn-sample-select');
    const learnOrderSlider = document.getElementById('learn-order-slider');

    const sample = learnSampleSelect?.value || 'truyen_ngan';
    const order = learnOrderSlider?.value || 2;

    startInteractiveBtn.disabled = true;
    startInteractiveBtn.textContent = '⏳ Đang tải...';

    try {
        const response = await fetch('/api/interactive/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sample, order: parseInt(order) })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            return;
        }

        currentSessionId = data.session_id;
        updateInteractiveUI(data);

        // Show session UI, hide placeholder
        interactiveSession.classList.remove('hidden');
        interactivePlaceholder.classList.add('hidden');

    } catch (error) {
        alert('Lỗi: ' + error.message);
    } finally {
        startInteractiveBtn.disabled = false;
        startInteractiveBtn.textContent = '🚀 Bắt đầu';
    }
}

async function selectWord(word) {
    if (!currentSessionId) return;

    // Disable all candidate buttons during request
    const buttons = interactiveCandidates.querySelectorAll('button');
    buttons.forEach(btn => btn.disabled = true);

    try {
        const response = await fetch('/api/interactive/select', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: currentSessionId, selected_word: word })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            buttons.forEach(btn => btn.disabled = false);
            return;
        }

        updateInteractiveUI(data);

    } catch (error) {
        alert('Lỗi: ' + error.message);
        buttons.forEach(btn => btn.disabled = false);
    }
}

async function resetInteractiveSession() {
    if (!currentSessionId) return;

    resetInteractiveBtn.disabled = true;

    try {
        const response = await fetch('/api/interactive/reset', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: currentSessionId })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            return;
        }

        updateInteractiveUI(data);

    } catch (error) {
        alert('Lỗi: ' + error.message);
    } finally {
        resetInteractiveBtn.disabled = false;
    }
}

function finishInteractiveSession() {
    interactiveSession.classList.add('hidden');
    interactivePlaceholder.classList.remove('hidden');
    currentSessionId = null;
}

function updateInteractiveUI(data) {
    // Update current text
    interactiveText.innerHTML = data.current_text
        ? `<span class="text-gray-800">${escapeHtmlInteractive(data.current_text)}</span><span class="animate-pulse text-indigo-500">|</span>`
        : '<span class="text-gray-400">Đang tải...</span>';

    // Update word count
    interactiveWordCount.textContent = data.word_count || 0;

    // Update status
    if (data.is_complete) {
        interactiveStatus.innerHTML = '<span class="text-green-600 font-medium">✅ Hoàn thành!</span>';
    } else {
        interactiveStatus.innerHTML = '';
    }

    // Render candidates
    renderCandidates(data.candidates || []);
}

function renderCandidates(candidates) {
    if (candidates.length === 0) {
        interactiveCandidates.innerHTML = `
            <div class="col-span-full text-center py-4 text-gray-500">
                Không còn từ nào để chọn. Nhấn "Hoàn thành" hoặc "Làm lại".
            </div>
        `;
        return;
    }

    let html = '';
    candidates.forEach(({ word, probability }) => {
        const percent = Math.round(probability * 100);
        const barWidth = Math.max(percent, 5);

        html += `
            <button onclick="selectWord('${escapeHtmlInteractive(word).replace(/'/g, "\\'")}')"
                    class="candidate-btn relative p-3 border-2 border-gray-200 rounded-lg hover:border-indigo-500 hover:bg-indigo-50 transition-all text-left overflow-hidden">
                <div class="absolute bottom-0 left-0 h-1 bg-indigo-400 transition-all" style="width: ${barWidth}%"></div>
                <div class="font-medium text-gray-800 truncate">${escapeHtmlInteractive(word)}</div>
                <div class="text-sm text-gray-500">${percent}%</div>
            </button>
        `;
    });

    interactiveCandidates.innerHTML = html;
}

function escapeHtmlInteractive(text) {
    if (typeof text !== 'string') text = String(text);
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Initialize when DOM ready
document.addEventListener('DOMContentLoaded', initInteractive);
