"""
Utility Functions and Helpers
Common utilities for the n8n agent
"""

import re
import json
import time
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import mimetypes
import os

from config import config
from logger import logger


class DataValidator:
    """Validate and sanitize data"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email address"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL"""
        pattern = r'^https?://[^\s/$.?#].[^\s]*$'
        return re.match(pattern, url) is not None
    
    @staticmethod
    def validate_json(data: str) -> Tuple[bool, Optional[Dict]]:
        """Validate JSON string"""
        try:
            parsed = json.loads(data)
            return True, parsed
        except json.JSONDecodeError as e:
            logger.error(f"JSON validation error: {e}")
            return False, None
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Validate phone number"""
        pattern = r'^[\d\s\-\+\(\)]{10,}$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_cron_expression(cron: str) -> bool:
        """Validate cron expression format"""
        parts = cron.split()
        # Should have 5 parts: minute hour day month day-of-week
        return len(parts) == 5
    
    @staticmethod
    def sanitize_string(text: str, max_length: Optional[int] = None) -> str:
        """Sanitize string input"""
        # Remove null bytes and control characters
        text = text.replace('\x00', '')
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\t')
        
        if max_length:
            text = text[:max_length]
        
        return text.strip()
    
    @staticmethod
    def validate_file(filename: str, allowed_extensions: Optional[set] = None) -> bool:
        """Validate file"""
        allowed = allowed_extensions or config.ALLOWED_EXTENSIONS
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed


class HTTPHelper:
    """HTTP utilities with retry logic"""
    
    @staticmethod
    def create_session_with_retries(max_retries: int = 3, backoff_factor: float = 0.3) -> requests.Session:
        """Create requests session with automatic retries"""
        session = requests.Session()
        
        retry = Retry(
            total=max_retries,
            read=max_retries,
            connect=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry)
        session.mount('http://', adapter)
        session.mount('https://', adapter)
        
        return session
    
    @staticmethod
    def make_request(
        method: str,
        url: str,
        **kwargs
    ) -> Tuple[bool, Any, Optional[str]]:
        """Make HTTP request with error handling"""
        try:
            session = HTTPHelper.create_session_with_retries()
            
            kwargs.setdefault('timeout', config.WEBHOOK_TIMEOUT)
            kwargs.setdefault('verify', config.WEBHOOK_VERIFY_SSL)
            
            response = session.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Try to parse as JSON
            try:
                data = response.json()
            except:
                data = response.text
            
            return True, data, None
            
        except requests.exceptions.Timeout:
            error = f"Request timeout after {config.WEBHOOK_TIMEOUT}s"
            logger.error(error)
            return False, None, error
        except requests.exceptions.RequestException as e:
            error = f"Request error: {str(e)}"
            logger.error(error)
            return False, None, error
        except Exception as e:
            error = f"Unexpected error: {str(e)}"
            logger.error(error)
            return False, None, error


class FileHandler:
    """File operations"""
    
    @staticmethod
    def save_file(file_obj, filename: str, folder: str = "uploads") -> Tuple[bool, str, Optional[str]]:
        """Save uploaded file"""
        try:
            # Create folder if not exists
            os.makedirs(folder, exist_ok=True)
            
            # Sanitize filename
            filename = os.path.basename(filename)
            
            # Check file size
            file_obj.seek(0, os.SEEK_END)
            file_size = file_obj.tell()
            file_obj.seek(0)
            
            if file_size > config.MAX_FILE_SIZE:
                return False, "", f"File size exceeds limit ({config.MAX_FILE_SIZE} bytes)"
            
            # Check extension
            if not DataValidator.validate_file(filename):
                return False, "", "File type not allowed"
            
            filepath = os.path.join(folder, filename)
            file_obj.save(filepath)
            
            logger.info(f"File saved: {filepath}")
            return True, filepath, None
            
        except Exception as e:
            error = f"File save error: {str(e)}"
            logger.error(error)
            return False, "", error
    
    @staticmethod
    def read_file(filepath: str, mode: str = "text") -> Tuple[bool, Any, Optional[str]]:
        """Read file"""
        try:
            if mode == "json":
                with open(filepath, 'r') as f:
                    data = json.load(f)
            else:
                with open(filepath, 'r') as f:
                    data = f.read()
            
            return True, data, None
            
        except Exception as e:
            error = f"File read error: {str(e)}"
            logger.error(error)
            return False, None, error
    
    @staticmethod
    def delete_file(filepath: str) -> Tuple[bool, Optional[str]]:
        """Delete file"""
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"File deleted: {filepath}")
            return True, None
        except Exception as e:
            error = f"File delete error: {str(e)}"
            logger.error(error)
            return False, error


class DateTimeHelper:
    """DateTime utilities"""
    
    @staticmethod
    def from_iso_string(iso_string: str) -> Optional[datetime]:
        """Parse ISO format datetime"""
        try:
            return datetime.fromisoformat(iso_string.replace('Z', '+00:00'))
        except:
            return None
    
    @staticmethod
    def to_iso_string(dt: datetime) -> str:
        """Convert datetime to ISO format"""
        return dt.isoformat()
    
    @staticmethod
    def get_timestamp() -> float:
        """Get current Unix timestamp"""
        return time.time()
    
    @staticmethod
    def convert_seconds_to_readable(seconds: int) -> str:
        """Convert seconds to readable format"""
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        
        parts = []
        if hours:
            parts.append(f"{hours}h")
        if minutes:
            parts.append(f"{minutes}m")
        if seconds:
            parts.append(f"{seconds}s")
        
        return " ".join(parts) or "0s"


class DataTransformer:
    """Data transformation utilities"""
    
    @staticmethod
    def flatten_json(data: Dict, parent_key: str = '', sep: str = '.') -> Dict:
        """Flatten nested JSON"""
        items = []
        for k, v in data.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(DataTransformer.flatten_json(v, new_key, sep).items())
            elif isinstance(v, list):
                items.append((new_key, v))
            else:
                items.append((new_key, v))
        return dict(items)
    
    @staticmethod
    def unflatten_json(data: Dict, sep: str = '.') -> Dict:
        """Unflatten JSON"""
        result = {}
        for key, value in data.items():
            parts = key.split(sep)
            d = result
            for part in parts[:-1]:
                if part not in d:
                    d[part] = {}
                d = d[part]
            d[parts[-1]] = value
        return result
    
    @staticmethod
    def merge_dicts(*dicts: Dict) -> Dict:
        """Deep merge multiple dictionaries"""
        result = {}
        for d in dicts:
            for key, value in d.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = DataTransformer.merge_dicts(result[key], value)
                else:
                    result[key] = value
        return result
    
    @staticmethod
    def filter_dict(data: Dict, keys: List[str]) -> Dict:
        """Filter dictionary by keys"""
        return {k: v for k, v in data.items() if k in keys}
    
    @staticmethod
    def map_values(data: Dict, mapping: Dict[str, str]) -> Dict:
        """Map dictionary values using mapping"""
        result = {}
        for key, value in data.items():
            new_key = mapping.get(key, key)
            result[new_key] = value
        return result


class RetryHelper:
    """Retry logic utilities"""
    
    @staticmethod
    def retry_with_backoff(
        func: callable,
        max_attempts: int = 3,
        backoff_factor: float = 2.0,
        max_wait: int = 60
    ) -> Any:
        """Retry function with exponential backoff"""
        attempt = 0
        wait_time = 1
        
        while attempt < max_attempts:
            try:
                return func()
            except Exception as e:
                attempt += 1
                if attempt >= max_attempts:
                    raise
                
                wait_time = min(wait_time * backoff_factor, max_wait)
                logger.warning(f"Attempt {attempt} failed, retrying in {wait_time}s: {e}")
                time.sleep(wait_time)


class QueryBuilder:
    """SQL query builder utilities"""
    
    @staticmethod
    def build_where_clause(conditions: Dict) -> Tuple[str, List]:
        """Build WHERE clause from conditions"""
        clauses = []
        params = []
        
        for key, value in conditions.items():
            if isinstance(value, dict):
                # Handle operators like {'>': 10}
                for op, val in value.items():
                    clauses.append(f"{key} {op} ?")
                    params.append(val)
            else:
                clauses.append(f"{key} = ?")
                params.append(value)
        
        where_clause = " AND ".join(clauses) if clauses else "1=1"
        return where_clause, params
    
    @staticmethod
    def build_set_clause(data: Dict) -> Tuple[str, List]:
        """Build SET clause from dictionary"""
        clauses = [f"{key} = ?" for key in data.keys()]
        params = list(data.values())
        
        set_clause = ", ".join(clauses)
        return set_clause, params


class RateLimitHelper:
    """Rate limiting utilities"""
    
    def __init__(self):
        self.requests = {}
    
    def is_rate_limited(self, key: str) -> bool:
        """Check if request is rate limited"""
        if key not in self.requests:
            self.requests[key] = []
        
        now = time.time()
        # Remove old requests outside the period
        self.requests[key] = [t for t in self.requests[key] if now - t < config.RATE_LIMIT_PERIOD]
        
        if len(self.requests[key]) >= config.RATE_LIMIT_REQUESTS:
            return True
        
        self.requests[key].append(now)
        return False
    
    def reset(self, key: str):
        """Reset rate limit for key"""
        self.requests.pop(key, None)


# Global instances
rate_limit_helper = RateLimitHelper()
