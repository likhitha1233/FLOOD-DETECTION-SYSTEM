from fastapi import Request, Response
from fastapi.routing import APIRoute
from typing import Callable, Awaitable
import time
import logging
from prometheus_client import Counter, Histogram
from datetime import datetime

logger = logging.getLogger(__name__)

# Define metrics
REQUEST_COUNTER = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status_code']
)

REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint', 'status_code']
)

class MonitoringMiddleware:
    """Middleware for monitoring HTTP requests and responses."""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        
        start_time = time.time()
        request = Request(scope, receive)
        method = request.method
        url = request.url.path
        
        # Skip metrics for /metrics and /health endpoints
        if url in ['/metrics', '/health']:
            return await self.app(scope, receive, send)
        
        # Process the request
        response = await self.app(scope, receive, send)
        
        # Calculate request duration
        process_time = time.time() - start_time
        
        # Get response status code
        status_code = response.status_code if hasattr(response, 'status_code') else 200
        
        # Record metrics
        REQUEST_COUNTER.labels(
            method=method,
            endpoint=url,
            status_code=status_code
        ).inc()
        
        REQUEST_LATENCY.labels(
            method=method,
            endpoint=url,
            status_code=status_code
        ).observe(process_time)
        
        # Log the request
        logger.info(
            f"{method} {url} - {status_code} - {process_time:.4f}s",
            extra={
                'method': method,
                'url': url,
                'status_code': status_code,
                'duration': process_time,
                'timestamp': datetime.utcnow().isoformat()
            }
        )
        
        return response

class LoggingRoute(APIRoute):
    """Custom route class for detailed request/response logging."""
    
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()
        
        async def custom_route_handler(request: Request) -> Response:
            # Log request
            logger.info(
                f"Request: {request.method} {request.url}",
                extra={
                    'request': {
                        'method': request.method,
                        'url': str(request.url),
                        'headers': dict(request.headers),
                        'client': request.client.host if request.client else None,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                }
            )
            
            # Process the request
            start_time = time.time()
            response = await original_route_handler(request)
            process_time = time.time() - start_time
            
            # Log response
            logger.info(
                f"Response: {request.method} {request.url} - {response.status_code} - {process_time:.4f}s",
                extra={
                    'response': {
                        'status_code': response.status_code,
                        'duration': process_time,
                        'headers': dict(response.headers),
                        'timestamp': datetime.utcnow().isoformat()
                    }
                }
            )
            
            return response
        
        return custom_route_handler
