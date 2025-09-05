"""
Simple request logging middleware for FastAPI
"""
import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logging_config import request_logger

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Simple middleware to log HTTP requests and responses"""
    
    async def dispatch(self, request: Request, call_next):
        # Get request details
        method = request.method
        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"
        
        # Get user ID from token if available
        user_id = None
        auth_header = request.headers.get("authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                from app.core.auth import verify_token
                token = auth_header.split(" ")[1]
                email = verify_token(token)
                if email:
                    user_id = email
            except Exception:
                pass  # Ignore token parsing errors in middleware
        
        # Start timing
        start_time = time.time()
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate response time
            response_time = time.time() - start_time
            
            # Log successful request
            request_logger.log_request(
                method=method,
                path=path,
                status_code=response.status_code,
                response_time=response_time,
                user_id=user_id
            )
            
            return response
            
        except Exception as e:
            # Calculate response time for errors
            response_time = time.time() - start_time
            
            # Log request error
            request_logger.log_error(
                method=method,
                path=path,
                error=str(e),
                user_id=user_id
            )
            
            raise