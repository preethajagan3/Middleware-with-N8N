"""
Middleware and Flask Extensions
Rate limiting, request/response logging, error handling
"""

from flask import request, jsonify, g
from functools import wraps
from typing import Optional
import time
import json

from config import config
from logger import logger, metrics
from utils import RateLimitHelper, rate_limit_helper
from cache import cache_manager
from auth import token_manager


class RateLimitMiddleware:
    """Rate limiting middleware"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        if not config.RATE_LIMIT_ENABLED:
            return
        
        app.before_request(self.before_request)
        app.after_request(self.after_request)
    
    def before_request(self):
        """Check rate limit before request"""
        if not config.RATE_LIMIT_ENABLED:
            return
        
        # Get identifier (IP or user ID)
        user_id = self.get_user_id()
        identifier = user_id or request.remote_addr
        
        if rate_limit_helper.is_rate_limited(identifier):
            logger.warning(f"Rate limit exceeded for {identifier}")
            return jsonify({"error": "Rate limit exceeded"}), 429
    
    def after_request(self, response):
        """Log after request"""
        return response
    
    @staticmethod
    def get_user_id() -> Optional[str]:
        """Get user ID from token"""
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None
        
        try:
            token = auth_header.split(" ")[1]
            payload = token_manager.verify_token(token)
            if payload:
                return str(payload.get("user_id"))
        except:
            pass
        
        return None


class RequestResponseLoggingMiddleware:
    """Log all requests and responses"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.before_request(self.log_request)
        app.after_request(self.log_response)
    
    @staticmethod
    def log_request():
        """Log incoming request"""
        g.request_start_time = time.time()
        
        # Extract request info
        method = request.method
        path = request.path
        remote_addr = request.remote_addr
        
        # Log request
        logger.debug(
            f"{method} {path}",
            remote_addr=remote_addr,
            method=method,
            path=path,
            user_agent=request.user_agent.string
        )
    
    @staticmethod
    def log_response(response):
        """Log outgoing response"""
        duration_ms = (time.time() - g.request_start_time) * 1000 if hasattr(g, "request_start_time") else 0
        
        logger.debug(
            f"{request.method} {request.path} - {response.status_code}",
            status_code=response.status_code,
            duration_ms=duration_ms,
            content_length=len(response.get_data())
        )
        
        return response


class ErrorHandlerMiddleware:
    """Global error handling"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.errorhandler(400)(self.handle_bad_request)
        app.errorhandler(401)(self.handle_unauthorized)
        app.errorhandler(403)(self.handle_forbidden)
        app.errorhandler(404)(self.handle_not_found)
        app.errorhandler(429)(self.handle_rate_limit)
        app.errorhandler(500)(self.handle_server_error)
        app.errorhandler(Exception)(self.handle_exception)
    
    @staticmethod
    def handle_bad_request(e):
        """Handle 400 errors"""
        logger.warning(f"Bad request: {e}")
        return jsonify({"error": "Bad request"}), 400
    
    @staticmethod
    def handle_unauthorized(e):
        """Handle 401 errors"""
        logger.warning(f"Unauthorized: {e}")
        return jsonify({"error": "Unauthorized"}), 401
    
    @staticmethod
    def handle_forbidden(e):
        """Handle 403 errors"""
        logger.warning(f"Forbidden: {e}")
        return jsonify({"error": "Forbidden"}), 403
    
    @staticmethod
    def handle_not_found(e):
        """Handle 404 errors"""
        logger.debug(f"Not found: {e}")
        return jsonify({"error": "Not found"}), 404
    
    @staticmethod
    def handle_rate_limit(e):
        """Handle 429 errors"""
        logger.warning(f"Rate limit: {e}")
        return jsonify({"error": "Rate limit exceeded"}), 429
    
    @staticmethod
    def handle_server_error(e):
        """Handle 500 errors"""
        logger.error(f"Server error: {e}")
        metrics.record_error("internal_server_error", str(e))
        return jsonify({"error": "Internal server error"}), 500
    
    @staticmethod
    def handle_exception(e):
        """Handle unhandled exceptions"""
        logger.exception("Unhandled exception", exc=e)
        metrics.record_error(type(e).__name__, str(e))
        return jsonify({"error": "Internal server error"}), 500


class CORSMiddleware:
    """CORS handling"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.after_request(self.set_cors_headers)
    
    @staticmethod
    def set_cors_headers(response):
        """Set CORS headers"""
        allow_origins = config.CORS_ORIGINS
        
        if "*" in allow_origins:
            response.headers["Access-Control-Allow-Origin"] = "*"
        else:
            origin = request.headers.get("Origin")
            if origin in allow_origins:
                response.headers["Access-Control-Allow-Origin"] = origin
        
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-API-Key, X-Webhook-Token"
        response.headers["Access-Control-Max-Age"] = "3600"
        
        return response


class MetricsMiddleware:
    """Track API metrics"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.before_request(self.start_metrics)
        app.after_request(self.record_metrics)
    
    @staticmethod
    def start_metrics():
        """Start metrics collection"""
        g.metrics_start_time = time.time()
        metrics.record_api_call()
    
    @staticmethod
    def record_metrics(response):
        """Record metrics after request"""
        if hasattr(g, "metrics_start_time"):
            duration_ms = (time.time() - g.metrics_start_time) * 1000
            
            # Record based on status code
            if response.status_code >= 400:
                metrics.record_error(str(response.status_code), response.get_json().get("error", "Unknown error"))
        
        return response


class CacheHeadersMiddleware:
    """Add cache headers to responses"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.after_request(self.set_cache_headers)
    
    @staticmethod
    def set_cache_headers(response):
        """Set cache headers based on endpoint"""
        # Skip for non-200 responses
        if response.status_code != 200:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            return response
        
        path = request.path
        
        # Static files - cache for 1 year
        if path.startswith("/static/"):
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        
        # API read endpoints - cache for 5 minutes
        elif request.method in ["GET"]:
            response.headers["Cache-Control"] = "public, max-age=300"
        
        # Default - no cache
        else:
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        
        return response


class SecurityHeadersMiddleware:
    """Add security headers"""
    
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize Flask app"""
        app.after_request(self.set_security_headers)
    
    @staticmethod
    def set_security_headers(response):
        """Set security headers"""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response


def init_middleware(app):
    """Initialize all middleware"""
    RateLimitMiddleware(app)
    RequestResponseLoggingMiddleware(app)
    ErrorHandlerMiddleware(app)
    CORSMiddleware(app)
    MetricsMiddleware(app)
    CacheHeadersMiddleware(app)
    SecurityHeadersMiddleware(app)
    
    logger.info("All middleware initialized")
