/**
 * Custom Text Input - Train models on user-provided text
 */

// DOM Elements
const customTextInput = document.getElementById('custom-text-input');
const customCharCount = document.getElementById('custom-char-count');
const trainCustomBtn = document.getElementById('train-custom-btn');
const clearCustomBtn = document.getElementById('clear-custom-btn');
const customModelStats = document.getElementById('custom-model-stats');
const customStatsText = document.getElementById('custom-stats-text');
const generateCustomBtn = document.getElementById('generate-custom-btn');
const interactiveCustomBtn = document.getElementById('interactive-custom-btn');
const customGeneratedText = document.getElementById('custom-generated-text');

// Session state
let customSessionId = null;

function initCustomText() {
    if (!customTextInput) return;

    // Character count
    customTextInput.addEventListener('input', updateCharCount);

    // Button handlers
    if (trainCustomBtn) trainCustomBtn.addEventListener('click', trainCustomModel);
    if (clearCustomBtn) clearCustomBtn.addEventListener('click', clearCustomModel);
    if (generateCustomBtn) generateCustomBtn.addEventListener('click', generateFromCustom);
    if (interactiveCustomBtn) interactiveCustomBtn.addEventListener('click', startCustomInteractive);
}

function updateCharCount() {
    const count = customTextInput.value.length;
    customCharCount.textContent = count;

    // Visual feedback
    if (count >= 200) {
        customCharCount.classList.remove('text-red-500');
        customCharCount.classList.add('text-green-600');
    } else {
        customCharCount.classList.remove('text-green-600');
        customCharCount.classList.add('text-red-500');
    }
}

async function trainCustomModel() {
    const text = customTextInput.value;
    const learnOrderSlider = document.getElementById('learn-order-slider');
    const order = learnOrderSlider?.value || 2;

    if (text.length < 200) {
        alert('Văn bản quá ngắn. Cần tối thiểu 200 ký tự.');
        return;
    }

    trainCustomBtn.disabled = true;
    trainCustomBtn.textContent = '⏳ Đang train...';

    try {
        const response = await fetch('/api/custom/train', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, order: parseInt(order) })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            return;
        }

        customSessionId = data.session_id;

        // Update UI
        customStatsText.textContent = ` | ${data.stats.word_count} từ | ${data.stats.state_count} states | ${data.stats.training_time}s`;
        customModelStats.classList.remove('hidden');
        clearCustomBtn.disabled = false;
        customTextInput.disabled = true;

    } catch (error) {
        alert('Lỗi: ' + error.message);
    } finally {
        trainCustomBtn.disabled = false;
        trainCustomBtn.textContent = '🎓 Train Model';
    }
}

async function clearCustomModel() {
    if (!customSessionId) return;

    try {
        await fetch('/api/custom/clear', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: customSessionId })
        });
    } catch (e) {
        // Ignore errors on clear
    }

    // Reset UI
    customSessionId = null;
    customModelStats.classList.add('hidden');
    customGeneratedText.classList.add('hidden');
    clearCustomBtn.disabled = true;
    customTextInput.disabled = false;
    customTextInput.value = '';
    updateCharCount();
}

async function generateFromCustom() {
    if (!customSessionId) return;

    generateCustomBtn.disabled = true;
    generateCustomBtn.textContent = '⏳ Đang sinh...';

    try {
        const response = await fetch('/api/custom/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: customSessionId, length: 50 })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            return;
        }

        // Show generated text
        customGeneratedText.classList.remove('hidden');
        customGeneratedText.querySelector('div').textContent = data.text;

    } catch (error) {
        alert('Lỗi: ' + error.message);
    } finally {
        generateCustomBtn.disabled = false;
        generateCustomBtn.textContent = '🎲 Sinh văn bản';
    }
}

async function startCustomInteractive() {
    if (!customSessionId) return;

    interactiveCustomBtn.disabled = true;
    interactiveCustomBtn.textContent = '⏳ Đang tải...';

    try {
        const response = await fetch('/api/custom/interactive/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ session_id: customSessionId })
        });
        const data = await response.json();

        if (data.error) {
            alert('Lỗi: ' + data.error);
            return;
        }

        // Use global interactive session from interactive.js
        if (typeof currentSessionId !== 'undefined') {
            currentSessionId = data.session_id;
        }
        if (typeof updateInteractiveUI === 'function') {
            updateInteractiveUI(data);
        }

        // Show interactive session, hide placeholder
        const interactiveSession = document.getElementById('interactive-session');
        const interactivePlaceholder = document.getElementById('interactive-placeholder');
        if (interactiveSession) interactiveSession.classList.remove('hidden');
        if (interactivePlaceholder) interactivePlaceholder.classList.add('hidden');

        // Scroll to interactive section
        const interactiveSection = document.querySelector('#interactive-session')?.closest('.bg-white');
        if (interactiveSection) {
            interactiveSection.scrollIntoView({ behavior: 'smooth' });
        }

    } catch (error) {
        alert('Lỗi: ' + error.message);
    } finally {
        interactiveCustomBtn.disabled = false;
        interactiveCustomBtn.textContent = '🎮 Interactive';
    }
}

// Initialize when DOM ready
document.addEventListener('DOMContentLoaded', initCustomText);
