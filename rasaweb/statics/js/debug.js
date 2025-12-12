class DebugChatBot {
    constructor() {
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatMessages = document.getElementById('chatMessages');
        this.typingIndicator = document.getElementById('typingIndicator');

        this.intentDisplay = document.getElementById('intentDisplay');
        this.entitiesDisplay = document.getElementById('entitiesDisplay');
        this.slotsDisplay = document.getElementById('slotsDisplay');

        this.initializeEventListeners();
        this.setWelcomeTime();
    }

    initializeEventListeners() {
        this.sendButton.addEventListener('click', () => this.sendMessage());

        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        this.messageInput.addEventListener('input', () => {
            this.sendButton.disabled = this.messageInput.value.trim() === '';
        });

        this.sendButton.disabled = true;
    }

    setWelcomeTime() {
        const welcomeTimeElement = document.getElementById('welcomeTime');
        if (welcomeTimeElement) {
            welcomeTimeElement.textContent = this.formatTime(new Date());
        }
    }

    formatTime(date) {
        return date.toLocaleTimeString('it-IT', { hour: '2-digit', minute: '2-digit' });
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        this.addUserMessage(message);
        this.messageInput.value = '';
        this.sendButton.disabled = true;
        this.showTypingIndicator();

        try {
            const response = await this.sendToDebugServer(message);
            this.hideTypingIndicator();

            if (response.status === 'success') {
                this.addBotMessage(response.message);
                this.updateDebugInfo(response);
            } else {
                this.addBotMessage('Mi dispiace, si è verificato un errore. Riprova più tardi.');
                console.error('Server error:', response.error);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addBotMessage('Errore di connessione al server.');
            console.error('Network error:', error);
        }
    }

    async sendToDebugServer(message) {
        const payload = {
            message: message,
            sender: 'debug_user_' + Date.now()
        };

        // Add context from query parameters
        if (window.queryParams) {
            if (window.queryParams.asl_name) payload.asl = window.queryParams.asl_name;
            if (window.queryParams.asl_id) payload.asl_id = window.queryParams.asl_id;
            if (window.queryParams.user_id) payload.user_id = window.queryParams.user_id;
            if (window.queryParams.codice_fiscale) payload.codice_fiscale = window.queryParams.codice_fiscale;
            if (window.queryParams.username) payload.username = window.queryParams.username;
        }

        const response = await fetch(window.basePath + '/debug/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    }

    updateDebugInfo(response) {
        // Update Intent Display
        if (response.intent) {
            const intentName = response.intent.name || 'unknown';
            const confidence = (response.confidence * 100).toFixed(1);

            this.intentDisplay.innerHTML = `
                <div class="intent-display">${intentName}</div>
                <div class="confidence-bar">
                    <div class="confidence-fill" style="width: ${confidence}%"></div>
                </div>
                <div class="confidence-text">Confidence: ${confidence}%</div>
            `;
        }

        // Update Entities Display
        if (response.entities && response.entities.length > 0) {
            const entitiesHTML = response.entities.map(entity => `
                <div class="entity-item">
                    <span class="entity-name">${entity.entity}:</span>
                    <span class="entity-value">${entity.value}</span>
                </div>
            `).join('');
            this.entitiesDisplay.innerHTML = entitiesHTML;
        } else {
            this.entitiesDisplay.innerHTML = '<div class="empty-state">Nessuna entity estratta</div>';
        }

        // Update Slots Display - prioritize metadata over slots
        const relevantKeys = ['asl', 'asl_id', 'user_id', 'codice_fiscale', 'username'];
        let displayData = [];

        // First, add metadata values (these are what actions actually use)
        if (response.metadata) {
            relevantKeys.forEach(key => {
                const value = response.metadata[key];
                if (value !== null && value !== undefined && value !== '') {
                    displayData.push({
                        key: key,
                        value: value,
                        source: 'metadata'
                    });
                }
            });
        }

        // Then add other relevant slots if they exist
        if (response.slots) {
            const otherSlots = ['piano_id', 'tipo_analisi', 'contesto_conversazione'];
            otherSlots.forEach(key => {
                const value = response.slots[key];
                if (value !== null && value !== undefined && value !== false) {
                    displayData.push({
                        key: key,
                        value: value,
                        source: 'slot'
                    });
                }
            });
        }

        if (displayData.length > 0) {
            const slotsHTML = displayData.map(item => `
                <div class="slot-item">
                    <span class="slot-name">${item.key}:</span>
                    <span class="slot-value">${this.formatSlotValue(item.value)}</span>
                    ${item.source === 'metadata' ? '<span class="slot-source">(metadata)</span>' : ''}
                </div>
            `).join('');
            this.slotsDisplay.innerHTML = slotsHTML;
        } else {
            this.slotsDisplay.innerHTML = '<div class="empty-state">Nessun contesto disponibile</div>';
        }
    }

    formatSlotValue(value) {
        if (typeof value === 'object') return JSON.stringify(value);
        if (typeof value === 'boolean') return value ? 'true' : 'false';
        return String(value);
    }

    addUserMessage(message) {
        const messageElement = this.createMessageElement(message, 'user-message');
        this.chatMessages.appendChild(messageElement);
        this.scrollToBottom();
    }

    addBotMessage(message) {
        const messageElement = this.createMessageElement(message, 'bot-message');
        this.chatMessages.appendChild(messageElement);
        this.scrollToBottom();
    }

    createMessageElement(message, className) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${className}`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = this.formatMessage(message);

        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = this.formatTime(new Date());

        messageDiv.appendChild(contentDiv);
        messageDiv.appendChild(timeDiv);

        return messageDiv;
    }

    formatMessage(message) {
        let formatted = message
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // Format headers
        formatted = formatted.replace(/^([A-Za-z\s]+:)\s*(.*)$/gm, (match, header, value) => {
            if (value.trim()) {
                return `<div class="description-field"><span class="field-label"><strong>${header}</strong></span><span class="field-value">${value}</span></div>`;
            }
            return `<div class="section-header"><strong>${header}</strong></div>`;
        });

        // Format bold
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Format line breaks
        formatted = formatted.replace(/\n\n/g, '<div class="section-break"></div>');
        formatted = formatted.replace(/\n/g, '<br>');

        return formatted;
    }

    showTypingIndicator() {
        this.typingIndicator.style.display = 'flex';
        this.chatMessages.appendChild(this.typingIndicator);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        this.typingIndicator.style.display = 'none';
        if (this.typingIndicator.parentNode) {
            this.typingIndicator.parentNode.removeChild(this.typingIndicator);
        }
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new DebugChatBot();
});
