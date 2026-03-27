# app/middleware.py
"""
Middleware for authentication, logging, and error handling
"""
from functools import wraps
from flask import request, jsonify, g
import time
import logging
import jwt
import os

logger = logging.getLogger(__name__)

def token_required(f):
    """Decorator to require authentication token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        
        try:
            # Remove 'Bearer ' prefix if present
            if token.startswith('Bearer '):
                token = token[7:]
            
            # Verify token
            data = jwt.decode(token, os.environ.get('SECRET_KEY'), algorithms=['HS256'])
            g.user_id = data['user_id']
            
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired!'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Token is invalid!'}), 401
        
        return f(*args, **kwargs)
    
    return decorated

class RequestLogger:
    """Middleware to log all requests"""
    
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        start_time = time.time()
        
        # Log request
        method = environ.get('REQUEST_METHOD')
        path = environ.get('PATH_INFO')
        logger.info(f"Request: {method} {path}")
        
        # Process request
        def custom_start_response(status, headers, exc_info=None):
            # Log response
            duration = time.time() - start_time
            logger.info(f"Response: {status} - Duration: {duration:.3f}s")
            return start_response(status, headers, exc_info)
        
        return self.app(environ, custom_start_response)

class RateLimiter:
    """Simple rate limiting middleware"""
    
    def __init__(self, app, limit=100, window=60):
        self.app = app
        self.limit = limit
        self.window = window
        self.requests = {}
    
    def __call__(self, environ, start_response):
        client_ip = environ.get('REMOTE_ADDR')
        current_time = time.time()
        
        # Clean old requests
        if client_ip in self.requests:
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if current_time - req_time < self.window
            ]
        
        # Check rate limit
        if client_ip in self.requests and len(self.requests[client_ip]) >= self.limit:
            start_response('429 Too Many Requests', [])
            return [b'Rate limit exceeded. Please try again later.']
        
        # Record request
        if client_ip not in self.requests:
            self.requests[client_ip] = []
        self.requests[client_ip].append(current_time)
        
        return self.app(environ, start_response)

def cors_middleware(app):
    """Add CORS headers to all responses"""
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
        return response
    return app