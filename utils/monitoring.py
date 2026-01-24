import time
from typing import Callable, Any, Optional, Dict
from functools import wraps
import logging
from prometheus_client import start_http_server, Counter, Histogram, Gauge

# Initialize logger
logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status_code']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint']
)

MODEL_PREDICTION_TIME = Histogram(
    'model_prediction_seconds',
    'Time taken for model predictions',
    ['model_name']
)

MODEL_ERRORS = Counter(
    'model_errors_total',
    'Total number of model prediction errors',
    ['model_name', 'error_type']
)

SYSTEM_METRICS = {
    'memory_usage': Gauge('system_memory_usage_bytes', 'Memory usage in bytes'),
    'cpu_usage': Gauge('system_cpu_usage_percent', 'CPU usage percentage'),
    'disk_usage': Gauge('system_disk_usage_percent', 'Disk usage percentage')
}

class PerformanceMonitor:
    """Performance monitoring and metrics collection."""
    
    @staticmethod
    def track_latency(metric_name: str, labels: Optional[Dict[str, str]] = None):
        """Decorator to track function execution time."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    duration = time.time() - start_time
                    
                    # Record metrics
                    if labels:
                        REQUEST_LATENCY.labels(**labels).observe(duration)
                    else:
                        REQUEST_LATENCY.labels(
                            method=func.__name__,
                            endpoint=func.__module__
                        ).observe(duration)
                    
                    return result
                except Exception as e:
                    logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
                    raise
            return wrapper
        return decorator
    
    @staticmethod
    def track_errors(metric_name: str, labels: Optional[Dict[str, str]] = None):
        """Decorator to track function errors."""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs) -> Any:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    error_type = e.__class__.__name__
                    logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
                    
                    # Record error metric
                    if labels:
                        MODEL_ERRORS.labels(
                            model_name=labels.get('model_name', 'unknown'),
                            error_type=error_type
                        ).inc()
                    
                    raise
            return wrapper
        return decorator

def start_metrics_server(port: int = 8001) -> None:
    """Start the Prometheus metrics server."""
    try:
        start_http_server(port)
        logger.info(f"Metrics server started on port {port}")
    except Exception as e:
        logger.error(f"Failed to start metrics server: {str(e)}")
        raise

def update_system_metrics():
    """Update system metrics (CPU, memory, disk usage)."""
    try:
        import psutil
        
        # Memory usage
        memory = psutil.virtual_memory()
        SYSTEM_METRICS['memory_usage'].set(memory.used)
        
        # CPU usage
        cpu_percent = psutil.cpu_percent(interval=1)
        SYSTEM_METRICS['cpu_usage'].set(cpu_percent)
        
        # Disk usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        SYSTEM_METRICS['disk_usage'].set(disk_percent)
        
    except ImportError:
        logger.warning("psutil not installed. System metrics will not be collected.")
    except Exception as e:
        logger.error(f"Error updating system metrics: {str(e)}", exc_info=True)
