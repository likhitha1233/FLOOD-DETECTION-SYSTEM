import { apiService } from './api.js';

class AuthService {
    constructor() {
        this.currentUser = null;
        this.loadUser();
    }

    // Load user from localStorage
    loadUser() {
        const user = localStorage.getItem('user');
        if (user) {
            this.currentUser = JSON.parse(user);
        }
    }

    // Save user to localStorage
    saveUser(user) {
        this.currentUser = user;
        if (user) {
            localStorage.setItem('user', JSON.stringify(user));
        } else {
            localStorage.removeItem('user');
        }
    }

    // Check if user is authenticated
    isAuthenticated() {
        return !!this.currentUser && !!apiService.token;
    }

    // Check if user has specific role
    hasRole(role) {
        return this.isAuthenticated() && this.currentUser.roles?.includes(role);
    }

    // Login user
    async login(email, password) {
        try {
            const data = await apiService.login(email, password);
            this.saveUser(data.user);
            return { success: true, data };
        } catch (error) {
            return { success: false, error: error.message };
        }
    }

    // Register new user
    async register(userData) {
        try {
            const data = await apiService.register(userData);
            return { success: true, data };
        } catch (error) {
            return { success: false, error: error.message };
        }
    }

    // Logout user
    logout() {
        this.saveUser(null);
        apiService.setToken(null);
        window.location.href = '/login.html';
    }

    // Get current user
    getCurrentUser() {
        return this.currentUser;
    }
}

// Export a singleton instance
export const authService = new AuthService();

// Protect routes that require authentication
export function protectedRoute() {
    if (!authService.isAuthenticated()) {
        window.location.href = '/login.html';
        return false;
    }
    return true;
}

// Initialize auth state when the script loads
window.addEventListener('DOMContentLoaded', () => {
    // If we're on a protected page and user is not authenticated, redirect to login
    const protectedPages = ['dashboard.html', 'profile.html', 'settings.html'];
    const currentPage = window.location.pathname.split('/').pop();
    
    if (protectedPages.includes(currentPage) && !authService.isAuthenticated()) {
        window.location.href = '/login.html';
    }
});
