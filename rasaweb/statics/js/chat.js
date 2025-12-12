class ChatBot {
    constructor() {
        this.messageInput = document.getElementById('messageInput');
        this.sendButton = document.getElementById('sendButton');
        this.chatMessages = document.getElementById('chatMessages');
        this.typingIndicator = document.getElementById('typingIndicator');
        this.questionsContainer = document.getElementById('questionsContainer');

        this.initializeEventListeners();
        this.setWelcomeTime();
        this.loadPredefinedQuestions();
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
        return date.toLocaleTimeString('it-IT', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        this.addUserMessage(message);
        this.messageInput.value = '';
        this.sendButton.disabled = true;
        this.showTypingIndicator();

        try {
            const response = await this.sendToServerWithRetry(message);
            this.hideTypingIndicator();

            if (response.status === 'success') {
                this.addBotMessage(response.message);
            } else {
                this.addBotMessage('Mi dispiace, si è verificato un errore. Riprova più tardi.');
                console.error('Server error:', response.error);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addBotMessage('Mi dispiace, non riesco a connettermi al server dopo diversi tentativi. Verifica la tua connessione e riprova.');
            console.error('Network error after retries:', error);
        }
    }

    async sendToServerWithRetry(message, maxRetries = 3) {
        let lastError;

        for (let attempt = 1; attempt <= maxRetries; attempt++) {
            try {
                console.log(`Attempt ${attempt}/${maxRetries} to send message`);

                // Update typing indicator with retry info
                if (attempt > 1) {
                    this.updateTypingIndicator(`Tentativo ${attempt}/${maxRetries}...`);
                }

                const response = await this.sendToServer(message);

                // Reset typing indicator on success
                if (attempt > 1) {
                    this.updateTypingIndicator('Il bot sta scrivendo...');
                }

                return response;
            } catch (error) {
                lastError = error;
                console.warn(`Attempt ${attempt} failed:`, error.message);

                // Don't retry if it's not a network error
                if (error.message && !error.message.includes('HTTP error') && !error.message.includes('fetch')) {
                    throw error;
                }

                // Don't wait after the last attempt
                if (attempt < maxRetries) {
                    const delay = Math.min(1000 * Math.pow(2, attempt - 1), 5000); // Exponential backoff, max 5s
                    console.log(`Waiting ${delay}ms before retry...`);
                    this.updateTypingIndicator(`Riconnessione in corso... (${attempt}/${maxRetries})`);
                    await this.sleep(delay);
                }
            }
        }

        // All retries failed
        throw lastError;
    }

    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    updateTypingIndicator(text) {
        const indicator = document.querySelector('#typingIndicator span');
        if (indicator) {
            indicator.textContent = text;
        }
    }

    async sendToServer(message) {
        // Prepare the payload with additional context if available
        const payload = {
            message: message,
            sender: 'user'
        };

        // Add ASL context if available from query parameters - prioritize asl_name over asl_id
        if (window.queryParams) {
            if (window.queryParams.asl_name) {
                payload.asl = window.queryParams.asl_name;
            } else if (window.queryParams.asl_id) {
                payload.asl_id = window.queryParams.asl_id;
            }
        }

        // Add other context parameters if needed
        if (window.queryParams) {
            if (window.queryParams.user_id) payload.user_id = window.queryParams.user_id;
            if (window.queryParams.codice_fiscale) payload.codice_fiscale = window.queryParams.codice_fiscale;
            if (window.queryParams.username) payload.username = window.queryParams.username;
        }

        const response = await fetch(window.basePath + '/chat', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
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
        // Escape HTML first
        let formatted = message
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        // Format headers without asterisks (Header: on their own line or with simple text)
        formatted = formatted.replace(/^([A-Za-z\s]+:)\s*(.*)$/gm, (match, header, value) => {
            if (value.trim()) {
                return `<div class="description-field"><span class="field-label"><strong>${header}</strong></span><span class="field-value">${value}</span></div>`;
            } else {
                return `<div class="section-header"><strong>${header}</strong></div>`;
            }
        });

        // Format main headers (standalone **text:** on their own line)
        formatted = formatted.replace(/^(\*\*[^*]+:\*\*)$/gm, '<div class="section-header">$1</div>');

        // Format description fields (**Field:** value on same line)
        formatted = formatted.replace(/^(\*\*[^*]+:\*\*)\s+(.+)$/gm, '<div class="description-field"><span class="field-label">$1</span><span class="field-value">$2</span></div>');

        // Format bold text (**text**)
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Format numbered lists with better handling of multi-line content
        formatted = formatted.replace(/^(\d+)\.\s+(.+?)(?=\n\d+\.|\n\n|$)/gms, (match, number, content) => {
            // Clean up the content and format sub-elements
            let cleanContent = content.trim();

            // Format specific fields within list items
            cleanContent = cleanContent.replace(/Aggregazione:\s*([^\n]+)/g, '<div class="sub-field"><span class="sub-label">Aggregazione:</span> <span class="sub-value">$1</span></div>');
            cleanContent = cleanContent.replace(/Attività:\s*([^\n]+)/g, '<div class="sub-field"><span class="sub-label">Attività:</span> <span class="sub-value">$1</span></div>');
            cleanContent = cleanContent.replace(/Controlli eseguiti:\s*([^\n]+)/g, '<div class="sub-field"><span class="sub-label">Controlli eseguiti:</span> <span class="sub-value highlight">$1</span></div>');
            cleanContent = cleanContent.replace(/Linea attività:\s*([^\n]+)/g, '<div class="activity-line">Linea attività: <em>$1</em></div>');
            cleanContent = cleanContent.replace(/Similarità:\s*(\d+\.\d+%)/g, '<span class="similarity">Similarità: <strong>$1</strong></span>');

            return `<div class="list-item"><span class="list-number">${number}.</span><div class="list-content">${cleanContent}</div></div>`;
        });

        // Format any remaining field patterns not in lists
        formatted = formatted.replace(/Aggregazione:\s*([^\n<]+)/g, '<div class="sub-field"><span class="sub-label">Aggregazione:</span> <span class="sub-value">$1</span></div>');
        formatted = formatted.replace(/Attività:\s*([^\n<]+)/g, '<div class="sub-field"><span class="sub-label">Attività:</span> <span class="sub-value">$1</span></div>');
        formatted = formatted.replace(/Controlli eseguiti:\s*([^\n<]+)/g, '<div class="sub-field"><span class="sub-label">Controlli eseguiti:</span> <span class="sub-value highlight">$1</span></div>');
        formatted = formatted.replace(/Linea attività:\s*([^\n<]+)/g, '<div class="activity-line">Linea attività: <em>$1</em></div>');
        formatted = formatted.replace(/Similarità:\s*(\d+\.\d+%)/g, '<span class="similarity">Similarità: <strong>$1</strong></span>');

        // Convert line breaks to proper spacing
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

    async loadPredefinedQuestions() {
        try {
            const response = await fetch(window.basePath + '/api/predefined-questions');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            if (data.status === 'success' && data.questions) {
                this.renderQuestionButtons(data.questions);
            }
        } catch (error) {
            console.error('Failed to load predefined questions:', error);
            // Hide the questions section if loading fails
            const questionsSection = document.getElementById('predefinedQuestions');
            if (questionsSection) {
                questionsSection.style.display = 'none';
            }
        }
    }

    renderQuestionButtons(questions) {
        if (!this.questionsContainer) {
            console.error('questionsContainer element not found!');
            return;
        }

        // Sort questions by order
        const sortedQuestions = questions.sort((a, b) => a.order - b.order);

        // Clear existing buttons
        this.questionsContainer.innerHTML = '';

        // Create and add buttons
        sortedQuestions.forEach(question => {
            const button = document.createElement('button');
            button.className = 'question-button';
            button.textContent = question.text;
            // Use title field if available, fallback to question
            button.title = question.title || question.question;
            button.dataset.question = question.question;
            button.dataset.questionId = question.id;
            button.dataset.category = question.category;

            // Add click handler
            button.addEventListener('click', () => {
                this.handleQuestionClick(question.question);
            });

            this.questionsContainer.appendChild(button);
        });
    }

    handleQuestionClick(question) {
        // Set the question in the input field and send it
        this.messageInput.value = question;
        this.sendMessage();
    }

    async sendQuestionDirectly(question) {
        // Alternative method: send question directly without showing in input
        this.addUserMessage(question);
        this.showTypingIndicator();

        try {
            const response = await this.sendToServer(question);
            this.hideTypingIndicator();

            if (response.status === 'success') {
                this.addBotMessage(response.message);
            } else {
                this.addBotMessage('Mi dispiace, si è verificato un errore. Riprova più tardi.');
                console.error('Server error:', response.error);
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addBotMessage('Mi dispiace, non riesco a connettermi al server. Controlla la tua connessione.');
            console.error('Network error:', error);
        }
    }
}

document.addEventListener('DOMContentLoaded', () => {
    new ChatBot();
});