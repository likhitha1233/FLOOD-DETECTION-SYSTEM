// API Configuration
const API_BASE_URL = 'http://localhost:8000';
const WS_BASE_URL = 'ws://localhost:8000/ws';

// API Service
class ApiService {
    constructor() {
        this.token = localStorage.getItem('auth_token');
    }

    // Set authentication token
    setToken(token) {
        this.token = token;
        if (token) {
            localStorage.setItem('auth_token', token);
        } else {
            localStorage.removeItem('auth_token');
        }
    }

    // Get headers with auth if available
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json',
        };
        
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        
        return headers;
    }

    // Handle API responses
    async handleResponse(response) {
        const data = await response.json();
        if (!response.ok) {
            if (response.status === 401) {
                // Token expired or invalid
                this.setToken(null);
                window.location.href = '/login.html';
            }
            throw new Error(data.detail || 'Something went wrong');
        }
        return data;
    }

    // Authentication
    async login(email, password) {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: this.getHeaders(),
            body: JSON.stringify({ email, password })
        });
        const data = await this.handleResponse(response);
        this.setToken(data.access_token);
        return data;
    }

    async register(userData) {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: this.getHeaders(),
            body: JSON.stringify(userData)
        });
        return this.handleResponse(response);
    }

    // Sensor Data
    async getSensorData(sensorId = null) {
        const url = sensorId 
            ? `${API_BASE_URL}/sensors/${sensorId}`
            : `${API_BASE_URL}/sensors`;
        const response = await fetch(url, {
            headers: this.getHeaders()
        });
        return this.handleResponse(response);
    }

    // Flood Predictions
    async getPredictions(location = null) {
        const url = location 
            ? `${API_BASE_URL}/predictions?location=${encodeURIComponent(location)}`
            : `${API_BASE_URL}/predictions`;
        const response = await fetch(url, {
            headers: this.getHeaders()
        });
        return this.handleResponse(response);
    }

    // Historical Data
    async getHistoricalData(params = {}) {
        const query = new URLSearchParams(params).toString();
        const response = await fetch(`${API_BASE_URL}/historical?${query}`, {
            headers: this.getHeaders()
        });
        return this.handleResponse(response);
    }

    // WebSocket Connection
    createWebSocketConnection(callbacks = {}) {
        const ws = new WebSocket(WS_BASE_URL);
        
        ws.onopen = () => {
            console.log('WebSocket Connected');
            if (callbacks.onOpen) callbacks.onOpen();
            
            // Authenticate if token exists
            if (this.token) {
                ws.send(JSON.stringify({
                    type: 'auth',
                    token: this.token
                }));
            }
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (callbacks.onMessage) callbacks.onMessage(data);
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket Error:', error);
            if (callbacks.onError) callbacks.onError(error);
        };
        
        ws.onclose = () => {
            console.log('WebSocket Disconnected');
            if (callbacks.onClose) callbacks.onClose();
        };
        
        return ws;
    }
}

// Export a singleton instance
export const apiService = new ApiService();
