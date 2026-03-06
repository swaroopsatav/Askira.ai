"""
Logging utilities for the Askira project.

This module provides standardized logging functions and decorators to ensure
consistent logging across the application.
"""
import logging
import functools
import traceback
import time
import uuid
from django.conf import settings

# Set up logger
logger = logging.getLogger(__name__)

def get_request_id(request=None):
    """
    Get a unique request ID from the request object or generate a new one.
    
    Args:
        request: Django request object (optional)
        
    Returns:
        str: Request ID
    """
    if request and hasattr(request, 'META') and 'HTTP_X_REQUEST_ID' in request.META:
        return request.META['HTTP_X_REQUEST_ID']
    return str(uuid.uuid4())

def log_exception(exc, context=None, level=logging.ERROR):
    """
    Log an exception with standardized formatting.
    
    Args:
        exc: The exception to log
        context: Optional context dictionary
        level: Logging level (default: ERROR)
    """
    request_id = None
    if context and 'request' in context:
        request_id = get_request_id(context['request'])
    else:
        request_id = str(uuid.uuid4())
        
    exc_type = type(exc).__name__
    exc_msg = str(exc)
    
    log_data = {
        'request_id': request_id,
        'exception_type': exc_type,
        'exception_message': exc_msg,
    }
    
    if context:
        log_data['context'] = context
        
    # Format the log message
    message = f"Exception occurred - Request ID: {request_id}\n"
    message += f"Type: {exc_type}\n"
    message += f"Message: {exc_msg}\n"
    
    if settings.DEBUG or level >= logging.ERROR:
        message += f"Traceback:\n{traceback.format_exc()}"
        
    logger.log(level, message, extra=log_data)
    
def log_function_call(func=None, log_args=False, log_result=False, level=logging.DEBUG):
    """
    Decorator to log function calls, execution time, and optionally arguments and results.
    
    Args:
        func: The function to decorate
        log_args: Whether to log function arguments
        log_result: Whether to log function result
        level: Logging level
        
    Returns:
        The decorated function
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            func_name = f"{func.__module__}.{func.__name__}"
            request_id = None
            
            # Try to get request_id from args or kwargs
            for arg in args:
                if hasattr(arg, 'META') and 'HTTP_X_REQUEST_ID' in arg.META:
                    request_id = arg.META['HTTP_X_REQUEST_ID']
                    break
                    
            if not request_id:
                for _, value in kwargs.items():
                    if hasattr(value, 'META') and 'HTTP_X_REQUEST_ID' in value.META:
                        request_id = value.META['HTTP_X_REQUEST_ID']
                        break
                        
            if not request_id:
                request_id = str(uuid.uuid4())
                
            # Log function call
            log_data = {
                'request_id': request_id,
                'function': func_name,
            }
            
            log_message = f"Calling {func_name} - Request ID: {request_id}"
            
            # Log arguments if requested
            if log_args:
                # Filter out sensitive information
                safe_args = []
                for arg in args:
                    if hasattr(arg, 'META'):  # Don't log request objects
                        safe_args.append("<Request>")
                    elif isinstance(arg, (str, int, float, bool, list, tuple, dict)):
                        safe_args.append(arg)
                    else:
                        safe_args.append(f"<{type(arg).__name__}>")
                        
                safe_kwargs = {}
                for key, value in kwargs.items():
                    if key.lower() in ['password', 'token', 'key', 'secret', 'credential']:
                        safe_kwargs[key] = "********"
                    elif hasattr(value, 'META'):  # Don't log request objects
                        safe_kwargs[key] = "<Request>"
                    elif isinstance(value, (str, int, float, bool, list, tuple, dict)):
                        safe_kwargs[key] = value
                    else:
                        safe_kwargs[key] = f"<{type(value).__name__}>"
                        
                log_data['args'] = safe_args
                log_data['kwargs'] = safe_kwargs
                log_message += f"\nArgs: {safe_args}\nKwargs: {safe_kwargs}"
                
            logger.log(level, log_message, extra=log_data)
            
            # Call the function and time it
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                # Log result if requested
                if log_result:
                    if isinstance(result, (str, int, float, bool)):
                        log_data['result'] = result
                        logger.log(level, f"{func_name} returned: {result} in {execution_time:.4f}s", extra=log_data)
                    else:
                        logger.log(level, f"{func_name} returned: <{type(result).__name__}> in {execution_time:.4f}s", extra=log_data)
                else:
                    logger.log(level, f"{func_name} completed in {execution_time:.4f}s", extra=log_data)
                    
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                log_data['execution_time'] = execution_time
                log_data['exception_type'] = type(e).__name__
                log_data['exception_message'] = str(e)
                
                logger.error(
                    f"{func_name} raised {type(e).__name__}: {str(e)} after {execution_time:.4f}s\n"
                    f"Traceback:\n{traceback.format_exc()}",
                    extra=log_data
                )
                raise
                
        return wrapper
        
    if func is None:
        return decorator
    return decorator(func)