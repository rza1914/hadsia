// Main application logic for Hadssia Mini App

class HadssiaApp {
    constructor() {
        this.userData = null;
        this.gameManager = null;
        this.isLoading = true;
        
        this.init();
    }
    
    async init() {
        try {
            utils.performance.mark('appInitStart');
            
            // Initialize Telegram WebApp
            this.initTelegramWebApp();
            
            // Load user data
            await this.loadUserData();
            
            // Initialize game manager
            this.gameManager = new GameManager();
            window.gameManager = this.gameManager;
            
            // Update displays
            this.updateUserDisplay();
            
            // Hide loading screen and show app
            this.hideLoadingScreen();
            
            utils.performance.log('App initialization', 'appInitStart');
            
        } catch (error) {
            utils.handleError(error, 'App initialization');
            this.showErrorScreen();
        }
    }
    
    initTelegramWebApp() {
        try {
            if (window.Telegram && window.Telegram.WebApp) {
                const tg = window.Telegram.WebApp;
                
                // Expand the WebApp
                tg.expand();
                
                // Set main button (optional)
                tg.MainButton.setText('بستن');
                tg.MainButton.onClick(() => {
                    tg.close();
                });
                
                // Handle back button
                tg.BackButton.onClick(() => {
                    // Handle back navigation if needed
                    if (this.gameManager) {
                        this.gameManager.resetSelection();
                    }
                });
                
                // Set theme colors
                this.setTelegramTheme(tg);
                
                console.log('Telegram WebApp initialized successfully');
                
            } else {
                console.warn('Telegram WebApp not available - running in standalone mode');
            }
            
        } catch (error) {
            console.error('Error initializing Telegram WebApp:', error);
        }
    }
    
    setTelegramTheme(tg) {
        try {
            // Apply Telegram theme colors if available
            if (tg.themeParams) {
                const root = document.documentElement;
                
                if (tg.themeParams.bg_color) {
                    root.style.setProperty('--tg-bg-color', tg.themeParams.bg_color);
                }
                
                if (tg.themeParams.text_color) {
                    root.style.setProperty('--tg-text-color', tg.themeParams.text_color);
                }
                
                if (tg.themeParams.button_color) {
                    root.style.setProperty('--tg-button-color', tg.themeParams.button_color);
                }
            }
            
        } catch (error) {
            console.error('Error setting Telegram theme:', error);
        }
    }
    
    async loadUserData() {
        try {
            // Get user data from Telegram WebApp
            if (window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initDataUnsafe) {
                const initData = window.Telegram.WebApp.initDataUnsafe;
                
                if (initData.user) {
                    this.userData = {
                        id: initData.user.id,
                        first_name: initData.user.first_name,
                        last_name: initData.user.last_name,
                        username: initData.user.username,
                        language_code: initData.user.language_code,
                        coins: 100 // Default coins - will be updated from backend
                    };
                    
                    console.log('User data loaded from Telegram:', this.userData);
                    return;
                }
            }
            
            // Fallback for testing
            this.userData = {
                id: 123456789,
                first_name: 'کاربر تست',
                last_name: '',
                username: 'test_user',
                language_code: 'fa',
                coins: 100
            };
            
            console.log('Using fallback user data for testing');
            
        } catch (error) {
            utils.handleError(error, 'loadUserData');
            
            // Use default data
            this.userData = {
                id: 0,
                first_name: 'کاربر',
                coins: 0
            };
        }
    }
    
    updateUserDisplay() {
        try {
            if (!this.userData) return;
            
            // Update user name
            const displayName = utils.getUserDisplayName(this.userData);
            utils.safeSetText('#user-name', displayName);
            
            // Update user initial
            const userInitial = utils.getUserInitial(this.userData);
            utils.safeSetText('#user-initial', userInitial);
            
            // Update coins balance
            const formattedCoins = utils.formatNumber(this.userData.coins || 0);
            utils.safeSetText('#user-coins', formattedCoins);
            
        } catch (error) {
            utils.handleError(error, 'updateUserDisplay');
        }
    }
    
    hideLoadingScreen() {
        try {
            const loadingScreen = document.getElementById('loading-screen');
            const app = document.getElementById('app');
            
            if (loadingScreen && app) {
                utils.fadeOut(loadingScreen, 500);
                
                setTimeout(() => {
                    loadingScreen.style.display = 'none';
                    app.style.display = 'flex';
                    utils.fadeIn(app, 500);
                    this.isLoading = false;
                }, 500);
            }
            
        } catch (error) {
            utils.handleError(error, 'hideLoadingScreen');
        }
    }
    
    showErrorScreen() {
        try {
            const loadingScreen = document.getElementById('loading-screen');
            
            if (loadingScreen) {
                loadingScreen.innerHTML = `
                    <div class="error-content">
                        <span style="font-size: 48px; margin-bottom: 16px;">❌</span>
                        <p style="font-size: 18px; margin-bottom: 16px;">خطا در بارگذاری</p>
                        <button onclick="location.reload()" style="padding: 12px 24px; background: #ef4444; color: white; border: none; border-radius: 8px; font-family: inherit; cursor: pointer;">
                            تلاش دوباره
                        </button>
                    </div>
                `;
            }
            
        } catch (error) {
            console.error('Error showing error screen:', error);
        }
    }
    
