"""
Simple security middleware for FastAPI
"""
import time
import logging
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.security import SecurityHeaders, SecurityAudit, rate_limiter

logger = logging.getLogger(__name__)


class SecurityMiddleware(BaseHTTPMiddleware):
    """Simple security middleware for adding security headers and rate limiting"""
    
    def __init__(self, app, rate_limit_per_minute: int = 60):
        super().__init__(app)
        self.rate_limit_per_minute = rate_limit_per_minute
    
    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = self._get_client_ip(request)
        
        # Basic rate limiting
        if not self._check_rate_limit(client_ip, request):
            SecurityAudit.log_suspicious_activity(
                "rate_limit_exceeded",
                {"client_ip": client_ip, "path": request.url.path},
                request
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded"
            )
        
        # Process request
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Add security headers
        self._add_security_headers(response)
        
        # Log slow requests
        if process_time > 5.0:
            logger.warning(
                f"Slow request: {request.method} {request.url.path} "
                f"took {process_time:.3f}s from {client_ip}"
            )
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded headers (for reverse proxy setups)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fallback to direct client IP
        return request.client.host if request.client else "unknown"
    
    def _check_rate_limit(self, client_ip: str, request: Request) -> bool:
        """Check rate limit for client"""
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/health/detailed", "/"]:
            return True
        
        # Different limits for different endpoints
        if request.url.path.startswith("/api/v1/auth/"):
            limit = 10  # 10 requests per minute for auth endpoints
        elif request.url.path.startswith("/api/v1/calories/"):
            limit = 30  # 30 requests per minute for calorie endpoints
        else:
            limit = self.rate_limit_per_minute
        
        return rate_limiter.is_allowed(client_ip, limit, 60)  # 60 second window
    
    def _add_security_headers(self, response: Response):
        """Add security headers to response"""
        security_headers = SecurityHeaders.get_security_headers()
        for header, value in security_headers.items():
            response.headers[header] = value