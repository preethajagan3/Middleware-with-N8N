"""
Authentication and Security Module
JWT tokens, password hashing, encryption
"""

import os
import hashlib
import hmac
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify
import jwt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import base64
import secrets

from config import config
from logger import logger


class PasswordManager:
    """Secure password hashing and verification"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using PBKDF2"""
        salt = secrets.token_hex(16)
        key = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        )
        return f"{salt}${key.hex()}"
    
    @staticmethod
    def verify_password(password: str, hash_value: str) -> bool:
        """Verify password against hash"""
        try:
            salt, key = hash_value.split("$")
            computed_key = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                salt.encode(),
                100000
            )
            return computed_key.hex() == key
        except Exception as e:
            logger.error(f"Password verification error: {e}")
            return False


class EncryptionManager:
    """Encrypt and decrypt sensitive data"""
    
    def __init__(self, key: Optional[str] = None):
        """Initialize with encryption key"""
        self.key = key or config.ENCRYPTION_KEY
        # Generate Fernet key from custom key
        self.cipher_suite = Fernet(self._generate_fernet_key(self.key))
    
    @staticmethod
    def _generate_fernet_key(key: str) -> bytes:
        """Generate Fernet key from string"""
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"n8n_salt_fixed",
            iterations=100000,
        )
        derived_key = kdf.derive(key.encode())
        return base64.urlsafe_b64encode(derived_key)
    
    def encrypt(self, data: str) -> str:
        """Encrypt string data"""
        try:
            return self.cipher_suite.encrypt(data.encode()).decode()
        except Exception as e:
            logger.error(f"Encryption error: {e}")
            raise
    
    def decrypt(self, encrypted_data: str) -> str:
        """Decrypt string data"""
        try:
            return self.cipher_suite.decrypt(encrypted_data.encode()).decode()
        except Exception as e:
            logger.error(f"Decryption error: {e}")
            raise


class TokenManager:
    """JWT token generation and verification"""
    
    @staticmethod
    def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "type": "access"})
        
        encoded_jwt = jwt.encode(
            to_encode,
            config.SECRET_KEY,
            algorithm=config.ALGORITHM
        )
        return encoded_jwt
    
    @staticmethod
    def create_refresh_token(data: Dict[str, Any]) -> str:
        """Create JWT refresh token"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(days=config.REFRESH_TOKEN_EXPIRE_DAYS)
        to_encode.update({"exp": expire, "type": "refresh"})
        
        encoded_jwt = jwt.encode(
            to_encode,
            config.SECRET_KEY,
            algorithm=config.ALGORITHM
        )
        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(
                token,
                config.SECRET_KEY,
                algorithms=[config.ALGORITHM]
            )
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token has expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return None
    
    @staticmethod
    def generate_api_key() -> str:
        """Generate secure API key"""
        return secrets.token_urlsafe(32)


class APIKeyValidator:
    """Validate and manage API keys"""
    
    @staticmethod
    def create_key_hash(api_key: str) -> str:
        """Hash API key for storage"""
        return hashlib.sha256(api_key.encode()).hexdigest()
    
    @staticmethod
    def validate_key_format(api_key: str) -> bool:
        """Validate API key format"""
        return len(api_key) >= 32 and api_key.isalnum()
    
    @staticmethod
    def generate_webhook_token() -> str:
        """Generate secure webhook token"""
        return secrets.token_urlsafe(24)


class AuthDecorators:
    """Decorators for route protection"""
    
    @staticmethod
    def token_required(f):
        """Require valid JWT token"""
        @wraps(f)
        def decorated(*args, **kwargs):
            token = None
            
            # Check for token in header
            if "Authorization" in request.headers:
                auth_header = request.headers["Authorization"]
                try:
                    token = auth_header.split(" ")[1]
                except IndexError:
                    return jsonify({"error": "Invalid token format"}), 401
            
            if not token:
                return jsonify({"error": "Token is missing"}), 401
            
            payload = TokenManager.verify_token(token)
            if not payload:
                return jsonify({"error": "Invalid or expired token"}), 401
            
            request.user_id = payload.get("user_id")
            request.user_data = payload
            return f(*args, **kwargs)
        
        return decorated
    
    @staticmethod
    def api_key_required(f):
        """Require valid API key"""
        @wraps(f)
        def decorated(*args, **kwargs):
            api_key = request.headers.get("X-API-Key")
            
            if not api_key:
                return jsonify({"error": "API key is missing"}), 401
            
            # Validate API key (check against database in real implementation)
            # For now, simple format check
            if not APIKeyValidator.validate_key_format(api_key):
                return jsonify({"error": "Invalid API key format"}), 401
            
            request.api_key = api_key
            return f(*args, **kwargs)
        
        return decorated
    
    @staticmethod
    def admin_required(f):
        """Require admin user"""
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, "user_data") or not request.user_data.get("is_admin"):
                return jsonify({"error": "Admin access required"}), 403
            
            return f(*args, **kwargs)
        
        return decorated
    
    @staticmethod
    def webhook_auth_required(f):
        """Require webhook authentication"""
        @wraps(f)
        def decorated(*args, **kwargs):
            webhook_token = request.headers.get("X-Webhook-Token")
            
            if not webhook_token:
                return jsonify({"error": "Webhook token missing"}), 401
            
            request.webhook_token = webhook_token
            return f(*args, **kwargs)
        
        return decorated


class HMAC:
    """HMAC signature generation for webhooks"""
    
    @staticmethod
    def generate_signature(payload: bytes, secret: str) -> str:
        """Generate HMAC signature"""
        return hmac.new(
            secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
    
    @staticmethod
    def verify_signature(payload: bytes, signature: str, secret: str) -> bool:
        """Verify HMAC signature"""
        expected_signature = HMAC.generate_signature(payload, secret)
        return hmac.compare_digest(expected_signature, signature)


# Global instances
password_manager = PasswordManager()
encryption_manager = EncryptionManager()
token_manager = TokenManager()
api_key_validator = APIKeyValidator()
