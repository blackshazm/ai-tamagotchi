// Tamagotchi IA - Interface Interativa
class TamagotchiGame {
    constructor() {
        this.apiBaseUrl = 'http://localhost:8000';
        this.petStats = {
            happiness: 85,
            hunger: 60,
            energy: 75,
            intelligence: 90
        };
        this.petState = 'idle';
        this.isConnected = false;
        
        this.init();
    }

    async init() {
        this.bindEvents();
        this.startAnimations();
        await this.checkConnection();
        this.updateUI();
        this.startStatsDecay();
        this.showWelcomeMessage();
    }

    // Event Listeners
    bindEvents() {
        // Action buttons
        document.getElementById('feedBtn').addEventListener('click', () => this.feedPet());
        document.getElementById('playBtn').addEventListener('click', () => this.playWithPet());
        document.getElementById('sleepBtn').addEventListener('click', () => this.putPetToSleep());
        document.getElementById('chatBtn').addEventListener('click', () => this.openChat());
        document.getElementById('learnBtn').addEventListener('click', () => this.teachPet());
        document.getElementById('cleanBtn').addEventListener('click', () => this.cleanPet());

        // Chat functionality
        document.getElementById('closeChatBtn').addEventListener('click', () => this.closeChat());
        document.getElementById('sendMessageBtn').addEventListener('click', () => this.sendMessage());
        document.getElementById('chatInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });

        // Control buttons
        document.getElementById('settingsBtn').addEventListener('click', () => this.openSettings());
        document.getElementById('infoBtn').addEventListener('click', () => this.showInfo());
        document.getElementById('saveBtn').addEventListener('click', () => this.saveGame());

        // Pet interaction
        document.getElementById('petCharacter').addEventListener('click', () => this.petInteraction());
    }

    // API Connection
    async checkConnection() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/health`);
            if (response.ok) {
                this.isConnected = true;
                this.updateConnectionStatus('Conectado', 'success');
            } else {
                throw new Error('API não disponível');
            }
        } catch (error) {
            this.isConnected = false;
            this.updateConnectionStatus('Desconectado', 'error');
            console.error('Erro de conexão:', error);
        }
    }

    updateConnectionStatus(status, type) {
        const statusElement = document.getElementById('connectionStatus');
        statusElement.innerHTML = `<i class="fas fa-circle"></i><span>${status}</span>`;
        statusElement.className = `connection-status ${type}`;
    }

    // Pet Actions
    async feedPet() {
        if (this.petState === 'eating') return;
        
        this.showLoading();
        this.setPetState('eating');
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/feed', 'POST');
            }
            
            this.petStats.hunger = Math.min(100, this.petStats.hunger + 25);
            this.petStats.happiness = Math.min(100, this.petStats.happiness + 10);
            
            this.showNotification('🍎 Pet alimentado com sucesso!', 'success');
            this.showStatusEffect('eating');
            
        } catch (error) {
            this.showNotification('Erro ao alimentar o pet', 'error');
        } finally {
            this.hideLoading();
            setTimeout(() => this.setPetState('idle'), 2000);
        }
    }

    async playWithPet() {
        if (this.petState === 'playing') return;
        
        this.showLoading();
        this.setPetState('playing');
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/play', 'POST');
            }
            
            this.petStats.happiness = Math.min(100, this.petStats.happiness + 20);
            this.petStats.energy = Math.max(0, this.petStats.energy - 15);
            
            this.showNotification('🎮 Que divertido! Pet está feliz!', 'success');
            this.showStatusEffect('happy');
            this.animatePetJump();
            
        } catch (error) {
            this.showNotification('Erro ao brincar com o pet', 'error');
        } finally {
            this.hideLoading();
            setTimeout(() => this.setPetState('idle'), 3000);
        }
    }

    async putPetToSleep() {
        if (this.petState === 'sleeping') return;
        
        this.showLoading();
        this.setPetState('sleeping');
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/sleep', 'POST');
            }
            
            this.petStats.energy = Math.min(100, this.petStats.energy + 30);
            this.petStats.happiness = Math.min(100, this.petStats.happiness + 5);
            
            this.showNotification('😴 Pet está descansando...', 'success');
            this.showStatusEffect('sleeping');
            this.animatePetSleep();
            
        } catch (error) {
            this.showNotification('Erro ao colocar pet para dormir', 'error');
        } finally {
            this.hideLoading();
            setTimeout(() => this.setPetState('idle'), 5000);
        }
    }

    async teachPet() {
        this.showLoading();
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/learn', 'POST');
            }
            
            this.petStats.intelligence = Math.min(100, this.petStats.intelligence + 15);
            this.petStats.energy = Math.max(0, this.petStats.energy - 10);
            
            this.showNotification('🧠 Pet aprendeu algo novo!', 'success');
            this.animatePetThink();
            
        } catch (error) {
            this.showNotification('Erro ao ensinar o pet', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async cleanPet() {
        this.showLoading();
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/clean', 'POST');
            }
            
            this.petStats.happiness = Math.min(100, this.petStats.happiness + 15);
            
            this.showNotification('🚿 Pet está limpinho e cheiroso!', 'success');
            this.animatePetSparkle();
            
        } catch (error) {
            this.showNotification('Erro ao limpar o pet', 'error');
        } finally {
            this.hideLoading();
        }
    }

    // Chat Functionality
    openChat() {
        document.getElementById('chatInterface').classList.add('active');
        document.getElementById('chatInput').focus();
    }

    closeChat() {
        document.getElementById('chatInterface').classList.remove('active');
    }

    async sendMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        
        if (!message) return;
        
        this.addMessageToChat(message, 'user');
        input.value = '';
        
        this.showTypingIndicator();
        
        try {
            let response;
            if (this.isConnected) {
                response = await this.callAPI('/api/v1/chat', 'POST', { message });
            } else {
                response = { response: this.getOfflineResponse(message) };
            }
            
            this.hideTypingIndicator();
            this.addMessageToChat(response.response || 'Desculpe, não entendi.', 'bot');
            
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessageToChat('Desculpe, ocorreu um erro. Tente novamente.', 'bot');
        }
    }

    addMessageToChat(message, sender) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const avatar = sender === 'user' ? '👤' : '🤖';
        
        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <p>${message}</p>
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    showTypingIndicator() {
        const chatMessages = document.getElementById('chatMessages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot-message typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <p>Digitando...</p>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    hideTypingIndicator() {
        const typingIndicator = document.querySelector('.typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    getOfflineResponse(message) {
        const responses = [
            'Olá! Estou aqui para conversar com você!',
            'Que interessante! Me conte mais sobre isso.',
            'Estou aprendendo muito com nossas conversas!',
            'Você é muito legal! Gosto de falar com você.',
            'Hmm, deixe-me pensar sobre isso...',
            'Isso me lembra de algo que aprendi recentemente!',
            'Você tem alguma pergunta para mim?'
        ];
        
        return responses[Math.floor(Math.random() * responses.length)];
    }

    // Pet Interactions
    petInteraction() {
        this.animatePetBounce();
        this.showNotification('😊 Pet ficou feliz com sua atenção!', 'success');
        this.petStats.happiness = Math.min(100, this.petStats.happiness + 5);
        this.updateUI();
    }

    // Animations
    animatePetJump() {
        const pet = document.getElementById('petCharacter');
        pet.style.animation = 'none';
        setTimeout(() => {
            pet.style.animation = 'float 0.5s ease-in-out 3';
        }, 10);
    }

    animatePetBounce() {
        const pet = document.getElementById('petCharacter');
        pet.style.transform = 'scale(1.1)';
        setTimeout(() => {
            pet.style.transform = 'scale(1)';
        }, 200);
    }

    animatePetSleep() {
        const eyes = document.getElementById('petEyes');
        eyes.style.transform = 'scaleY(0.1)';
        setTimeout(() => {
            eyes.style.transform = 'scaleY(1)';
        }, 5000);
    }

    animatePetThink() {
        const pet = document.getElementById('petCharacter');
        pet.style.filter = 'brightness(1.2)';
        setTimeout(() => {
            pet.style.filter = 'brightness(1)';
        }, 1000);
    }

    animatePetSparkle() {
        const pet = document.getElementById('petCharacter');
        pet.style.boxShadow = '0 0 20px rgba(255, 215, 0, 0.8)';
        setTimeout(() => {
            pet.style.boxShadow = 'none';
        }, 2000);
    }

    // Pet State Management
    setPetState(state) {
        this.petState = state;
        const petBody = document.querySelector('.pet-body');
        petBody.className = `pet-body ${state}`;
    }

    showStatusEffect(effect) {
        const effectElement = document.getElementById(`${effect}Effect`);
        if (effectElement) {
            effectElement.classList.add('active');
            setTimeout(() => {
                effectElement.classList.remove('active');
            }, 3000);
        }
    }

    // UI Updates
    updateUI() {
        this.updateStatBars();
        this.updatePetAppearance();
    }

    updateStatBars() {
        Object.keys(this.petStats).forEach(stat => {
            const bar = document.getElementById(`${stat}Bar`);
            const value = document.getElementById(`${stat}Value`);
            
            if (bar && value) {
                bar.style.width = `${this.petStats[stat]}%`;
                value.textContent = `${this.petStats[stat]}%`;
            }
        });
    }

    updatePetAppearance() {
        const petBody = document.querySelector('.pet-body');
        const happiness = this.petStats.happiness;
        
        if (happiness > 80) {
            petBody.style.background = 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 50%, #fecfef 100%)';
        } else if (happiness > 50) {
            petBody.style.background = 'linear-gradient(135deg, #ffeaa7 0%, #fab1a0 100%)';
        } else {
            petBody.style.background = 'linear-gradient(135deg, #a8a8a8 0%, #d3d3d3 100%)';
        }
    }

    // Game Mechanics
    startStatsDecay() {
        setInterval(() => {
            if (this.petState !== 'sleeping') {
                this.petStats.hunger = Math.max(0, this.petStats.hunger - 1);
                this.petStats.energy = Math.max(0, this.petStats.energy - 0.5);
                this.petStats.happiness = Math.max(0, this.petStats.happiness - 0.3);
            }
            
            this.updateUI();
            this.checkPetNeeds();
        }, 30000); // A cada 30 segundos
    }

    checkPetNeeds() {
        if (this.petStats.hunger < 20) {
            this.showNotification('🍎 Seu pet está com fome!', 'warning');
        }
        
        if (this.petStats.energy < 20) {
            this.showNotification('😴 Seu pet está cansado!', 'warning');
        }
        
        if (this.petStats.happiness < 30) {
            this.showNotification('😢 Seu pet está triste!', 'warning');
        }
    }

    // Utility Functions
    async callAPI(endpoint, method = 'GET', data = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
            },
        };
        
        if (data) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(`${this.apiBaseUrl}${endpoint}`, options);
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }
        
        return await response.json();
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.add('active');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('active');
    }

    showNotification(message, type = 'info') {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.innerHTML = `<p>${message}</p>`;
        
        container.appendChild(notification);
        
        setTimeout(() => {
            notification.style.animation = 'slideInRight 0.3s ease-out reverse';
            setTimeout(() => {
                notification.remove();
            }, 300);
        }, 3000);
    }

    showWelcomeMessage() {
        setTimeout(() => {
            this.showNotification('🎉 Bem-vindo ao Tamagotchi IA!', 'success');
        }, 1000);
    }

    // Game Controls
    openSettings() {
        this.showNotification('⚙️ Configurações em desenvolvimento!', 'info');
    }

    showInfo() {
        this.showNotification('ℹ️ Tamagotchi IA v1.0 - Cuide bem do seu pet virtual!', 'info');
    }

    async saveGame() {
        this.showLoading();
        
        try {
            if (this.isConnected) {
                await this.callAPI('/api/v1/pet/save', 'POST', this.petStats);
            }
            
            localStorage.setItem('tamagotchiStats', JSON.stringify(this.petStats));
            this.showNotification('💾 Jogo salvo com sucesso!', 'success');
            
        } catch (error) {
            this.showNotification('Erro ao salvar o jogo', 'error');
        } finally {
            this.hideLoading();
        }
    }

    loadGame() {
        const savedStats = localStorage.getItem('tamagotchiStats');
        if (savedStats) {
            this.petStats = { ...this.petStats, ...JSON.parse(savedStats) };
            this.updateUI();
        }
    }

    // Animations and Effects
    startAnimations() {
        // Animação de respiração do pet
        setInterval(() => {
            if (this.petState === 'idle') {
                const petBody = document.querySelector('.pet-body');
                petBody.style.transform = 'scale(1.02)';
                setTimeout(() => {
                    petBody.style.transform = 'scale(1)';
                }, 500);
            }
        }, 3000);

        // Piscar dos olhos
        setInterval(() => {
            if (this.petState !== 'sleeping') {
                const eyes = document.getElementById('petEyes');
                eyes.style.transform = 'scaleY(0.1)';
                setTimeout(() => {
                    eyes.style.transform = 'scaleY(1)';
                }, 150);
            }
        }, Math.random() * 5000 + 2000);
    }
}

// Initialize the game when the page loads
document.addEventListener('DOMContentLoaded', () => {
    window.tamagotchiGame = new TamagotchiGame();
});

// Service Worker for offline functionality
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}