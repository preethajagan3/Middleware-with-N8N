"""
API Extensions and Industrial Features
Complete RESTful API for workflow management
"""

from flask import Blueprint, request, jsonify
from typing import Dict, Any, Optional
from datetime import datetime
from functools import wraps

from database import SessionLocal, WorkflowExecution, Webhook, ScheduledJob, AuditLog, Workflow
from auth import AuthDecorators, token_manager, api_key_validator
from cache import cache_manager
from logger import logger, metrics, health_check
from utils import DataValidator, HTTPHelper, RateLimitHelper

# Create blueprints
v1_api = Blueprint("v1_api", __name__, url_prefix="/api/v1")
webhooks_bp = Blueprint("webhooks", __name__, url_prefix="/webhooks")
admin_bp = Blueprint("admin", __name__, url_prefix="/api/v1/admin")
health_bp = Blueprint("health", __name__, url_prefix="/health")


# ============== Authentication Endpoints ==============

@v1_api.route("/auth/login", methods=["POST"])
def login():
    """User login"""
    try:
        data = request.get_json()
        username = data.get("username")
        password = data.get("password")
        
        if not username or not password:
            return jsonify({"error": "Username and password required"}), 400
        
        # TODO: Validate against database
        # For demo: simple validation
        if username == "admin" and password == "admin":
            access_token = token_manager.create_access_token({"user_id": 1, "username": username})
            refresh_token = token_manager.create_refresh_token({"user_id": 1})
            
            return jsonify({
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer"
            })
        
        return jsonify({"error": "Invalid credentials"}), 401
        
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@v1_api.route("/auth/refresh", methods=["POST"])
def refresh_token():
    """Refresh access token"""
    try:
        data = request.get_json()
        refresh_token = data.get("refresh_token")
        
        if not refresh_token:
            return jsonify({"error": "Refresh token required"}), 400
        
        payload = token_manager.verify_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            return jsonify({"error": "Invalid refresh token"}), 401
        
        new_access_token = token_manager.create_access_token({"user_id": payload["user_id"]})
        
        return jsonify({"access_token": new_access_token})
        
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ============== Workflow Management ==============

