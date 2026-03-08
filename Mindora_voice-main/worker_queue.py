"""
Job Queue and Worker System
Async task processing for long-running operations
"""

import time
import json
from typing import Any, Callable, Dict, Optional, List
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, asdict
import threading
import queue

from logger import logger
from config import config


class JobStatus(str, Enum):
    """Job status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


@dataclass
class Job:
    """Job definition"""
    job_id: str
    task_name: str
    payload: Dict[str, Any]
    status: str = JobStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    created_at: str = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    execution_time_ms: Optional[float] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)


class JobQueue:
    """In-memory job queue"""
    
    def __init__(self, max_size: int = 1000):
        self.queue = queue.Queue(maxsize=max_size)
        self.jobs: Dict[str, Job] = {}
        self.lock = threading.Lock()
    
    def enqueue(self, job: Job) -> bool:
        """Enqueue job"""
        try:
            self.queue.put(job, timeout=5)
            with self.lock:
                self.jobs[job.job_id] = job
            logger.info(f"Job enqueued: {job.job_id}", job_id=job.job_id)
            return True
        except queue.Full:
            logger.error(f"Job queue full, cannot enqueue {job.job_id}")
            return False
        except Exception as e:
            logger.error(f"Enqueue error: {e}")
            return False
    
    def dequeue(self, timeout: float = 1) -> Optional[Job]:
        """Dequeue job"""
        try:
            job = self.queue.get(timeout=timeout)
            return job
        except queue.Empty:
            return None
    
    def get_job(self, job_id: str) -> Optional[Job]:
        """Get job by ID"""
        with self.lock:
            return self.jobs.get(job_id)
    
    def update_job(self, job: Job) -> None:
        """Update job"""
        with self.lock:
            self.jobs[job.job_id] = job
    
    def get_all_jobs(self) -> List[Job]:
        """Get all jobs"""
        with self.lock:
            return list(self.jobs.values())
    
    def size(self) -> int:
        """Get queue size"""
        return self.queue.qsize()
    
    def clear(self) -> None:
        """Clear queue"""
        while not self.queue.empty():
            try:
                self.queue.get_nowait()
            except queue.Empty:
                break
        
        with self.lock:
            self.jobs.clear()


class TaskRegistry:
    """Registry for task handlers"""
    
    def __init__(self):
        self.tasks: Dict[str, Callable] = {}
    
    def register(self, task_name: str, handler: Callable) -> None:
        """Register task handler"""
        self.tasks[task_name] = handler
        logger.info(f"Task registered: {task_name}")
    
    def get(self, task_name: str) -> Optional[Callable]:
        """Get task handler"""
        return self.tasks.get(task_name)
    
    def execute(self, task_name: str, payload: Dict) -> Any:
        """Execute task"""
        handler = self.get(task_name)
        if not handler:
            raise ValueError(f"Unknown task: {task_name}")
        
        return handler(payload)


class Worker:
    """Worker for processing jobs"""
    
    def __init__(self, worker_id: str, job_queue: JobQueue, task_registry: TaskRegistry):
        self.worker_id = worker_id
        self.job_queue = job_queue
        self.task_registry = task_registry
        self.running = False
        self.thread = None
    
    def start(self) -> None:
        """Start worker"""
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        logger.info(f"Worker started: {self.worker_id}")
    
    def stop(self) -> None:
        """Stop worker"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info(f"Worker stopped: {self.worker_id}")
    
    def _run(self) -> None:
        """Worker loop"""
        while self.running:
            job = self.job_queue.dequeue(timeout=1)
            
            if not job:
                continue
            
            try:
                self._execute_job(job)
            except Exception as e:
                logger.exception(f"Worker error: {e}", exc=e)
    
    def _execute_job(self, job: Job) -> None:
        """Execute single job"""
        start_time = time.time()
        
        try:
            # Update job status
            job.status = JobStatus.RUNNING
            job.started_at = datetime.utcnow().isoformat()
            self.job_queue.update_job(job)
            
            logger.info(f"Job started: {job.job_id}", job_id=job.job_id, task=job.task_name)
            
            # Execute task
            result = self.task_registry.execute(job.task_name, job.payload)
            
            # Job completed
            job.status = JobStatus.COMPLETED
            job.result = result
            job.completed_at = datetime.utcnow().isoformat()
            
            logger.info(f"Job completed: {job.job_id}", job_id=job.job_id)
            
        except Exception as e:
            logger.error(f"Job failed: {job.job_id} - {e}", job_id=job.job_id)
            
            # Check retries
            if job.retry_count < job.max_retries:
                job.retry_count += 1
                job.status = JobStatus.RETRYING
                job.error = str(e)
                
                # Re-enqueue job
                self.job_queue.enqueue(job)
                logger.info(f"Job queued for retry: {job.job_id} (attempt {job.retry_count})")
            else:
                job.status = JobStatus.FAILED
                job.error = str(e)
                job.completed_at = datetime.utcnow().isoformat()
        
        finally:
            execution_time = (time.time() - start_time) * 1000
            job.execution_time_ms = execution_time
            self.job_queue.update_job(job)


