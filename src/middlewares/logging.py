from aiogram import BaseMiddleware
from typing import Callable, Dict, Any, Awaitable
import logging
import time

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseMiddleware):
    async def __call__(self, handler: Callable[[Dict[str, Any]], Awaitable[Any]], event: Any, data: Dict[str, Any]) -> Any:
        start_time = time.time()
        
        # Log incoming event
        user_id = getattr(event, 'from_user', {})
        if hasattr(user_id, 'id'):
            user_id = user_id.id
        else:
            user_id = "unknown"
            
        event_type = type(event).__name__
        logger.info(f"[{user_id}] Processing {event_type}")
        
        try:
            result = await handler(event, data)
            duration = time.time() - start_time
            logger.info(f"[{user_id}] Completed {event_type} in {duration:.2f}s")
            return result
        except Exception as e:
            duration = time.time() - start_time  
            logger.error(f"[{user_id}] Error in {event_type} after {duration:.2f}s: {e}")
            raise