    // Handle messages from bot
    handleBotMessage(message) {
        try {
            switch (message.type) {
                case 'balance_updated':
                    if (this.userData) {
                        this.userData.coins = message.coins;
                        this.updateUserDisplay();
                        utils.showToast('موجودی شما بروزرسانی شد', 'success');
                    }
                    break;
                    
                case 'prediction_result':
                    this.handlePredictionResult(message);
                    break;
                    
                case 'game_ended':
                    this.handleGameEnded(message);
                    break;
                    
                default:
                    console.log('Unknown message type:', message.type);
            }
            
        } catch (error) {
            utils.handleError(error, 'handleBotMessage');
        }
    }
    
    handlePredictionResult(message) {
        try {
            const { result, coins_won, game_title } = message;
            
            if (result === 'won') {
                utils.showToast(`تبریک! شما ${utils.formatNumber(coins_won)} سکه بردید!`, 'success', 5000);
                
                // Update user coins
                if (this.userData) {
                    this.userData.coins += coins_won;
                    this.updateUserDisplay();
                }
                
            } else if (result === 'lost') {
                utils.showToast('متاسفانه این دور باختید. بهتر شانس دفعه بعد!', 'error', 5000);
            }
            
            // Refresh game data
            if (this.gameManager) {
                setTimeout(() => {
                    this.gameManager.refreshGameData();
                }, 2000);
            }
            
        } catch (error) {
            utils.handleError(error, 'handlePredictionResult');
        }
    }
    
    handleGameEnded(message) {
        try {
            const { game_title, result, winners_count } = message;
            
            let toastMessage = `بازی ${game_title} تمام شد! `;
            
            if (winners_count > 0) {
                toastMessage += `${winners_count} نفر برنده شدند.`;
            } else {
                toastMessage += 'این دور برنده‌ای نداشتیم.';
            }
            
            utils.showToast(toastMessage, 'info', 5000);
            
            // Refresh game data to get new game
            if (this.gameManager) {
                setTimeout(() => {
                    this.gameManager.refreshGameData();
                }, 3000);
            }
            
        } catch (error) {
            utils.handleError(error, 'handleGameEnded');
        }
    }
    
    // Lifecycle methods
    onShow() {
        console.log('App shown');
        
        // Resume timers
        if (this.gameManager) {
            this.gameManager.startRefreshTimer();
        }
    }
    
    onHide() {
        console.log('App hidden');
        
        // Pause timers to save battery
        if (this.gameManager) {
            this.gameManager.stopRefreshTimer();
        }
    }
    
    onBeforeUnload() {
        console.log('App before unload');
        
        // Cleanup
        if (this.gameManager) {
            this.gameManager.destroy();
        }
    }
    
    // Public methods for external access
    getUserData() {
        return this.userData;
    }
    
    updateUserCoins(coins) {
        if (this.userData) {
            this.userData.coins = coins;
            this.updateUserDisplay();
        }
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    try {
        // Create global app instance
        window.app = new HadssiaApp();
        
        // Handle visibility change
        document.addEventListener('visibilitychange', () => {
            if (document.visibilityState === 'visible') {
                window.app.onShow();
            } else {
                window.app.onHide();
            }
        });
        
        // Handle before unload
        window.addEventListener('beforeunload', () => {
            window.app.onBeforeUnload();
        });
        
        // Handle Telegram WebApp events
        if (window.Telegram && window.Telegram.WebApp) {
            const tg = window.Telegram.WebApp;
            
            // Handle viewport changes
            tg.onEvent('viewportChanged', () => {
                console.log('Viewport changed:', tg.viewportHeight);
            });
            
            // Handle theme changes
            tg.onEvent('themeChanged', () => {
                console.log('Theme changed');
                window.app.setTelegramTheme(tg);
            });
        }
        
        console.log('Hadssia Mini App initialized successfully');
        
    } catch (error) {
        utils.handleError(error, 'App initialization');
    }
});

// Handle errors globally
window.addEventListener('error', (event) => {
    utils.handleError(event.error, 'Global error handler');
});

window.addEventListener('unhandledrejection', (event) => {
    utils.handleError(event.reason, 'Unhandled promise rejection');
});

// Add CSS classes for selected states
document.addEventListener('DOMContentLoaded', () => {
    const style = document.createElement('style');
    style.textContent = `
        .prediction-btn.selected {
            border-color: var(--primary-color) !important;
            background: rgba(36, 129, 204, 0.1) !important;
            transform: translateY(-2px);
            box-shadow: var(--shadow-md);
        }
        
        .bet-btn.selected {
            border-color: var(--primary-color) !important;
            background: rgba(36, 129, 204, 0.1) !important;
            transform: translateY(-2px);
            box-shadow: var(--shadow-md);
        }
        
        .bet-amount-section {
            animation: slideDown 0.3s ease-out;
        }
        
        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-10px);
                max-height: 0;
            }
            to {
                opacity: 1;
                transform: translateY(0);
                max-height: 300px;
            }
        }
    `;
    document.head.appendChild(style);
});