class WorkerPool:
    """Pool of workers"""
    
    def __init__(self, num_workers: int, job_queue: JobQueue, task_registry: TaskRegistry):
        self.workers = [
            Worker(f"worker-{i}", job_queue, task_registry)
            for i in range(num_workers)
        ]
    
    def start(self) -> None:
        """Start all workers"""
        for worker in self.workers:
            worker.start()
    
    def stop(self) -> None:
        """Stop all workers"""
        for worker in self.workers:
            worker.stop()
    
    def is_running(self) -> bool:
        """Check if any worker is running"""
        return any(w.running for w in self.workers)


class JobScheduler:
    """Schedule jobs"""
    
    def __init__(self, job_queue: JobQueue):
        self.job_queue = job_queue
        self.scheduled_jobs: Dict[str, Dict] = {}
    
    def schedule(self, job_id: str, job: Job, delay_seconds: int = 0) -> bool:
        """Schedule job to run after delay"""
        try:
            if delay_seconds <= 0:
                return self.job_queue.enqueue(job)
            
            # Schedule for later
            run_at = datetime.utcnow() + timedelta(seconds=delay_seconds)
            self.scheduled_jobs[job_id] = {
                "job": job,
                "run_at": run_at
            }
            
            logger.info(f"Job scheduled: {job_id} to run at {run_at.isoformat()}")
            return True
            
        except Exception as e:
            logger.error(f"Schedule error: {e}")
            return False
    
    def process_scheduled(self) -> None:
        """Process jobs ready to run"""
        now = datetime.utcnow()
        ready_jobs = []
        
        for job_id, scheduled in list(self.scheduled_jobs.items()):
            if scheduled["run_at"] <= now:
                ready_jobs.append(job_id)
        
        for job_id in ready_jobs:
            scheduled = self.scheduled_jobs.pop(job_id)
            self.job_queue.enqueue(scheduled["job"])
            logger.info(f"Scheduled job enqueued: {job_id}")\n\n\n# Task definitions for workflows\nclass WorkflowTasks:\n    \"\"\"Pre-defined workflow tasks\"\"\"\n    \n    @staticmethod\n    def execute_workflow(payload: Dict) -> Dict:\n        \"\"\"Execute workflow\"\"\"\n        workflow_id = payload.get(\"workflow_id\")\n        execution_data = payload.get(\"data\", {})\n        \n        logger.info(f\"Executing workflow {workflow_id}\", workflow_id=workflow_id)\n        \n        # TODO: Implement actual workflow execution\n        return {\n            \"workflow_id\": workflow_id,\n            \"status\": \"completed\",\n            \"result\": {}\n        }\n    \n    @staticmethod\n    def send_webhook(payload: Dict) -> Dict:\n        \"\"\"Send webhook\"\"\"\n        webhook_url = payload.get(\"url\")\n        data = payload.get(\"data\", {})\n        \n        logger.info(f\"Sending webhook to {webhook_url}\")\n        \n        # TODO: Implement webhook sending\n        return {\"status\": \"sent\"}\n    \n    @staticmethod\n    def process_batch(payload: Dict) -> Dict:\n        \"\"\"Process batch data\"\"\"\n        items = payload.get(\"items\", [])\n        batch_size = payload.get(\"batch_size\", 10)\n        \n        logger.info(f\"Processing {len(items)} items in batches of {batch_size}\")\n        \n        # TODO: Implement batch processing\n        return {\n            \"total_items\": len(items),\n            \"batches\": len(items) // batch_size + (1 if len(items) % batch_size else 0)\n        }\n\n\n# Global instances\njob_queue = JobQueue()\ntask_registry = TaskRegistry()\nworker_pool = None\njob_scheduler = JobScheduler(job_queue)\n\n# Register default tasks\ntask_registry.register(\"execute_workflow\", WorkflowTasks.execute_workflow)\ntask_registry.register(\"send_webhook\", WorkflowTasks.send_webhook)\ntask_registry.register(\"process_batch\", WorkflowTasks.process_batch)\n\n\ndef init_workers(num_workers: int = 4):\n    \"\"\"Initialize worker pool\"\"\"\n    global worker_pool\n    worker_pool = WorkerPool(num_workers, job_queue, task_registry)\n    worker_pool.start()\n    logger.info(f\"Worker pool initialized with {num_workers} workers\")\n\n\ndef shutdown_workers():\n    \"\"\"Shutdown worker pool\"\"\"\n    global worker_pool\n    if worker_pool:\n        worker_pool.stop()\n        logger.info(\"Worker pool shutdown\")\n