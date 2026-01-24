import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { apiService } from './api.js';

class FloodMap {
    constructor(mapId = 'map', options = {}) {
        // Default options
        this.options = {
            center: [26.2006, 92.9376], // Assam coordinates
            zoom: 8,
            minZoom: 7,
            maxZoom: 18,
            ...options
        };

        // Initialize map
        this.map = L.map(mapId).setView(
            this.options.center, 
            this.options.zoom
        );

        // Add tile layer (OpenStreetMap)
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: this.options.maxZoom
        }).addTo(this.map);

        // Initialize layer groups
        this.sensorLayer = L.layerGroup().addTo(this.map);
        this.floodLayer = L.layerGroup().addTo(this.map);
        this.markerLayer = L.layerGroup().addTo(this.map);

        // Initialize WebSocket connection
        this.ws = null;
        this.sensorMarkers = {};

        // Bind methods
        this.init = this.init.bind(this);
        this.addSensor = this.addSensor.bind(this);
        this.updateSensor = this.updateSensor.bind(this);
        this.addFloodZone = this.addFloodZone.bind(this);
        this.clearLayers = this.clearLayers.bind(this);
    }

    // Initialize map with data
    async init() {
        try {
            // Load sensor data
            const sensors = await apiService.getSensorData();
            sensors.forEach(sensor => this.addSensor(sensor));

            // Load flood predictions
            const predictions = await apiService.getPredictions();
            predictions.forEach(zone => this.addFloodZone(zone));

            // Connect to WebSocket for real-time updates
            this.connectWebSocket();

        } catch (error) {
            console.error('Error initializing map:', error);
        }
    }

    // Add sensor to the map
    addSensor(sensor) {
        const { id, lat, lng, name, status, lastReading } = sensor;
        
        // Create custom icon based on status
        const icon = L.divIcon({
            className: `sensor-marker ${status}`,
            html: `
                <div class="sensor-icon ${status}">
                    <i class="material-icons-round">sensors</i>
                    <span class="sensor-value">${lastReading?.value || 'N/A'}</span>
                </div>
                <div class="sensor-name">${name}</div>
            `,
            iconSize: [40, 40],
            iconAnchor: [20, 40],
            popupAnchor: [0, -40]
        });

        // Create or update marker
        if (this.sensorMarkers[id]) {
            this.sensorMarkers[id].setLatLng([lat, lng]);
            this.sensorMarkers[id].setIcon(icon);
        } else {
            const marker = L.marker([lat, lng], { icon })
                .bindPopup(this.createSensorPopup(sensor))
                .addTo(this.sensorLayer);
            
            this.sensorMarkers[id] = marker;
        }
    }

    // Update sensor data
    updateSensor(data) {
        const { sensorId, reading } = data;
        const marker = this.sensorMarkers[sensorId];
        
        if (marker) {
            // Update marker appearance based on new reading
            const icon = marker.getIcon();
            const valueEl = marker.getElement()?.querySelector('.sensor-value');
            if (valueEl) {
                valueEl.textContent = reading.value.toFixed(2);
            }
            
            // Update popup content
            marker.setPopupContent(this.createSensorPopup({
                ...marker.sensorData,
                lastReading: reading
            }));
        }
    }

    // Create sensor popup content
    createSensorPopup(sensor) {
        const { name, type, lastReading, status } = sensor;
        const time = lastReading ? new Date(lastReading.timestamp).toLocaleString() : 'N/A';
        const value = lastReading?.value !== undefined ? lastReading.value : 'N/A';
        const unit = this.getSensorUnit(type);
        
        return `
            <div class="sensor-popup">
                <h4>${name}</h4>
                <p><strong>Type:</strong> ${type}</p>
                <p><strong>Status:</strong> <span class="status-${status}">${status}</span></p>
                <p><strong>Last Reading:</strong> ${value} ${unit}</p>
                <p><small>Updated: ${time}</small></p>
                <a href="/sensor/${sensor.id}" class="btn btn-sm btn-primary mt-2">View Details</a>
            </div>
        `;
    }

    // Add flood zone to the map
    addFloodZone(zone) {
        const { id, coordinates, riskLevel, affectedAreas, timestamp } = zone;
        
        // Convert coordinates to Leaflet's format
        const latLngs = coordinates.map(coord => [coord.lat, coord.lng]);
        
        // Style based on risk level
        const style = this.getZoneStyle(riskLevel);
        
        // Create polygon for the flood zone
        const polygon = L.polygon(latLngs, style)
            .bindPopup(this.createZonePopup(zone))
            .addTo(this.floodLayer);
        
        // Add to layer group
        this.floodLayer.addLayer(polygon);
        
        return polygon;
    }

    // Get style for flood zone based on risk level
    getZoneStyle(riskLevel) {
        const styles = {
            high: {
                color: '#ef4444',
                fillColor: '#fecaca',
                fillOpacity: 0.5,
                weight: 2
            },
            medium: {
                color: '#f59e0b',
                fillColor: '#fef3c7',
                fillOpacity: 0.4,
                weight: 2
            },
            low: {
                color: '#10b981',
                fillColor: '#d1fae5',
                fillOpacity: 0.3,
                weight: 2
            }
        };
        
        return styles[riskLevel] || styles.medium;
    }

    // Create zone popup content
    createZonePopup(zone) {
        const { name, riskLevel, affectedAreas, confidence, timestamp } = zone;
        const time = new Date(timestamp).toLocaleString();
        
        return `
            <div class="zone-popup">
                <h4>${name}</h4>
                <p><strong>Risk Level:</strong> <span class="risk-${riskLevel}">${riskLevel.toUpperCase()}</span></p>
                <p><strong>Confidence:</strong> ${(confidence * 100).toFixed(1)}%</p>
                <p><strong>Affected Areas:</strong> ${affectedAreas.join(', ')}</p>
                <p><small>Last Updated: ${time}</small></p>
            </div>
        `;
    }

    // Connect to WebSocket for real-time updates
    connectWebSocket() {
        this.ws = apiService.createWebSocketConnection({
            onMessage: (data) => {
                if (data.type === 'sensor_update') {
                    this.updateSensor(data);
                } else if (data.type === 'flood_alert') {
                    this.handleFloodAlert(data);
                }
            },
            onError: (error) => {
                console.error('WebSocket error:', error);
            },
            onClose: () => {
                console.log('WebSocket connection closed. Reconnecting...');
                setTimeout(() => this.connectWebSocket(), 5000);
            }
        });
    }

    // Handle flood alert from WebSocket
    handleFloodAlert(alert) {
        // Show alert to user
        this.showAlert(alert);
        
        // Update flood zone on map
        if (alert.zone) {
            this.addFloodZone(alert.zone);
        }
    }

    // Show alert to user
    showAlert(alert) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${alert.level} fixed top-4 right-4 z-50 max-w-md`;
        alertDiv.innerHTML = `
            <div class="flex items-start">
                <div class="flex-shrink-0">
                    <i class="material-icons-round">${this.getAlertIcon(alert.level)}</i>
                </div>
                <div class="ml-3">
                    <h3 class="font-bold">${alert.title}</h3>
                    <p>${alert.message}</p>
                    <small>${new Date().toLocaleTimeString()}</small>
                </div>
                <button class="close-btn">&times;</button>
            </div>
        `;
        
        // Add close button handler
        const closeBtn = alertDiv.querySelector('.close-btn');
        closeBtn.addEventListener('click', () => {
            alertDiv.remove();
        });
        
        // Auto-remove after 10 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 10000);
        
        document.body.appendChild(alertDiv);
    }

    // Get icon for alert level
    getAlertIcon(level) {
        const icons = {
            danger: 'warning',
            warning: 'warning_amber',
            info: 'info',
            success: 'check_circle'
        };
        return icons[level] || 'notifications';
    }

    // Get unit for sensor type
    getSensorUnit(type) {
        const units = {
            water_level: 'm',
            rainfall: 'mm',
            temperature: '°C',
            humidity: '%',
            wind_speed: 'km/h'
        };
        return units[type] || '';
    }

    // Clear all layers
    clearLayers() {
        this.sensorLayer.clearLayers();
        this.floodLayer.clearLayers();
        this.markerLayer.clearLayers();
        this.sensorMarkers = {};
    }

    // Clean up
    destroy() {
        if (this.ws) {
            this.ws.close();
        }
        this.map.remove();
    }
}

// Export the FloodMap class
export default FloodMap;

// Helper function to initialize map with default options
export function initMap(containerId = 'map', options = {}) {
    const map = new FloodMap(containerId, options);
    map.init();
    return map;
}
