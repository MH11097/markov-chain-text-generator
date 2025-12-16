/**
 * Visualization Engine - Minimalist Theme
 * Shows preprocessing steps (tokenization, n-gram) and stacked probability bar
 */

class VisualizationEngine {
    constructor() {
        // State
        this.mode = 'auto';
        this.isRunning = false;
        this.sessionId = null;
        this.words = [];
        this.probabilities = [];
        this.startTime = null;
        this.currentSource = 'dataset';
        this.uploadedText = null;

        // Speed settings
        this.speedSettings = { 1: 1500, 2: 800, 3: 300 };
        this.delay = this.speedSettings[2];

        this.initDOMReferences();
        this.init();
    }

    initDOMReferences() {
        // Main containers
        this.vizPlaceholder = document.getElementById('viz-placeholder');
        this.vizContainer = document.getElementById('viz-container');

        // Steps
        this.stepTokenize = document.getElementById('step-tokenize');
        this.stepNgram = document.getElementById('step-ngram');
        this.stepGenerate = document.getElementById('step-generate');

        // Tokenize elements
        this.tokenDisplay = document.getElementById('token-display');
        this.tokenizeStatus = document.getElementById('tokenize-status');

        // N-gram elements
        this.ngramStatus = document.getElementById('ngram-status');
        this.ngramOrder = document.getElementById('ngram-order');
        this.ngramStates = document.getElementById('ngram-states');

        // Generate elements
        this.generateStatus = document.getElementById('generate-status');
        this.currentState = document.getElementById('current-state');
        this.candidatesGrid = document.getElementById('candidates-grid');

        // Output
        this.outputSection = document.getElementById('output-section');
        this.generatedText = document.getElementById('generated-text');

        // Stats
        this.statWords = document.getElementById('stat-words');
        this.statUnique = document.getElementById('stat-unique');
        this.statAvgProb = document.getElementById('stat-avg-prob');
        this.statTime = document.getElementById('stat-time');
        this.generationStatus = document.getElementById('generation-status');
        this.copyBtn = document.getElementById('copy-btn');

        // Controls
        this.startBtn = document.getElementById('viz-start-btn');
        this.resetBtn = document.getElementById('viz-reset-btn');
    }

    init() {
        this.setupEventListeners();
        this.setupFileUpload();
        this.loadDatasetPreview();
    }

