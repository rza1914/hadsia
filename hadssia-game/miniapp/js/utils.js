// Utility functions for Hadssia Mini App

// Format number with Persian separators
function formatNumber(number, decimals = 0) {
    if (typeof number !== 'number') return '0';
    
    return number.toLocaleString('fa-IR', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    });
}

// Format time remaining
function formatTimeRemaining(seconds) {
    if (seconds <= 0) return 'تمام شده';
    
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const remainingSeconds = seconds % 60;
    
    if (hours > 0) {
        return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    } else {
        return `${minutes.toString().padStart(2, '0')}:${remainingSeconds.toString().padStart(2, '0')}`;
    }
}

// Show toast notification
function showToast(message, type = 'info', duration = 3000) {
    // Remove existing toasts
    const existingToasts = document.querySelectorAll('.toast');
    existingToasts.forEach(toast => toast.remove());
    
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    // Add to page
    document.body.appendChild(toast);
    
    // Auto remove
    setTimeout(() => {
        if (toast.parentNode) {
            toast.remove();
        }
    }, duration);
}

// Get user display name
function getUserDisplayName(user) {
    if (user.first_name) {
        return user.last_name ? `${user.first_name} ${user.last_name}` : user.first_name;
    } else if (user.username) {
        return `@${user.username}`;
    } else {
        return 'کاربر';
    }
}

// Get user initial for avatar
function getUserInitial(user) {
    const name = getUserDisplayName(user);
    if (name && name !== 'کاربر') {
        return name.charAt(0).toUpperCase();
    }
    return 'ک';
}

// Validate prediction data
function validatePredictionData(gameId, prediction, coinsBet) {
    if (!gameId || gameId <= 0) {
        return { valid: false, error: 'شناسه بازی نامعتبر' };
    }
    
    if (!prediction || !['up', 'down'].includes(prediction)) {
        return { valid: false, error: 'پیش‌بینی نامعتبر' };
    }
    
    const validAmounts = [10, 25, 50];
    if (!coinsBet || !validAmounts.includes(parseInt(coinsBet))) {
        return { valid: false, error: 'مقدار شرط نامعتبر' };
    }
    
    return { valid: true };
}

// Calculate potential winnings
function calculatePotentialWinnings(coinsBet, multiplier = 1.8) {
    return Math.floor(coinsBet * multiplier);
}

// Format prediction text
function formatPredictionText(prediction) {
    switch (prediction) {
        case 'up':
            return '📈 بالا می‌رود';
        case 'down':
            return '📉 پایین می‌آید';
        default:
            return 'نامشخص';
    }
}

// Debounce function
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Throttle function
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    }
}

// Safe element selector
function safeGetElement(selector) {
    const element = document.querySelector(selector);
    if (!element) {
        console.warn(`Element not found: ${selector}`);
    }
    return element;
}

// Safe element text setter
function safeSetText(selector, text) {
    const element = safeGetElement(selector);
    if (element) {
        element.textContent = text;
    }
}

// Safe element HTML setter
function safeSetHTML(selector, html) {
    const element = safeGetElement(selector);
    if (element) {
        element.innerHTML = html;
    }
}

// Add loading state to element
function setLoading(element, loading = true) {
    if (!element) return;
    
    if (loading) {
        element.classList.add('loading');
        element.disabled = true;
    } else {
        element.classList.remove('loading');
        element.disabled = false;
    }
}

// Check if element is in viewport
function isInViewport(element) {
    if (!element) return false;
    
    const rect = element.getBoundingClientRect();
    return (
        rect.top >= 0 &&
        rect.left >= 0 &&
        rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
        rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
}

// Smooth scroll to element
function scrollToElement(element, offset = 0) {
    if (!element) return;
    
    const elementPosition = element.getBoundingClientRect().top;
    const offsetPosition = elementPosition + window.pageYOffset - offset;
    
    window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
    });
}

// Generate random ID
function generateId() {
    return Math.random().toString(36).substr(2, 9);
}

// Deep clone object
function deepClone(obj) {
    if (obj === null || typeof obj !== 'object') return obj;
    
    if (obj instanceof Date) {
        return new Date(obj.getTime());
    }
    
    if (obj instanceof Array) {
        return obj.map(item => deepClone(item));
    }
    
    if (typeof obj === 'object') {
        const clonedObj = {};
        for (let key in obj) {
            if (obj.hasOwnProperty(key)) {
                clonedObj[key] = deepClone(obj[key]);
            }
        }
        return clonedObj;
    }
}

// Local storage helpers
const storage = {
    set(key, value) {
        try {
            localStorage.setItem(key, JSON.stringify(value));
            return true;
        } catch (error) {
            console.error('Storage set error:', error);
            return false;
        }
    },
    
    get(key, defaultValue = null) {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (error) {
            console.error('Storage get error:', error);
            return defaultValue;
        }
    },
    
    remove(key) {
        try {
            localStorage.removeItem(key);
            return true;
        } catch (error) {
            console.error('Storage remove error:', error);
            return false;
        }
    },
    
    clear() {
        try {
            localStorage.clear();
            return true;
        } catch (error) {
            console.error('Storage clear error:', error);
            return false;
        }
    }
};

// Animation helpers
function fadeIn(element, duration = 300) {
    if (!element) return;
    
    element.style.opacity = '0';
    element.style.display = 'block';
    
    let start = null;
    
    function animate(timestamp) {
        if (!start) start = timestamp;
        
        const progress = (timestamp - start) / duration;
        
        if (progress < 1) {
            element.style.opacity = progress;
            requestAnimationFrame(animate);
        } else {
            element.style.opacity = '1';
        }
    }
    
    requestAnimationFrame(animate);
}

function fadeOut(element, duration = 300) {
    if (!element) return;
    
    let start = null;
    const initialOpacity = parseFloat(getComputedStyle(element).opacity);
    
    function animate(timestamp) {
        if (!start) start = timestamp;
        
        const progress = (timestamp - start) / duration;
        
        if (progress < 1) {
            element.style.opacity = initialOpacity * (1 - progress);
            requestAnimationFrame(animate);
        } else {
            element.style.opacity = '0';
            element.style.display = 'none';
        }
    }
    
    requestAnimationFrame(animate);
}

// Error handling helper
function handleError(error, context = 'Unknown') {
    console.error(`Error in ${context}:`, error);
    
    let message = 'خطای غیرمنتظره‌ای رخ داده است';
    
    if (error.message) {
        message = error.message;
    } else if (typeof error === 'string') {
        message = error;
    }
    
    showToast(message, 'error');
}

// Performance monitoring
const performance = {
    marks: {},
    
    mark(name) {
        this.marks[name] = Date.now();
    },
    
    measure(startMark, endMark) {
        const start = this.marks[startMark];
        const end = this.marks[endMark] || Date.now();
        
        if (!start) {
            console.warn(`Start mark '${startMark}' not found`);
            return 0;
        }
        
        return end - start;
    },
    
    log(name, startMark, endMark) {
        const duration = this.measure(startMark, endMark);
        console.log(`${name}: ${duration}ms`);
        return duration;
    }
};

// Export functions for use in other modules
window.utils = {
    formatNumber,
    formatTimeRemaining,
    showToast,
    getUserDisplayName,
    getUserInitial,
    validatePredictionData,
    calculatePotentialWinnings,
    formatPredictionText,
    debounce,
    throttle,
    safeGetElement,
    safeSetText,
    safeSetHTML,
    setLoading,
    isInViewport,
    scrollToElement,
    generateId,
    deepClone,
    storage,
    fadeIn,
    fadeOut,
    handleError,
    performance
};