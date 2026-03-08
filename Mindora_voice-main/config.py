"""
Configuration Management System
Industrial-grade configuration with environment support
"""

import os
import json
from typing import Any, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration"""
    
    # Flask Settings
    DEBUG = os.environ.get("DEBUG", "False").lower() == "true"
    TESTING = os.environ.get("TESTING", "False").lower() == "true"
    
    # Database
    DATABASE_URL = os.environ.get(
        "DATABASE_URL",
        "sqlite:///./n8n_agent.db"
    )
    DATABASE_POOL_SIZE = int(os.environ.get("DATABASE_POOL_SIZE", "10"))
    DATABASE_MAX_OVERFLOW = int(os.environ.get("DATABASE_MAX_OVERFLOW", "20"))
    
    # API Settings
    API_TITLE = "N8N Industrial Agent"
    API_VERSION = "2.0.0"
    API_PREFIX = "/api/v1"
    
    # Security
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS = int(os.environ.get("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    
    # Encryption
    ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY", "default-insecure-key")
    
    # AI/LLM Configuration
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4")
    
    # Rate Limiting
    RATE_LIMIT_ENABLED = os.environ.get("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_REQUESTS = int(os.environ.get("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_PERIOD = int(os.environ.get("RATE_LIMIT_PERIOD", "60"))  # seconds
    
    # Caching
    CACHE_TYPE = os.environ.get("CACHE_TYPE", "simple")  # simple, redis
    CACHE_REDIS_URL = os.environ.get("CACHE_REDIS_URL", "redis://localhost:6379/0")
    CACHE_DEFAULT_TIMEOUT = int(os.environ.get("CACHE_DEFAULT_TIMEOUT", "300"))
    
    # Job Queue
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/1")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/2")
    
    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FILE = os.environ.get("LOG_FILE", "logs/n8n_agent.log")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Execution
    EXECUTION_TIMEOUT = int(os.environ.get("EXECUTION_TIMEOUT", "300"))  # seconds
    MAX_EXECUTION_RETRIES = int(os.environ.get("MAX_EXECUTION_RETRIES", "3"))
    STEP_TIMEOUT = int(os.environ.get("STEP_TIMEOUT", "60"))
    
    # Workflow
    MAX_WORKFLOW_SIZE = int(os.environ.get("MAX_WORKFLOW_SIZE", "10000"))  # nodes limit
    MAX_EXECUTION_HISTORY = int(os.environ.get("MAX_EXECUTION_HISTORY", "1000"))
    
    # File Storage
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "uploads")
    MAX_FILE_SIZE = int(os.environ.get("MAX_FILE_SIZE", "10485760"))  # 10MB
    ALLOWED_EXTENSIONS = set(os.environ.get("ALLOWED_EXTENSIONS", "json,csv,txt,pdf").split(","))
    
    # Email Configuration
    SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USERNAME = os.environ.get("SMTP_USERNAME")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD")
    SMTP_FROM_EMAIL = os.environ.get("SMTP_FROM_EMAIL")
    SMTP_USE_TLS = os.environ.get("SMTP_USE_TLS", "true").lower() == "true"
    
    # Webhook
    WEBHOOK_TIMEOUT = int(os.environ.get("WEBHOOK_TIMEOUT", "30"))
    WEBHOOK_RETRY_ATTEMPTS = int(os.environ.get("WEBHOOK_RETRY_ATTEMPTS", "3"))
    WEBHOOK_VERIFY_SSL = os.environ.get("WEBHOOK_VERIFY_SSL", "true").lower() == "true"
    
    # Monitoring & Health Check
    HEALTH_CHECK_ENABLED = os.environ.get("HEALTH_CHECK_ENABLED", "true").lower() == "true"
    METRICS_ENABLED = os.environ.get("METRICS_ENABLED", "true").lower() == "true"
    
    # CORS
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*").split(",")
    
    # Environment
    ENVIRONMENT = os.environ.get("ENVIRONMENT", "development")  # development, staging, production
    
    @classmethod
    def get_config(cls) -> Dict[str, Any]:
        """Get all config as dictionary"""
        return {k: v for k, v in cls.__dict__.items() if not k.startswith("_")}
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration"""
        if cls.ENVIRONMENT == "production":
            if cls.SECRET_KEY == "change-me-in-production":
                raise ValueError("SECRET_KEY must be set for production")
            if cls.ENCRYPTION_KEY == "default-insecure-key":
                raise ValueError("ENCRYPTION_KEY must be set for production")
        return True


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = "DEBUG"
    RATE_LIMIT_ENABLED = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    LOG_LEVEL = "WARNING"
    ENVIRONMENT = "production"


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_URL = "sqlite:///./test_n8n_agent.db"
    DEBUG = True


def get_config(environment: Optional[str] = None) -> Config:
    """Get configuration based on environment"""
    env = environment or os.environ.get("ENVIRONMENT", "development")
    
    if env == "production":
        return ProductionConfig()
    elif env == "testing":
        return TestingConfig()
    else:
        return DevelopmentConfig()


# Global config instance
config = get_config()