    setupEventListeners() {
        this.setupSourceToggle();

        // Dataset select
        const datasetSelect = document.getElementById('dataset-select');
        if (datasetSelect) {
            datasetSelect.addEventListener('change', () => this.loadDatasetPreview());
        }

        // Custom text
        const customTextArea = document.getElementById('custom-text-area');
        const charCount = document.getElementById('char-count');
        if (customTextArea && charCount) {
            customTextArea.addEventListener('input', () => {
                charCount.textContent = customTextArea.value.length;
                this.updatePreview(customTextArea.value);
            });
        }

        this.setupSliders();

        // Mode selection
        const modeOptions = document.querySelectorAll('input[name="viz-mode"]');
        const wordCountControl = document.getElementById('word-count-control');
        const speedControl = document.getElementById('speed-control');

        modeOptions.forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.mode = e.target.value;
                if (this.mode === 'interactive') {
                    wordCountControl?.classList.add('hidden');
                    speedControl?.classList.add('hidden');
                } else {
                    wordCountControl?.classList.remove('hidden');
                    speedControl?.classList.remove('hidden');
                }
            });
        });

        // Buttons
        if (this.startBtn) this.startBtn.addEventListener('click', () => this.start());
        if (this.resetBtn) this.resetBtn.addEventListener('click', () => this.reset());
        if (this.copyBtn) this.copyBtn.addEventListener('click', () => this.copyText());
    }

    setupSourceToggle() {
        const datasetBtn = document.getElementById('source-dataset-btn');
        const customBtn = document.getElementById('source-custom-btn');
        const uploadBtn = document.getElementById('source-upload-btn');
        const datasetSource = document.getElementById('dataset-source');
        const customSource = document.getElementById('custom-source');
        const uploadSource = document.getElementById('upload-source');

        const switchToSource = (activeBtn, activeSource) => {
            [datasetBtn, customBtn, uploadBtn].forEach(btn => {
                if (btn) {
                    btn.classList.remove('active', 'bg-blue-600', 'text-white');
                    btn.classList.add('bg-gray-200', 'text-gray-700');
                }
            });
            [datasetSource, customSource, uploadSource].forEach(src => {
                if (src) src.classList.add('hidden');
            });
            if (activeBtn) {
                activeBtn.classList.add('active', 'bg-blue-600', 'text-white');
                activeBtn.classList.remove('bg-gray-200', 'text-gray-700');
            }
            if (activeSource) activeSource.classList.remove('hidden');
        };

        if (datasetBtn) {
            datasetBtn.addEventListener('click', () => {
                switchToSource(datasetBtn, datasetSource);
                this.currentSource = 'dataset';
                this.loadDatasetPreview();
            });
        }
        if (customBtn) {
            customBtn.addEventListener('click', () => {
                switchToSource(customBtn, customSource);
                this.currentSource = 'custom';
            });
        }
        if (uploadBtn) {
            uploadBtn.addEventListener('click', () => {
                switchToSource(uploadBtn, uploadSource);
                this.currentSource = 'upload';
                if (this.uploadedText) this.updatePreview(this.uploadedText);
            });
        }
    }

    setupSliders() {
        const orderSlider = document.getElementById('viz-order-slider');
        const orderValue = document.getElementById('viz-order-value');
        if (orderSlider && orderValue) {
            orderSlider.addEventListener('input', () => orderValue.textContent = orderSlider.value);
        }

        const wordCountSlider = document.getElementById('viz-word-count-slider');
        const wordCountValue = document.getElementById('viz-word-count-value');
        if (wordCountSlider && wordCountValue) {
            wordCountSlider.addEventListener('input', () => wordCountValue.textContent = wordCountSlider.value);
        }

        const speedSlider = document.getElementById('viz-speed-slider');
        const speedValue = document.getElementById('viz-speed-value');
        if (speedSlider && speedValue) {
            speedSlider.addEventListener('input', () => {
                const speed = parseInt(speedSlider.value);
                this.delay = this.speedSettings[speed];
                speedValue.textContent = { 1: 'Chậm', 2: 'Bình thường', 3: 'Nhanh' }[speed];
            });
        }
    }

    setupFileUpload() {
        const uploadZone = document.getElementById('upload-zone');
        const fileInput = document.getElementById('file-input');
        const removeFileBtn = document.getElementById('remove-file-btn');

        if (!uploadZone || !fileInput) return;

        uploadZone.addEventListener('click', () => fileInput.click());
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) this.handleFileUpload(e.target.files[0]);
        });

        uploadZone.addEventListener('dragover', (e) => { e.preventDefault(); uploadZone.classList.add('drag-over'); });
        uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag-over'));
        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('drag-over');
            if (e.dataTransfer.files.length > 0) this.handleFileUpload(e.dataTransfer.files[0]);
        });

        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.uploadedText = null;
                document.getElementById('upload-info')?.classList.add('hidden');
                uploadZone?.classList.remove('hidden');
                fileInput.value = '';
                this.updatePreview('');
            });
        }
    }

    handleFileUpload(file) {
        if (!file.name.endsWith('.txt')) { alert('Chỉ hỗ trợ file .txt'); return; }
        if (file.size > 5 * 1024 * 1024) { alert('File quá lớn. Giới hạn 5MB.'); return; }

        const reader = new FileReader();
        reader.onload = (e) => {
            this.uploadedText = e.target.result;
            const words = this.uploadedText.split(/\s+/).filter(w => w);
            document.getElementById('upload-filename').textContent = file.name;
            document.getElementById('upload-size').textContent = this.formatFileSize(file.size);
            document.getElementById('upload-word-count').textContent = words.length.toLocaleString();
            document.getElementById('upload-zone')?.classList.add('hidden');
            document.getElementById('upload-info')?.classList.remove('hidden');
            this.updatePreview(this.uploadedText);
        };
        reader.readAsText(file, 'UTF-8');
    }

    formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    async loadDatasetPreview() {
        const datasetSelect = document.getElementById('dataset-select');
        const preview = document.getElementById('text-preview');
        if (!datasetSelect || !preview) return;

        try {
            const response = await fetch(`/api/dataset-preview?sample=${datasetSelect.value}`);
            const data = await response.json();
            if (data.preview) {
                preview.innerHTML = `<span class="text-gray-700">${this.escapeHtml(data.preview)}</span>
                    <span class="text-gray-400 text-xs block mt-2">Tổng: ${data.word_count?.toLocaleString() || '?'} từ</span>`;
            }
        } catch (error) {
            preview.innerHTML = '<span class="text-red-500">Không thể tải preview</span>';
        }
    }

    updatePreview(text) {
        const preview = document.getElementById('text-preview');
        if (!preview) return;
        if (!text) { preview.innerHTML = '<span class="text-gray-400 italic">Chưa có dữ liệu</span>'; return; }
        const words = text.split(/\s+/).filter(w => w);
        const first50 = words.slice(0, 50).join(' ');
        preview.innerHTML = `<span class="text-gray-700">${this.escapeHtml(first50)}${words.length > 50 ? '...' : ''}</span>
            <span class="text-gray-400 text-xs block mt-2">Tổng: ${words.length.toLocaleString()} từ</span>`;
    }

    // ========== MAIN FLOW ==========

    async start() {
        if (this.isRunning) return;

        this.isRunning = true;
        this.words = [];
        this.probabilities = [];
        this.startTime = Date.now();

        // Update UI
        this.startBtn.disabled = true;
        this.startBtn.innerHTML = '<span class="spinner mr-2"></span> Đang chạy...';
        this.resetBtn.classList.remove('hidden');
        this.vizPlaceholder.classList.add('hidden');
        this.vizContainer.classList.remove('hidden');
        this.outputSection?.classList.add('hidden');
        this.copyBtn?.classList.add('hidden');

        // Reset steps
        this.resetSteps();

        const order = parseInt(document.getElementById('viz-order-slider')?.value || 2);
        const wordCount = parseInt(document.getElementById('viz-word-count-slider')?.value || 50);

        let customText = null;
        let sample = document.getElementById('dataset-select')?.value || 'truyen_kieu';

        if (this.currentSource === 'custom') {
            customText = document.getElementById('custom-text-area')?.value;
        } else if (this.currentSource === 'upload') {
            customText = this.uploadedText;
        }

        try {
            // Step 1: Tokenization
            await this.runTokenization(customText, sample);
            if (!this.isRunning) return;

            // Step 2: N-gram building
            await this.runNgramBuilding(order);
            if (!this.isRunning) return;

            // Step 3: Generation
            await this.runGeneration(order, wordCount, customText, sample);

        } catch (error) {
            console.error('Error:', error);
            this.generationStatus.innerHTML = `<span class="text-red-500">❌ Lỗi: ${error.message}</span>`;
        } finally {
            this.isRunning = false;
            this.startBtn.disabled = false;
            this.startBtn.innerHTML = '▶️ Bắt đầu';
        }
    }

    resetSteps() {
        // Reset all steps to initial state
        this.stepTokenize?.classList.remove('complete');
        this.stepNgram?.classList.add('opacity-50');
        this.stepGenerate?.classList.add('opacity-50');

        this.tokenizeStatus.textContent = 'Đang xử lý...';
        this.tokenizeStatus.className = 'text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded ml-auto';
        this.tokenDisplay.innerHTML = '<span class="text-gray-400 italic text-sm">Chờ xử lý...</span>';

        this.ngramStatus.textContent = 'Chờ...';
        this.generateStatus.textContent = 'Chờ...';

        this.currentState.textContent = '---';
        if (this.stackedBar) this.stackedBar.innerHTML = '';
        if (this.stackedLegend) this.stackedLegend.innerHTML = '';
        this.generatedText.innerHTML = '<span class="text-gray-400 italic">Generating...</span>';
    }

    async runTokenization(customText, sample) {
        this.tokenizeStatus.textContent = 'Đang tokenize...';

        await this.sleep(300);

        try {
            const response = await fetch('/api/tokenize', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text: customText, sample: sample })
            });
            const data = await response.json();

            if (data.tokens) {
                // Show tokens with animation
                const displayTokens = data.tokens.slice(0, 30);
                this.tokenDisplay.innerHTML = '';

                for (let i = 0; i < displayTokens.length; i++) {
                    await this.sleep(30);
                    this.tokenDisplay.innerHTML += `<span class="token">${this.escapeHtml(displayTokens[i])}</span>`;
                }

                if (data.tokens.length > 30) {
                    this.tokenDisplay.innerHTML += `<span class="text-gray-500 text-xs ml-2">+${(data.tokens.length - 30).toLocaleString()} từ khác</span>`;
                }

                this.tokenizeStatus.textContent = `✓ ${data.tokens.length.toLocaleString()} tokens`;
                this.tokenizeStatus.className = 'text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded ml-auto';
            }
        } catch (error) {
            this.tokenizeStatus.textContent = '❌ Lỗi';
            throw error;
        }

        await this.sleep(this.delay / 2);
    }

    async runNgramBuilding(order) {
        this.stepNgram?.classList.remove('opacity-50');
        this.ngramStatus.textContent = 'Đang xây dựng...';

        await this.sleep(this.delay / 2);

        this.ngramOrder.textContent = order;
        this.ngramStates.textContent = 'Calculating...';

        await this.sleep(this.delay / 2);

        this.ngramStatus.textContent = '✓ Hoàn thành';
        this.ngramStatus.className = 'text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded ml-auto';
        this.ngramStates.textContent = '~';
    }

    async runGeneration(order, wordCount, customText, sample) {
        this.stepGenerate?.classList.remove('opacity-50');
        this.generateStatus.textContent = 'Đang sinh text...';
        this.outputSection?.classList.remove('hidden');

        // Start session
        const startPayload = customText ? { custom_text: customText, order } : { sample, order };
        const response = await fetch('/api/interactive/start', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(startPayload)
        });

        const data = await response.json();
        if (data.error) throw new Error(data.error);

        this.sessionId = data.session_id;
        this.words = data.current_text ? data.current_text.split(' ') : [];
        this.updateStats();
        this.updateGeneratedText();

        // Generation loop
        const targetWords = this.mode === 'auto' ? wordCount : Infinity;

        while (this.isRunning && this.words.length < targetWords) {
            const stepData = await this.fetchCandidates();
            if (!stepData || !stepData.candidates || stepData.candidates.length === 0) break;

            // Update current state
            this.currentState.textContent = stepData.current_state?.join(' → ') || '---';

            // Render candidate cards
            this.renderCandidates(stepData.candidates);

            if (this.mode === 'auto') {
                await this.sleep(this.delay);
                if (!this.isRunning) break;

                const selected = this.weightedRandomSelect(stepData.candidates);
                await this.selectWord(selected.word, selected.probability);
                this.highlightCard(selected.word);
            } else {
                const selected = await this.waitForUserSelection(stepData.candidates);
                if (!selected || !this.isRunning) break;
            }

            await this.sleep(100);
        }

        // Done
        this.generateStatus.textContent = '✓ Hoàn thành';
        this.generateStatus.className = 'text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded ml-auto';
        this.generationStatus.innerHTML = '<span class="text-green-600 font-medium">✅ Hoàn thành!</span>';
        this.copyBtn?.classList.remove('hidden');
        this.updateStats();
    }

    renderCandidates(candidates) {
        if (!this.candidatesGrid) return;

        // Calculate total for percent
        const total = candidates.reduce((sum, c) => sum + c.probability, 0);

        // Take top 6 candidates
        const top = candidates.slice(0, 6);

        this.candidatesGrid.innerHTML = top.map((c) => {
            const pct = Math.round((c.probability / total) * 100);
            const barWidth = Math.max(pct, 5);
            return `
                <div class="candidate-card p-3 bg-white border-2 border-gray-200 rounded-lg cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all relative overflow-hidden" data-word="${this.escapeHtml(c.word)}">
                    <div class="absolute bottom-0 left-0 h-1 bg-blue-400 transition-all" style="width: ${barWidth}%"></div>
                    <div class="font-medium text-gray-800 truncate">${this.escapeHtml(c.word)}</div>
                    <div class="text-sm text-gray-500">${pct}%</div>
                </div>
            `;
        }).join('');

        // Add click handlers for interactive mode
        if (this.mode === 'interactive') {
            this.candidatesGrid.querySelectorAll('.candidate-card').forEach(card => {
                card.addEventListener('click', () => {
                    this.userSelectedWord = card.dataset.word;
                });
            });
        }
    }

    highlightCard(word) {
        if (!this.candidatesGrid) return;
        this.candidatesGrid.querySelectorAll('.candidate-card').forEach(card => {
            if (card.dataset.word === word) {
                card.classList.add('border-green-500', 'bg-green-50');
                card.classList.remove('border-gray-200');
            }
        });
    }

    async fetchCandidates() {
        try {
            const response = await fetch('/api/interactive/candidates', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: this.sessionId })
            });
            return await response.json();
        } catch (error) {
            console.error('Error:', error);
            return null;
        }
    }

    async selectWord(word, probability = 0) {
        try {
            const response = await fetch('/api/interactive/select', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ session_id: this.sessionId, selected_word: word })
            });
            const data = await response.json();

            if (data.current_text) {
                this.words = data.current_text.split(' ').filter(w => w);
                this.probabilities.push(probability);
                this.updateGeneratedText(word);
                this.updateStats();
            }
            return data;
        } catch (error) {
            console.error('Error:', error);
            return null;
        }
    }

    waitForUserSelection(candidates) {
        return new Promise((resolve) => {
            this.userSelectedWord = null;
            const checkSelection = setInterval(() => {
                if (!this.isRunning) { clearInterval(checkSelection); resolve(null); }
                if (this.userSelectedWord) {
                    clearInterval(checkSelection);
                    const word = this.userSelectedWord;
                    const candidate = candidates.find(c => c.word === word);
                    this.highlightSegment(word);
                    this.selectWord(word, candidate?.probability || 0).then(() => resolve(word));
                }
            }, 100);
        });
    }

    updateGeneratedText(newWord = null) {
        let html = this.words.map((word, i) => {
            if (newWord && i === this.words.length - 1) {
                return `<span class="new-word">${this.escapeHtml(word)}</span>`;
            }
            return this.escapeHtml(word);
        }).join(' ');

        requestAnimationFrame(() => {
            this.generatedText.innerHTML = html || '<span class="text-gray-400 italic">Generating...</span>';
            // Auto-scroll to show newest word
            if (newWord && this.generatedText.scrollHeight > this.generatedText.clientHeight) {
                this.generatedText.scrollTop = this.generatedText.scrollHeight;
            }
        });
    }

    updateStats() {
        if (this.statWords) this.statWords.textContent = this.words.length;
        if (this.statUnique) this.statUnique.textContent = new Set(this.words).size;

        if (this.statAvgProb && this.probabilities.length > 0) {
            const avg = this.probabilities.reduce((a, b) => a + b, 0) / this.probabilities.length;
            this.statAvgProb.textContent = Math.round(avg * 100) + '%';
        }

        if (this.statTime && this.startTime) {
            const elapsed = ((Date.now() - this.startTime) / 1000).toFixed(1);
            this.statTime.textContent = elapsed + 's';
        }
    }

    copyText() {
        const text = this.words.join(' ');
        navigator.clipboard.writeText(text).then(() => {
            this.copyBtn.innerHTML = '✅ Đã copy!';
            setTimeout(() => { this.copyBtn.innerHTML = '📋 Copy'; }, 2000);
        });
    }

    reset() {
        this.isRunning = false;
        this.sessionId = null;
        this.words = [];
        this.probabilities = [];
        this.startTime = null;

        this.vizPlaceholder.classList.remove('hidden');
        this.vizContainer.classList.add('hidden');
        this.resetBtn.classList.add('hidden');
        this.copyBtn?.classList.add('hidden');
        this.startBtn.disabled = false;
        this.startBtn.innerHTML = '▶️ Bắt đầu';
        this.generationStatus.innerHTML = '';
    }

    weightedRandomSelect(candidates) {
        if (!candidates?.length) return null;
        if (candidates.length === 1) return candidates[0];

        const total = candidates.reduce((sum, c) => sum + c.probability, 0);
        const random = Math.random() * total;
        let cumulative = 0;
        for (const c of candidates) {
            cumulative += c.probability;
            if (random <= cumulative) return c;
        }
        return candidates[0];
    }

    sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

    escapeHtml(text) {
        if (typeof text !== 'string') text = String(text);
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    window.vizEngine = new VisualizationEngine();
});
