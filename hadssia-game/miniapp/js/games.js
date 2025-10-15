// Game logic for Hadssia Mini App

class GameManager {
    constructor() {
        this.currentGame = null;
        this.gameTimer = null;
        this.selectedPrediction = null;
        this.selectedAmount = null;
        this.refreshInterval = null;
        
        // Game configuration
        this.config = {
            refreshIntervalMs: 30000, // 30 seconds
            betAmounts: [10, 25, 50],
            multiplier: 1.8,
            gameTypes: {
                dollar: {
                    name: 'دلار آمریکا',
                    symbol: '💵',
                    unit: 'تومان'
                },
                bitcoin: {
                    name: 'بیت کوین',
                    symbol: '₿',
                    unit: 'دلار'
                },
                gold: {
                    name: 'طلا',
                    symbol: '🥇',
                    unit: 'دلار'
                }
            }
        };
        
        this.init();
    }
    
    init() {
        this.setupEventListeners();
        this.loadGameData();
        this.startRefreshTimer();
    }
    
    setupEventListeners() {
        // Prediction buttons
        const predictionButtons = document.querySelectorAll('.prediction-btn');
        predictionButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const prediction = e.currentTarget.dataset.prediction;
                this.selectPrediction(prediction);
            });
        });
        
        // Bet amount buttons
        const betButtons = document.querySelectorAll('.bet-btn');
        betButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const amount = parseInt(e.currentTarget.dataset.amount);
                this.selectBetAmount(amount);
            });
        });
        
        // Refresh button
        const refreshBtn = document.getElementById('refresh-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.refreshGameData();
            });
        }
    }
    
    async loadGameData() {
        try {
            utils.performance.mark('loadGameStart');
            
            // For now, we'll use mock data
            // In production, this would call the backend API
            const gameData = this.getMockGameData();
            
            this.currentGame = gameData;
            this.updateGameDisplay();
            
            utils.performance.log('Game data loaded', 'loadGameStart');
            
        } catch (error) {
            utils.handleError(error, 'loadGameData');
        }
    }
    
    getMockGameData() {
        // Mock data for testing
        const now = new Date();
        const endTime = new Date(now.getTime() + (25 * 60 * 1000)); // 25 minutes from now
        
        return {
            id: 1,
            game_type: 'dollar',
            title: 'پیش‌بینی قیمت دلار',
            current_value: 110500 + Math.floor(Math.random() * 2000 - 1000), // Random variation
            end_time: endTime.toISOString(),
            status: 'active',
            participants: Math.floor(Math.random() * 50) + 10
        };
    }
    
    updateGameDisplay() {
        if (!this.currentGame) return;
        
        try {
            // Update price
            const formattedPrice = utils.formatNumber(this.currentGame.current_value);
            utils.safeSetText('#dollar-price', formattedPrice);
            
            // Update participants
            utils.safeSetText('#dollar-participants', this.currentGame.participants.toString());
            
            // Update timer
            this.updateTimer();
            
            // Start timer if not already running
            if (!this.gameTimer) {
                this.startTimer();
            }
            
        } catch (error) {
            utils.handleError(error, 'updateGameDisplay');
        }
    }
    
    updateTimer() {
        if (!this.currentGame) return;
        
        try {
            const endTime = new Date(this.currentGame.end_time);
            const now = new Date();
            const timeLeft = Math.max(0, Math.floor((endTime - now) / 1000));
            
            const timerElement = document.getElementById('dollar-timer');
            if (timerElement) {
                const formattedTime = utils.formatTimeRemaining(timeLeft);
                timerElement.textContent = formattedTime;
                
                // Add urgent class if less than 5 minutes
                if (timeLeft < 300 && timeLeft > 0) {
                    timerElement.classList.add('urgent');
                } else {
                    timerElement.classList.remove('urgent');
                }
            }
            
            return timeLeft;
            
        } catch (error) {
            utils.handleError(error, 'updateTimer');
            return 0;
        }
    }
    
    startTimer() {
        if (this.gameTimer) {
            clearInterval(this.gameTimer);
        }
        
        this.gameTimer = setInterval(() => {
            const timeLeft = this.updateTimer();
            
            // If game ended, refresh data
            if (timeLeft <= 0) {
                this.gameEnded();
            }
        }, 1000);
    }
    
    stopTimer() {
        if (this.gameTimer) {
            clearInterval(this.gameTimer);
            this.gameTimer = null;
        }
    }
    
    gameEnded() {
        this.stopTimer();
        
        // Show game ended message
        utils.showToast('زمان بازی تمام شد! نتیجه بزودی اعلام می‌شود.', 'info', 5000);
        
        // Refresh game data to get new game
        setTimeout(() => {
            this.refreshGameData();
        }, 2000);
    }
    
    selectPrediction(prediction) {
        try {
            // Validate game is active
            if (!this.currentGame || this.currentGame.status !== 'active') {
                utils.showToast('بازی فعال نیست', 'error');
                return;
            }
            
            // Check if time is left
            const timeLeft = this.updateTimer();
            if (timeLeft <= 0) {
                utils.showToast('زمان بازی تمام شده است', 'error');
                return;
            }
            
            this.selectedPrediction = prediction;
            
            // Update UI
            this.updatePredictionButtons();
            this.showBetAmountSection();
            
            // Scroll to bet section
            const betSection = document.querySelector('.bet-amount-section');
            if (betSection) {
                utils.scrollToElement(betSection, 100);
            }
            
        } catch (error) {
            utils.handleError(error, 'selectPrediction');
        }
    }
    
    updatePredictionButtons() {
        const buttons = document.querySelectorAll('.prediction-btn');
        buttons.forEach(btn => {
            const btnPrediction = btn.dataset.prediction;
            if (btnPrediction === this.selectedPrediction) {
                btn.classList.add('selected');
            } else {
                btn.classList.remove('selected');
            }
        });
    }
    
    showBetAmountSection() {
        const betSection = document.querySelector('.bet-amount-section');
        if (betSection) {
            betSection.style.display = 'block';
            betSection.classList.add('slide-up');
        }
    }
    
    hideBetAmountSection() {
        const betSection = document.querySelector('.bet-amount-section');
        if (betSection) {
            betSection.style.display = 'none';
            betSection.classList.remove('slide-up');
        }
    }
    
    selectBetAmount(amount) {
        try {
            // Validate amount
            if (!this.config.betAmounts.includes(amount)) {
                utils.showToast('مقدار شرط نامعتبر', 'error');
                return;
            }
            
            // Check user balance (from app.js)
            if (window.app && window.app.userData) {
                const userCoins = window.app.userData.coins || 0;
                if (userCoins < amount) {
                    utils.showToast('سکه کافی ندارید', 'error');
                    return;
                }
            }
            
            this.selectedAmount = amount;
            
            // Update UI
            this.updateBetButtons();
            
            // Show confirmation modal
            this.showConfirmationModal();
            
        } catch (error) {
            utils.handleError(error, 'selectBetAmount');
        }
    }
    
    updateBetButtons() {
        const buttons = document.querySelectorAll('.bet-btn');
        buttons.forEach(btn => {
            const btnAmount = parseInt(btn.dataset.amount);
            if (btnAmount === this.selectedAmount) {
                btn.classList.add('selected');
            } else {
                btn.classList.remove('selected');
            }
        });
    }
    
    showConfirmationModal() {
        try {
            const modal = document.getElementById('confirmation-modal');
            if (!modal) return;
            
            // Update modal content
            utils.safeSetText('#confirm-game', this.config.gameTypes.dollar.name);
            utils.safeSetText('#confirm-prediction', utils.formatPredictionText(this.selectedPrediction));
            utils.safeSetText('#confirm-amount', `${this.selectedAmount} سکه`);
            
            const potentialWin = utils.calculatePotentialWinnings(this.selectedAmount, this.config.multiplier);
            utils.safeSetText('#confirm-potential', `${potentialWin} سکه`);
            
            // Show modal
            modal.style.display = 'flex';
            utils.fadeIn(modal, 300);
            
        } catch (error) {
            utils.handleError(error, 'showConfirmationModal');
        }
    }
    
    async confirmPrediction() {
        try {
            // Validate data
            const validation = utils.validatePredictionData(
                this.currentGame.id,
                this.selectedPrediction,
                this.selectedAmount
            );
            
            if (!validation.valid) {
                utils.showToast(validation.error, 'error');
                return;
            }
            
            // Close confirmation modal
            this.closeConfirmationModal();
            
            // Send data to Telegram
            const predictionData = {
                action: 'make_prediction',
                game_id: this.currentGame.id,
                prediction: this.selectedPrediction,
                coins_bet: this.selectedAmount
            };
            
            // Send to Telegram WebApp
            if (window.Telegram && window.Telegram.WebApp) {
                window.Telegram.WebApp.sendData(JSON.stringify(predictionData));
                
                // Show success modal
                this.showSuccessModal();
                
                // Reset selection
                this.resetSelection();
                
                // Update user balance (optimistic update)
                if (window.app && window.app.userData) {
                    window.app.userData.coins -= this.selectedAmount;
                    window.app.updateUserDisplay();
                }
                
            } else {
                // Fallback for testing
                console.log('Prediction data:', predictionData);
                utils.showToast('پیش‌بینی ثبت شد (حالت تست)', 'success');
                this.showSuccessModal();
                this.resetSelection();
            }
            
        } catch (error) {
            utils.handleError(error, 'confirmPrediction');
        }
    }
    
    resetSelection() {
        this.selectedPrediction = null;
        this.selectedAmount = null;
        
        // Update UI
        const predictionButtons = document.querySelectorAll('.prediction-btn');
        predictionButtons.forEach(btn => btn.classList.remove('selected'));
        
        const betButtons = document.querySelectorAll('.bet-btn');
        betButtons.forEach(btn => btn.classList.remove('selected'));
        
        this.hideBetAmountSection();
    }
    
    showSuccessModal() {
        const modal = document.getElementById('success-modal');
        if (modal) {
            modal.style.display = 'flex';
            utils.fadeIn(modal, 300);
        }
    }
    
    closeConfirmationModal() {
        const modal = document.getElementById('confirmation-modal');
        if (modal) {
            utils.fadeOut(modal, 300);
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }
    }
    
    closeSuccessModal() {
        const modal = document.getElementById('success-modal');
        if (modal) {
            utils.fadeOut(modal, 300);
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }
    }
    
    closeErrorModal() {
        const modal = document.getElementById('error-modal');
        if (modal) {
            utils.fadeOut(modal, 300);
            setTimeout(() => {
                modal.style.display = 'none';
            }, 300);
        }
    }
    
    showErrorModal(message) {
        utils.safeSetText('#error-text', message);
        
        const modal = document.getElementById('error-modal');
        if (modal) {
            modal.style.display = 'flex';
            utils.fadeIn(modal, 300);
        }
    }
    
    async refreshGameData() {
        try {
            const refreshBtn = document.getElementById('refresh-btn');
            utils.setLoading(refreshBtn, true);
            
            // Simulate API call delay
            await new Promise(resolve => setTimeout(resolve, 1000));
            
            await this.loadGameData();
            
            utils.showToast('اطلاعات بازی بروزرسانی شد', 'success', 2000);
            
        } catch (error) {
            utils.handleError(error, 'refreshGameData');
        } finally {
            const refreshBtn = document.getElementById('refresh-btn');
            utils.setLoading(refreshBtn, false);
        }
    }
    
    startRefreshTimer() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
        }
        
        this.refreshInterval = setInterval(() => {
            this.refreshGameData();
        }, this.config.refreshIntervalMs);
    }
    
    stopRefreshTimer() {
        if (this.refreshInterval) {
            clearInterval(this.refreshInterval);
            this.refreshInterval = null;
        }
    }
    
    destroy() {
        this.stopTimer();
        this.stopRefreshTimer();
        
        // Remove event listeners
        const buttons = document.querySelectorAll('.prediction-btn, .bet-btn, #refresh-btn');
        buttons.forEach(btn => {
            btn.replaceWith(btn.cloneNode(true));
        });
    }
}

// Global functions for modal handling
window.closeConfirmationModal = function() {
    if (window.gameManager) {
        window.gameManager.closeConfirmationModal();
    }
};

window.confirmPrediction = function() {
    if (window.gameManager) {
        window.gameManager.confirmPrediction();
    }
};

window.closeSuccessModal = function() {
    if (window.gameManager) {
        window.gameManager.closeSuccessModal();
    }
};

window.closeErrorModal = function() {
    if (window.gameManager) {
        window.gameManager.closeErrorModal();
    }
};

window.refreshGameData = function() {
    if (window.gameManager) {
        window.gameManager.refreshGameData();
    }
};