"""
Database Models and Configuration
Industrial-grade n8n agent database layer
"""

import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, Float, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import json

# Database URL - supports SQLite, PostgreSQL, MySQL
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "sqlite:///./n8n_agent.db"
)

# Create engine with connection pooling
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ============== MODELS ==============

class User(Base):
    """User account model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    api_keys = relationship("APIKey", back_populates="user", cascade="all, delete-orphan")
    workflows = relationship("Workflow", back_populates="owner", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")


class APIKey(Base):
    """API Key management for external services"""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, index=True)  # e.g., "OpenAI API", "Gemini API"
    service = Column(String, index=True)  # Service type identifier
    key_encrypted = Column(String)  # Encrypted key value
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    expiry = Column(DateTime)  # Expiration date
    
    user = relationship("User", back_populates="api_keys")


class Workflow(Base):
    """Workflow definition and metadata"""
    __tablename__ = "workflows"
    
    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String, index=True)
    description = Column(Text)
    nodes = Column(JSON)  # Workflow nodes structure
    edges = Column(JSON)  # Connections between nodes
    version = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    trigger_type = Column(String)  # webhook, cron, manual, etc.
    cron_expression = Column(String)  # For scheduled workflows
    tags = Column(JSON)  # Tags for categorization
    custom_metadata = Column(JSON)  # Custom metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    owner = relationship("User", back_populates="workflows")
    executions = relationship("WorkflowExecution", back_populates="workflow", cascade="all, delete-orphan")
    versions = relationship("WorkflowVersion", back_populates="workflow", cascade="all, delete-orphan")


class WorkflowVersion(Base):
    """Track workflow versions for rollback"""
    __tablename__ = "workflow_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    version_number = Column(Integer)
    nodes = Column(JSON)
    edges = Column(JSON)
    changelog = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String)  # Username who made the change
    
    workflow = relationship("Workflow", back_populates="versions")


class WorkflowExecution(Base):
    """Track workflow execution history"""
    __tablename__ = "workflow_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    execution_id = Column(String, unique=True, index=True)
    status = Column(String, index=True)  # running, completed, failed, timeout
    trigger_source = Column(String)  # manual, webhook, cron, api
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_message = Column(Text)
    execution_time_ms = Column(Float)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    workflow = relationship("Workflow", back_populates="executions")
    steps = relationship("StepExecution", back_populates="execution", cascade="all, delete-orphan")


class StepExecution(Base):
    """Track individual step execution within workflow"""
    __tablename__ = "step_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(Integer, ForeignKey("workflow_executions.id"))
    node_id = Column(String)
    node_type = Column(String)
    status = Column(String)  # success, failed, skipped
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_message = Column(Text)
    execution_time_ms = Column(Float)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    execution = relationship("WorkflowExecution", back_populates="steps")


class Webhook(Base):
    """Webhook endpoint management"""
    __tablename__ = "webhooks"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    webhook_id = Column(String, unique=True, index=True)  # url-safe token
    url = Column(String, unique=True)
    is_active = Column(Boolean, default=True)
    method = Column(String, default="POST")  # GET, POST, PUT, DELETE
    headers_template = Column(JSON)  # Expected headers
    auth_token = Column(String)  # Authentication token for webhook caller
    created_at = Column(DateTime, default=datetime.utcnow)
    last_triggered = Column(DateTime)
    trigger_count = Column(Integer, default=0)


class ScheduledJob(Base):
    """Scheduled job management"""
    __tablename__ = "scheduled_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    cron_expression = Column(String)
    is_active = Column(Boolean, default=True)
    next_run = Column(DateTime)
    last_run = Column(DateTime)
    last_status = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    """Audit trail for compliance and monitoring"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String, index=True)  # create, update, delete, execute, etc.
    resource_type = Column(String)  # workflow, webhook, api_key, etc.
    resource_id = Column(String)
    changes = Column(JSON)  # What changed
    status = Column(String)  # success, failure
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class VariableStore(Base):
    """Global variables and context store"""
    __tablename__ = "variables"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    name = Column(String, index=True)
    value = Column(JSON)
    data_type = Column(String)  # string, number, boolean, json, secret
    is_secret = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ExecutionCache(Base):
    """Cache execution results for performance"""
    __tablename__ = "execution_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(String, index=True)
    node_id = Column(String, index=True)
    cache_key = Column(String, unique=True, index=True)
    cached_data = Column(JSON)
    ttl_seconds = Column(Integer)  # Time to live
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)


class ErrorLog(Base):
    """Detailed error logging for debugging"""
    __tablename__ = "error_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    workflow_id = Column(Integer, ForeignKey("workflows.id"))
    execution_id = Column(String)
    node_id = Column(String)
    error_type = Column(String)
    error_message = Column(Text)
    stack_trace = Column(Text)
    context = Column(JSON)
    severity = Column(String)  # critical, error, warning, info
    created_at = Column(DateTime, default=datetime.utcnow)


class IntegrationConfig(Base):
    """Third-party integration configurations"""
    __tablename__ = "integration_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    service_type = Column(String)  # slack, email, github, jira, etc.
    config_data = Column(JSON)  # Encrypted configuration
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Create all tables
def init_db():
    """Initialize database and create all tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized")


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
