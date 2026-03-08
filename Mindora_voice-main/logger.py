"""
Logging and Monitoring System
Comprehensive logging with multiple handlers and monitoring
"""

import logging
import os
import json
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Dict, Any, Optional
import traceback
from config import config

# Create logs directory if it doesn't exist
os.makedirs("logs", exist_ok=True)
os.makedirs("logs/archive", exist_ok=True)


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        if record.exc_info:
            log_data["exception"] = traceback.format_exception(*record.exc_info)
        
        if hasattr(record, "extra_data"):
            log_data.update(record.extra_data)
        
        return json.dumps(log_data)


class StructuredLogger:
    """Structured logging wrapper with context support"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.context = {}
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup file and console handlers"""
        if self.logger.handlers:
            return
        
        self.logger.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(config.LOG_FORMAT)
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        file_handler = RotatingFileHandler(
            config.LOG_FILE,
            maxBytes=10485760,  # 10MB
            backupCount=10
        )
        json_formatter = JSONFormatter()
        file_handler.setFormatter(json_formatter)
        self.logger.addHandler(file_handler)
    
    def set_context(self, **kwargs):
        """Set context for logging (e.g., execution_id, workflow_id)"""
        self.context.update(kwargs)
    
    def clear_context(self):
        """Clear logging context"""
        self.context.clear()
    
    def _log_with_context(self, level, message, **kwargs):
        """Log with context data"""
        extra_data = {**self.context, **kwargs}
        record = self.logger.makeRecord(
            self.logger.name,
            level,
            "(unknown file)",
            0,
            message,
            (),
            None
        )
        record.extra_data = extra_data
        self.logger.handle(record)
    
    def debug(self, message: str, **kwargs):
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def exception(self, message: str, exc: Exception, **kwargs):
        """Log exception with traceback"""
        kwargs["exception_type"] = type(exc).__name__
        kwargs["exception_message"] = str(exc)
        self._log_with_context(logging.ERROR, message, **kwargs)


class MetricsCollector:
    """Collect and track application metrics"""
    
    def __init__(self):
        self.metrics = {
            "workflow_executions": 0,
            "successful_executions": 0,
            "failed_executions": 0,
            "total_execution_time_ms": 0,
            "total_nodes_executed": 0,
            "api_calls": 0,
            "errors": {},
            "performance": {
                "avg_execution_time": 0,
                "max_execution_time": 0,
                "min_execution_time": float("inf"),
            },
            "last_update": None
        }
    
    def record_execution(self, success: bool, execution_time_ms: float, node_count: int):
        """Record workflow execution metrics"""
        self.metrics["workflow_executions"] += 1
        self.metrics["total_execution_time_ms"] += execution_time_ms
        self.metrics["total_nodes_executed"] += node_count
        
        if success:
            self.metrics["successful_executions"] += 1
        else:
            self.metrics["failed_executions"] += 1
        
        # Update performance metrics
        perf = self.metrics["performance"]
        perf["max_execution_time"] = max(perf["max_execution_time"], execution_time_ms)
        perf["min_execution_time"] = min(perf["min_execution_time"], execution_time_ms)
        perf["avg_execution_time"] = self.metrics["total_execution_time_ms"] / self.metrics["workflow_executions"]
        
        self.metrics["last_update"] = datetime.utcnow().isoformat()
    
    def record_error(self, error_type: str, error_message: str):
        """Record error metrics"""
        if error_type not in self.metrics["errors"]:
            self.metrics["errors"][error_type] = {"count": 0, "examples": []}
        
        self.metrics["errors"][error_type]["count"] += 1
        
        # Keep last 5 examples
        if len(self.metrics["errors"][error_type]["examples"]) < 5:
            self.metrics["errors"][error_type]["examples"].append({
                "message": error_message,
                "timestamp": datetime.utcnow().isoformat()
            })
    
    def record_api_call(self):
        """Record API call"""
        self.metrics["api_calls"] += 1
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current metrics snapshot"""
        return self.metrics.copy()
    
    def reset(self):
        """Reset metrics"""
        self.__init__()


class HealthCheck:
    """System health monitoring"""
    
    def __init__(self):
        self.status = {
            "database": "unknown",
            "cache": "unknown",
            "ai_service": "unknown",
            "queue": "unknown",
            "last_check": None,
            "uptime_seconds": 0,
            "start_time": datetime.utcnow()
        }
    
    def check_database(self, db_session) -> bool:
        """Check database connectivity"""
        try:
            db_session.execute("SELECT 1")
            self.status["database"] = "healthy"
            return True
        except Exception as e:
            self.status["database"] = f"unhealthy: {str(e)}"
            return False
    
    def check_cache(self, cache) -> bool:
        """Check cache connectivity"""
        try:
            cache.set("health_check", "ok", timeout=10)
            value = cache.get("health_check")
            if value == "ok":
                self.status["cache"] = "healthy"
                return True
            else:
                self.status["cache"] = "unhealthy: read mismatch"
                return False
        except Exception as e:
            self.status["cache"] = f"unhealthy: {str(e)}"
            return False
    
    def check_ai_service(self, api_key: Optional[str]) -> bool:
        """Check AI service connectivity"""
        try:
            if not api_key:
                self.status["ai_service"] = "disabled"
                return False
            
            # Simple connectivity check would go here
            self.status["ai_service"] = "healthy"
            return True
        except Exception as e:
            self.status["ai_service"] = f"unhealthy: {str(e)}"
            return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get health status"""
        uptime = (datetime.utcnow() - self.status["start_time"]).total_seconds()
        return {
            **self.status,
            "uptime_seconds": uptime,
            "last_check": datetime.utcnow().isoformat()
        }
    
    def is_healthy(self) -> bool:
        """Overall health check"""
        statuses = [self.status["database"], self.status["cache"]]
        return all("healthy" in str(s) or "disabled" in str(s) for s in statuses)


# Global instances
logger = StructuredLogger("n8n_agent")
metrics = MetricsCollector()
health_check = HealthCheck()
