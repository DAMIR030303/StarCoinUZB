from aiogram import BaseMiddleware
import time
from typing import Dict, Any

class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate: float = 1.0):
        self.rate = rate
        self._user_last_message: Dict[int, float] = {}
    
    async def __call__(self, handler, event, data):
        # Get user ID safely
        user_id = None
        if hasattr(event, 'from_user') and event.from_user:
            user_id = event.from_user.id
        
        if user_id is None:
            # If no user ID, proceed without throttling
            return await handler(event, data)
        
        now = time.time()
        last_message_time = self._user_last_message.get(user_id, 0)
        
        if now - last_message_time < self.rate:
            # User is sending messages too fast, ignore
            return
        
        self._user_last_message[user_id] = now
        return await handler(event, data)