@v1_api.route("/workflows", methods=["GET"])
@AuthDecorators.token_required
def list_workflows():
    """List all workflows"""
    try:
        db = SessionLocal()
        workflows = db.query(Workflow).filter(Workflow.owner_id == request.user_id).all()
        
        result = [{
            "id": w.id,
            "name": w.name,
            "description": w.description,
            "is_active": w.is_active,
            "version": w.version,
            "created_at": w.created_at.isoformat(),
            "updated_at": w.updated_at.isoformat()
        } for w in workflows]
        
        metrics.record_api_call()
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"List workflows error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@v1_api.route("/workflows", methods=["POST"])
@AuthDecorators.token_required
def create_workflow():
    """Create new workflow"""
    try:
        data = request.get_json()
        db = SessionLocal()
        
        workflow = Workflow(
            owner_id=request.user_id,
            name=data.get("name"),
            description=data.get("description"),
            nodes=data.get("nodes", []),
            edges=data.get("edges", []),
            trigger_type=data.get("trigger_type", "manual")
        )
        
        db.add(workflow)
        db.commit()
        
        logger.info(f"Workflow created: {workflow.id}", workflow_id=workflow.id)
        metrics.record_api_call()
        
        return jsonify({
            "id": workflow.id,
            "status": "created"
        }), 201
        
    except Exception as e:
        logger.error(f"Create workflow error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@v1_api.route("/workflows/<int:workflow_id>", methods=["GET"])
@AuthDecorators.token_required
def get_workflow(workflow_id: int):
    """Get workflow details"""
    try:
        db = SessionLocal()
        workflow = db.query(Workflow).filter(
            Workflow.id == workflow_id,
            Workflow.owner_id == request.user_id
        ).first()
        
        if not workflow:
            return jsonify({"error": "Workflow not found"}), 404
        
        # Cache the workflow
        cache_manager.set(f"workflow:{workflow_id}", workflow, timeout=300)
        
        return jsonify({
            "id": workflow.id,
            "name": workflow.name,
            "description": workflow.description,
            "nodes": workflow.nodes,
            "edges": workflow.edges,
            "version": workflow.version,
            "is_active": workflow.is_active,
            "created_at": workflow.created_at.isoformat(),
            "updated_at": workflow.updated_at.isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get workflow error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@v1_api.route("/workflows/<int:workflow_id>/execute", methods=["POST"])
@AuthDecorators.token_required
def execute_workflow(workflow_id: int):
    """Execute workflow"""
    try:
        data = request.get_json() or {}
        db = SessionLocal()
        
        workflow = db.query(Workflow).filter(
            Workflow.id == workflow_id,
            Workflow.owner_id == request.user_id
        ).first()
        
        if not workflow:
            return jsonify({"error": "Workflow not found"}), 404
        
        # Create execution record
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            execution_id=f"exec_{workflow_id}_{int(datetime.utcnow().timestamp())}",
            status="running",
            input_data=data,
            started_at=datetime.utcnow()
        )
        
        db.add(execution)
        db.commit()
        
        logger.info(f"Workflow execution started", execution_id=execution.execution_id, workflow_id=workflow_id)
        metrics.record_api_call()
        
        return jsonify({
            "execution_id": execution.execution_id,
            "status": "queued"
        }), 202
        
    except Exception as e:
        logger.error(f"Execute workflow error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@v1_api.route("/workflows/<int:workflow_id>/versions", methods=["GET"])
@AuthDecorators.token_required
def get_workflow_versions(workflow_id: int):
    """Get workflow version history"""
    try:
        db = SessionLocal()
        workflow = db.query(Workflow).filter(
            Workflow.id == workflow_id,
            Workflow.owner_id == request.user_id
        ).first()
        
        if not workflow:
            return jsonify({"error": "Workflow not found"}), 404
        
        versions = db.query(WorkflowVersion).filter(
            WorkflowVersion.workflow_id == workflow_id
        ).order_by(WorkflowVersion.version_number.desc()).all()
        
        return jsonify([{
            "version": v.version_number,
            "created_at": v.created_at.isoformat(),
            "created_by": v.created_by,
            "changelog": v.changelog
        } for v in versions])
        
    except Exception as e:
        logger.error(f"Get versions error: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ============== Execution History ==============

@v1_api.route("/executions/<execution_id>", methods=["GET"])
@AuthDecorators.token_required
def get_execution(execution_id: str):
    """Get execution details"""
    try:
        db = SessionLocal()
        execution = db.query(WorkflowExecution).filter(
            WorkflowExecution.execution_id == execution_id
        ).first()
        
        if not execution:
            return jsonify({"error": "Execution not found"}), 404
        
        # Check permission
        if execution.workflow.owner_id != request.user_id:
            return jsonify({"error": "Access denied"}), 403
        
        return jsonify({
            "execution_id": execution.execution_id,
            "workflow_id": execution.workflow_id,
            "status": execution.status,
            "input_data": execution.input_data,
            "output_data": execution.output_data,
            "error_message": execution.error_message,
            "execution_time_ms": execution.execution_time_ms,
            "started_at": execution.started_at.isoformat() if execution.started_at else None,
            "completed_at": execution.completed_at.isoformat() if execution.completed_at else None
        })
        
    except Exception as e:
        logger.error(f"Get execution error: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ============== Webhook Management ==============

@v1_api.route("/workflows/<int:workflow_id>/webhooks", methods=["POST"])
@AuthDecorators.token_required
def create_webhook(workflow_id: int):
    """Create webhook for workflow"""
    try:
        db = SessionLocal()
        workflow = db.query(Workflow).filter(
            Workflow.id == workflow_id,
            Workflow.owner_id == request.user_id
        ).first()
        
        if not workflow:
            return jsonify({"error": "Workflow not found"}), 404
        
        webhook_id = api_key_validator.generate_webhook_token()
        webhook_url = f"{request.host_url}webhooks/{webhook_id}"
        
        webhook = Webhook(
            workflow_id=workflow_id,
            webhook_id=webhook_id,
            url=webhook_url
        )
        
        db.add(webhook)
        db.commit()
        
        logger.info(f"Webhook created", webhook_id=webhook_id, workflow_id=workflow_id)
        
        return jsonify({
            "webhook_id": webhook_id,
            "url": webhook_url
        }), 201
        
    except Exception as e:
        logger.error(f"Create webhook error: {e}")
        return jsonify({"error": "Internal server error"}), 500


# ============== Health Check ==============

@health_bp.route("/status", methods=["GET"])
def health_status():
    """Health check endpoint"""
    return jsonify(health_check.get_status()), 200 if health_check.is_healthy() else 503


@health_bp.route("/metrics", methods=["GET"])
def get_metrics():
    """Get application metrics"""
    return jsonify(metrics.get_metrics())


@health_bp.route("/live", methods=["GET"])
def liveness():
    """Kubernetes liveness probe"""
    return jsonify({"status": "live"}), 200


@health_bp.route("/ready", methods=["GET"])
def readiness():
    """Kubernetes readiness probe"""
    if health_check.is_healthy():
        return jsonify({"status": "ready"}), 200
    else:
        return jsonify({"status": "not ready"}), 503


# ============== Admin Endpoints ==============

@admin_bp.route("/workflows", methods=["GET"])
@AuthDecorators.token_required
@AuthDecorators.admin_required
def admin_list_all_workflows():
    """List all workflows (admin only)"""
    try:
        db = SessionLocal()
        workflows = db.query(Workflow).all()
        
        return jsonify([{
            "id": w.id,
            "owner_id": w.owner_id,
            "name": w.name,
            "executions": len(w.executions),
            "created_at": w.created_at.isoformat()
        } for w in workflows])
        
    except Exception as e:
        logger.error(f"Admin list workflows error: {e}")
        return jsonify({"error": "Internal server error"}), 500


@admin_bp.route("/audit-logs", methods=["GET"])
@AuthDecorators.token_required
@AuthDecorators.admin_required
def get_audit_logs():
    """Get audit logs (admin only)"""
    try:
        db = SessionLocal()
        limit = request.args.get("limit", 100, type=int)
        
        logs = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
        
        return jsonify([{
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action,
            "resource_type": log.resource_type,
            "status": log.status,
            "created_at": log.created_at.isoformat()
        } for log in logs])
        
    except Exception as e:
        logger.error(f"Get audit logs error: {e}")
        return jsonify({"error": "Internal server error"}), 500


def register_api_blueprints(app):
    """Register all blueprints"""
    app.register_blueprint(v1_api)
    app.register_blueprint(webhooks_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(health_bp)
