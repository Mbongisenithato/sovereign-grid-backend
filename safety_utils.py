import functools
import sys

def circuit_breaker(max_intensity=80):
    """
    Decorator to enforce safety limits on tools.
    If intensity exceeds max_intensity, it blocks execution.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Inspect 'intensity' argument if provided
            intensity = kwargs.get('intensity') or (args[1] if len(args) > 1 else 0)
            
            if intensity > max_intensity:
                return (f"CRITICAL: Safety limit exceeded ({intensity}% > {max_intensity}%). "
                        "Circuit breaker triggered. Operation aborted.")
            
            return func(*args, **kwargs)
        return wrapper
    return decorator