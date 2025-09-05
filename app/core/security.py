"""
Simple security utilities for the application
"""
import secrets
import logging
from typing import Dict
from fastapi import Request

logger = logging.getLogger(__name__)


class SecurityUtils:
    """Basic security utility functions"""
    
    @staticmethod
    def generate_secure_token(length: int = 32) -> str:
        """Generate a cryptographically secure random token"""
        return secrets.token_urlsafe(length)


class RateLimiter:
    """Simple in-memory rate limiter"""
    
    def __init__(self):
        self.requests = {}
    
    def is_allowed(self, identifier: str, limit: int, window: int) -> bool:
        """Check if request is allowed based on rate limit"""
        import time
        now = time.time()
        window_start = now - window
        
        # Clean old entries
        if identifier in self.requests:
            self.requests[identifier] = [
                req_time for req_time in self.requests[identifier]
                if req_time > window_start
            ]
        else:
            self.requests[identifier] = []
        
        # Check if under limit
        if len(self.requests[identifier]) < limit:
            self.requests[identifier].append(now)
            return True
        
        return False


class SecurityHeaders:
    """Basic security headers"""
    
    @staticmethod
    def get_security_headers() -> Dict[str, str]:
        """Get basic security headers"""
        return {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block"
        }


class SecurityAudit:
    """Basic security audit logging"""
    
    @staticmethod
    def log_security_event(event_type: str, details: Dict, request: Request = None):
        """Log security-related events"""
        log_data = {
            "event_type": event_type,
            "details": details
        }
        
        if request:
            log_data.update({
                "client_ip": request.client.host if request.client else "unknown",
                "path": request.url.path,
                "method": request.method
            })
        
        logger.warning("Security event: %s", log_data)
    
    @staticmethod
    def log_failed_login(email: str, request: Request = None):
        """Log failed login attempt"""
        SecurityAudit.log_security_event(
            "failed_login",
            {"email": email},
            request
        )
    
    @staticmethod
    def log_suspicious_activity(activity: str, details: Dict, request: Request = None):
        """Log suspicious activity"""
        SecurityAudit.log_security_event(
            "suspicious_activity",
            {"activity": activity, **details},
            request
        )


# Global rate limiter instance
rate_limiter = RateLimiter()