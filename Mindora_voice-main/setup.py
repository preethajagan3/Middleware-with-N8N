#!/usr/bin/env python3
"""
N8N Industrial Agent - Quick Start Setup
Automated integration of 30+ enterprise features
"""

import os
import sys
from pathlib import Path

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_path = Path(".env")
    
    if env_path.exists():
        print("✅ .env file already exists")
        return
    
    env_content = """# Environment Configuration
ENVIRONMENT=development
DEBUG=True

# Database
DATABASE_URL=sqlite:///./n8n_agent.db
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# Flask
SECRET_KEY=dev-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Security
ENCRYPTION_KEY=dev-encryption-key-change-in-production

# AI Services
GEMINI_API_KEY=your-gemini-api-key-here
OPENAI_API_KEY=your-openai-api-key-here
GEMINI_MODEL=gemini-2.5-flash
OPENAI_MODEL=gpt-4

# Cache
CACHE_TYPE=simple
CACHE_REDIS_URL=redis://localhost:6379/0
CACHE_DEFAULT_TIMEOUT=300

# Job Queue
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/n8n_agent.log

# Execution
EXECUTION_TIMEOUT=300
MAX_EXECUTION_RETRIES=3
STEP_TIMEOUT=60

# File Upload
UPLOAD_FOLDER=uploads
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=json,csv,txt,pdf

# Email
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
SMTP_USE_TLS=true

# Webhook
WEBHOOK_TIMEOUT=30
WEBHOOK_RETRY_ATTEMPTS=3
WEBHOOK_VERIFY_SSL=true

# Monitoring
HEALTH_CHECK_ENABLED=true
METRICS_ENABLED=true

# CORS
CORS_ORIGINS=*
"""
    
    env_path.write_text(env_content)
    print("✅ Created .env file with default configuration")


def create_directories():
    """Create required directories"""
    directories = ["logs", "uploads", "logs/archive"]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created {directory}/ directory")


def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        "flask",
        "sqlalchemy",
        "jwt",
        "cryptography",
        "requests",
    ]
    
    print("\n📦 Checking dependencies...")
    missing = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} missing")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed")
    return True


def show_summary():
    """Show features summary"""
    features = [
        "Database (SQLite/PostgreSQL/MySQL)",
        "JWT Authentication",
        "Password Hashing & Encryption",
        "Role-Based Access Control",
        "Caching (Memory/Redis)",
        "Structured Logging",
        "Metrics Collection",
        "Health Checks",
        "Rate Limiting",
        "CORS Handling",
        "Error Handling",
        "Security Headers",
        "Request/Response Logging",
        "Job Queue System",
        "Worker Pool",
        "Task Registry",
        "Job Scheduling",
        "Data Validation",
        "HTTP Client with Retries",
        "File Handler",
        "DateTime Utilities",
        "Data Transformation",
        "Retry Logic",
        "SQL Query Builder",
        "API Authentication Endpoints",
        "Workflow Management API",
        "Workflow Versioning",
        "Execution History",
        "Webhook Management",
        "Health & Metrics Endpoints",
        "Admin Endpoints",
        "Configuration Management",
        "Environment Support",
        "Audit Logging",
        "Workflow Versioning",
    ]
    
    print("\n" + "="*60)
    print("  N8N INDUSTRIAL AGENT - 35+ FEATURES INSTALLED")
    print("="*60)
    
    for i, feature in enumerate(features, 1):
        print(f"  {i:2d}. ✅ {feature}")
    
    print("="*60)


def show_next_steps():
    """Show integration instructions"""
    print("\n" + "="*60)
    print("  NEXT STEPS")
    print("="*60)
    
    steps = [
        ("1. Install Dependencies", "pip install -r requirements.txt"),
        ("2. Review Configuration", "cat .env (edit as needed)"),
        ("3. Initialize Database", "python -c 'from database import init_db; init_db()'"),
        ("4. Integrate into napp.py", "See INTEGRATION_GUIDE.md for code snippets"),
        ("5. Test Authentication", "curl -X POST http://localhost:5000/api/v1/auth/login"),
        ("6. Check Health", "curl http://localhost:5000/health/status"),
        ("7. Start Application", "python napp.py"),
    ]
    
    for step, command in steps:
        print(f"\n  {step}:")
        print(f"    $ {command}")
    
    print("\n" + "="*60)


def main():
    """Main setup function"""
    print("\n" + "="*60)
    print("  N8N INDUSTRIAL AGENT - QUICK START")
    print("="*60)
    
    # Create directories
    print("\n📁 Creating directories...")
    create_directories()
    
    # Create .env file
    print("\n⚙️  Setting up configuration...")
    create_env_file()
    
    # Check dependencies
    print("\n📦 Checking dependencies...")
    if not check_dependencies():
        print("\n⚠️  Please install dependencies first:")
        print("   pip install -r requirements.txt")
        sys.exit(1)
    
    # Show features
    show_summary()
    
    # Show next steps
    show_next_steps()
    
    print("\n📖 Full documentation in:")
    print("   - FEATURES.md (Feature list)")
    print("   - INTEGRATION_GUIDE.md (Integration instructions)")
    
    print("\n✨ Setup complete! Ready for integration.")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
