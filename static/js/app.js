/**
 * Mindora AI - Frontend JavaScript
 * Handles file uploads, chat, model selection, UI updates,
 * Markdown rendering and syntax-highlighted code blocks.
 */

class AITutorApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.loadModels();
        this.updateStats();
        this.setupAutoResize();
        this.loadCodeHighlighter();
    }

    initializeElements() {
        this.uploadArea = document.getElementById('uploadArea');
        this.fileInput = document.getElementById('fileInput');
        this.uploadStatus = document.getElementById('uploadStatus');

        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.chatMessages = document.getElementById('chatMessages');
        this.chatStatus = document.getElementById('chatStatus');

        this.modelSelect = document.getElementById('modelSelect');
        this.modelInfo = document.getElementById('modelInfo');

        this.docCount = document.getElementById('docCount');
        this.msgCount = document.getElementById('msgCount');
        this.currentModel = document.getElementById('currentModel');

        this.clearMemoryBtn = document.getElementById('clearMemory');
        this.clearDocumentsBtn = document.getElementById('clearDocuments');

        this.loadingOverlay = document.getElementById('loadingOverlay');
        this.toast = document.getElementById('toast');
    }

    bindEvents() {
        this.fileInput.addEventListener('change', (e) => this.handleFileUpload(e));
        this.setupDragAndDrop();

        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => this.handleKeyPress(e));

        this.modelSelect.addEventListener('change', (e) => this.changeModel(e.target.value));

        this.clearMemoryBtn.addEventListener('click', () => this.clearMemory());
        this.clearDocumentsBtn.addEventListener('click', () => this.clearDocuments());
    }

    // Load Highlight.js for code syntax highlighting
    loadCodeHighlighter() {
        if (document.getElementById('highlight-css')) return;

        const stylesheet = document.createElement('link');
        stylesheet.id = 'highlight-css';
        stylesheet.rel = 'stylesheet';
        stylesheet.href = 'https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/styles/github-dark.min.css';
        document.head.appendChild(stylesheet);

        const script = document.createElement('script');
        script.src = 'https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.11.1/highlight.min.js';
        script.onload = () => {
            this.chatMessages.querySelectorAll('pre code').forEach(block => {
                this.highlightCode(block);
            });
        };

        script.onerror = () => {
            console.warn('Syntax highlighting library could not be loaded.');
        };

        document.head.appendChild(script);
    }

    highlightCode(codeElement) {
        if (window.hljs && !codeElement.dataset.highlighted) {
            window.hljs.highlightElement(codeElement);
        }
    }

    setupDragAndDrop() {
        this.uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.add('dragover');
        });

        this.uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.remove('dragover');
        });

        this.uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            e.stopPropagation();
            this.uploadArea.classList.remove('dragover');

            const files = e.dataTransfer.files;

            if (files.length > 0) {
                this.processFiles(files);
            }
        });
    }

    async handleFileUpload(event) {
        const files = event.target.files;

        if (files.length > 0) {
            await this.processFiles(files);
        }
    }

    async processFiles(files) {
        for (const file of files) {
            await this.uploadFile(file);
        }

        this.fileInput.value = '';
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        this.showLoading('Uploading file...');
        this.updateUploadStatus('Uploading...', 'info');

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.updateUploadStatus(result.message, 'success');
                this.showToast(result.message, 'success');
                await this.updateStats();
            } else {
                this.updateUploadStatus(result.error || 'Upload failed.', 'error');
                this.showToast(result.error || 'Upload failed.', 'error');
            }
        } catch (error) {
            console.error('Upload error:', error);

            const errorMsg = 'Upload failed. Please try again.';
            this.updateUploadStatus(errorMsg, 'error');
            this.showToast(errorMsg, 'error');
        } finally {
            this.hideLoading();
        }
    }

    updateUploadStatus(message, type) {
        this.uploadStatus.textContent = message;
        this.uploadStatus.className = `upload-status ${type}`;

        setTimeout(() => {
            this.uploadStatus.textContent = '';
            this.uploadStatus.className = 'upload-status';
        }, 5000);
    }

    async loadModels() {
        try {
            const response = await fetch('/api/models');
            const data = await response.json();

            this.modelSelect.innerHTML = '';

            data.models.forEach(model => {
                const option = document.createElement('option');
                option.value = model;
                option.textContent = this.formatModelName(model);

                if (model === data.current_model) {
                    option.selected = true;
                }

                this.modelSelect.appendChild(option);
            });

            this.currentModel.textContent = this.formatModelName(data.current_model);

        } catch (error) {
            console.error('Failed to load models:', error);
        }
    }

    formatModelName(modelName) {
        return modelName
            .replace('gemma2-9b-it', 'Gemma 2 9B')
            .replace('meta-llama/llama-4-scout-17b-16e-instruct', 'LLaMA 4 Scout 17B')
            .replace('moonshotai/kimi-k2-instruct', 'Kimi K2');
    }

    async changeModel(modelName) {
        if (!modelName) return;

        try {
            this.currentModel.textContent = this.formatModelName(modelName);
            this.showToast(`Selected ${this.formatModelName(modelName)}`, 'info');
        } catch (error) {
            this.showToast('Failed to change model', 'error');
        }
    }

    handleKeyPress(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();

        if (!message || this.sendBtn.disabled) return;

        this.addMessage(message, 'user');

        this.messageInput.value = '';
        this.autoResize();

        this.sendBtn.disabled = true;
        this.updateChatStatus('processing');

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: message,
                    model: this.modelSelect.value
                })
            });

            const result = await response.json();

            if (!response.ok || result.error) {
                this.addMessage(
                    result.answer || result.error || 'Something went wrong.',
                    'ai',
                    true
                );
            } else {
                this.addMessage(
                    result.answer || 'I could not generate a response.',
                    'ai'
                );
            }

            await this.updateStats();

        } catch (error) {
            console.error('Chat error:', error);

            this.addMessage(
                'Sorry, I encountered an error. Please try again.',
                'ai',
                true
            );

        } finally {
            this.sendBtn.disabled = false;
            this.updateChatStatus('online');
        }
    }

    addMessage(text, sender, isError = false, isSource = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.innerHTML = sender === 'user'
            ? '<i class="fas fa-user"></i>'
            : '<i class="fas fa-robot"></i>';

        const content = document.createElement('div');
        content.className = 'message-content';

        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';

        if (sender === 'ai') {
            textDiv.innerHTML = this.convertMarkdownToHtml(text);
            this.addCodeCopyButtons(textDiv);
        } else {
            textDiv.textContent = text;
        }

        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = this.getCurrentTime();

        content.appendChild(textDiv);
        content.appendChild(timeDiv);

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);

        if (isError) {
            content.style.borderColor = '#e53e3e';
        }

        if (isSource) {
            content.style.fontSize = '0.8rem';
            content.style.opacity = '0.7';
        }

        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    // Add language labels and copy buttons to code blocks
    addCodeCopyButtons(container) {
        container.querySelectorAll('pre.answer-code').forEach(pre => {
            if (pre.dataset.toolbarAdded) return;

            pre.dataset.toolbarAdded = 'true';

            const code = pre.querySelector('code');
            if (!code) return;

            const language = code.dataset.language || 'code';

            const toolbar = document.createElement('div');
            toolbar.className = 'code-toolbar';

            const languageLabel = document.createElement('span');
            languageLabel.className = 'code-language';
            languageLabel.textContent = language.toUpperCase();

            const copyButton = document.createElement('button');
            copyButton.className = 'copy-code-btn';
            copyButton.type = 'button';
            copyButton.innerHTML = '<i class="far fa-copy"></i> Copy';

            copyButton.addEventListener('click', async () => {
                try {
                    await navigator.clipboard.writeText(code.textContent);
                    copyButton.innerHTML = '<i class="fas fa-check"></i> Copied';

                    setTimeout(() => {
                        copyButton.innerHTML = '<i class="far fa-copy"></i> Copy';
                    }, 1800);

                } catch (error) {
                    this.showToast('Unable to copy code.', 'error');
                }
            });

            toolbar.appendChild(languageLabel);
            toolbar.appendChild(copyButton);

            pre.insertBefore(toolbar, code);

            this.highlightCode(code);
        });
    }

    getCurrentTime() {
        return new Date().toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    updateChatStatus(status) {
        const indicator = this.chatStatus.querySelector('.status-indicator');
        const text = this.chatStatus.querySelector('.status-text');

        if (!indicator || !text) return;

        indicator.className = `status-indicator ${status}`;

        switch (status) {
            case 'online':
                text.textContent = 'Ready';
                break;

            case 'processing':
                text.textContent = 'Processing...';
                break;

            case 'offline':
                text.textContent = 'Offline';
                break;
        }
    }

    async updateStats() {
        try {
            const response = await fetch('/api/stats');
            const stats = await response.json();

            if (!response.ok) return;

            this.docCount.textContent = stats.vector_store.total_documents;
            this.msgCount.textContent = stats.memory.total_messages;
            this.currentModel.textContent = this.formatModelName(stats.model_name);

        } catch (error) {
            console.error('Failed to update stats:', error);
        }
    }

    async clearMemory() {
        if (!confirm('Are you sure you want to clear the conversation memory?')) {
            return;
        }

        try {
            const response = await fetch('/api/clear-memory', {
                method: 'POST'
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('Memory cleared', 'success');
                await this.updateStats();
            } else {
                this.showToast('Failed to clear memory', 'error');
            }

        } catch (error) {
            this.showToast('Failed to clear memory', 'error');
        }
    }

    async clearDocuments() {
        if (!confirm('Are you sure you want to clear all documents? This cannot be undone.')) {
            return;
        }

        try {
            const response = await fetch('/api/clear-documents', {
                method: 'POST'
            });

            const result = await response.json();

            if (result.success) {
                this.showToast('All documents cleared', 'success');
                await this.updateStats();
            } else {
                this.showToast('Failed to clear documents', 'error');
            }

        } catch (error) {
            this.showToast('Failed to clear documents', 'error');
        }
    }

    showLoading(message = 'Processing...') {
        this.loadingOverlay.querySelector('p').textContent = message;
        this.loadingOverlay.classList.add('show');
    }

    hideLoading() {
        this.loadingOverlay.classList.remove('show');
    }

    showToast(message, type = 'info') {
        this.toast.textContent = message;
        this.toast.className = `toast ${type}`;
        this.toast.classList.add('show');

        setTimeout(() => {
            this.toast.classList.remove('show');
        }, 3000);
    }

    setupAutoResize() {
        this.messageInput.addEventListener('input', () => this.autoResize());
    }

    autoResize() {
        this.messageInput.style.height = 'auto';
        this.messageInput.style.height =
            Math.min(this.messageInput.scrollHeight, 120) + 'px';
    }

    escapeHTML(value) {
        return String(value).replace(/[&<>"']/g, char => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        })[char]);
    }

    convertMarkdownToHtml(text) {
        const input = String(text ?? '')
            .replace(/\r\n/g, '\n')
            .replace(/\r/g, '\n')
            .replace(/\n{3,}/g, '\n\n')
            .trim();

        const codeBlocks = [];

        // Protect fenced code blocks
        let html = input.replace(
            /```([\w#+.-]*)[ \t]*\n?([\s\S]*?)```/g,
            (match, language, code) => {
                const index = codeBlocks.length;
                const safeCode = this.escapeHTML(code.replace(/^\n|\n$/g, ''));

                const lang = language || 'plaintext';

                codeBlocks.push(
                    `<pre class="answer-code"><code class="language-${this.escapeHTML(lang)}" data-language="${this.escapeHTML(lang)}">${safeCode}</code></pre>`
                );

                return `\n@@CODEBLOCK${index}@@\n`;
            }
        );

        html = this.escapeHTML(html);

        // Headings
        html = html.replace(/^###### (.*)$/gm, '<h4>$1</h4>');
        html = html.replace(/^##### (.*)$/gm, '<h4>$1</h4>');
        html = html.replace(/^#### (.*)$/gm, '<h4>$1</h4>');
        html = html.replace(/^### (.*)$/gm, '<h3>$1</h3>');
        html = html.replace(/^## (.*)$/gm, '<h2>$1</h2>');
        html = html.replace(/^# (.*)$/gm, '<h1>$1</h1>');

        // Bold and italic formatting
        html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        html = html.replace(/__(.*?)__/g, '<strong>$1</strong>');
        html = html.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');

        // Inline code
        html = html.replace(/`([^`\n]+)`/g, '<code>$1</code>');

        // Horizontal separators
        html = html.replace(/^---+$/gm, '<hr class="answer-divider">');

        // Blockquotes
        html = html.replace(
            /^&gt; (.*)$/gm,
            '<blockquote class="answer-quote">$1</blockquote>'
        );

        // Tables
        const lines = html.split('\n');
        const output = [];

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i];

            if (
                line.trim().startsWith('|') &&
                i + 1 < lines.length &&
                /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[i + 1])
            ) {
                const headers = line.split('|')
                    .filter(cell => cell.trim() !== '')
                    .map(cell => cell.trim());

                i++;

                let table = '<div class="table-wrapper"><table><thead><tr>';

                headers.forEach(header => {
                    table += `<th>${header}</th>`;
                });

                table += '</tr></thead><tbody>';

                i++;

                while (i < lines.length && lines[i].trim().startsWith('|')) {
                    const cells = lines[i].split('|')
                        .filter(cell => cell.trim() !== '')
                        .map(cell => cell.trim());

                    table += '<tr>';

                    cells.forEach(cell => {
                        table += `<td>${cell}</td>`;
                    });

                    table += '</tr>';
                    i++;
                }

                table += '</tbody></table></div>';

                output.push(table);
                i--;

            } else {
                output.push(line);
            }
        }

        html = output.join('\n');

        // Unordered lists
        html = html.replace(
            /(?:^|\n)((?:[ \t]*[-*+] .*(?:\n|$))+)/g,
            (match, list) => {
                const items = list.trim().split('\n')
                    .map(item =>
                        `<li>${item.replace(/^[ \t]*[-*+] /, '')}</li>`
                    ).join('');

                return `\n<ul>${items}</ul>\n`;
            }
        );

        // Ordered lists
        html = html.replace(
            /(?:^|\n)((?:[ \t]*\d+[.)] .*(?:\n|$))+)/g,
            (match, list) => {
                const items = list.trim().split('\n')
                    .map(item =>
                        `<li>${item.replace(/^[ \t]*\d+[.)] /, '')}</li>`
                    ).join('');

                return `\n<ol>${items}</ol>\n`;
            }
        );

        // Restore code blocks
        html = html.replace(
            /@@CODEBLOCK(\d+)@@/g,
            (match, index) => codeBlocks[Number(index)] || ''
        );

        // Clean up excessive line breaks
        html = html.replace(/\n{2,}/g, '\n');
        html = html.replace(/\n/g, '<br>');

        // Avoid extra breaks immediately around block elements
        html = html.replace(/<br>(?=<\/?(?:h[1-6]|ul|ol|pre|div|hr|blockquote))/g, '');
        html = html.replace(/(<\/(?:h[1-6]|ul|ol|pre|div|blockquote)>|<hr[^>]*>)<br>/g, '$1');

        return html;
    }
}


// Initialize Mindora AI after page loads
document.addEventListener('DOMContentLoaded', () => {
    new AITutorApp();
});