import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import Update
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from .config import settings
from .handlers import user_menu, admin
from .middlewares.logging import LoggingMiddleware
from .middlewares.throttling import ThrottlingMiddleware

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="StarCoinUZB_bot")
bot = Bot(token=settings.bot_token)
dp = Dispatcher()

# Include routers
dp.include_router(user_menu.router)
dp.include_router(admin.router)

# Add middlewares
dp.message.outer_middleware(LoggingMiddleware())
dp.message.middleware(ThrottlingMiddleware(rate=0.5))
dp.callback_query.outer_middleware(LoggingMiddleware())
dp.callback_query.middleware(ThrottlingMiddleware(rate=0.5))

@app.get("/healthz")
async def healthz():
    """Health check endpoint"""
    return {"ok": True, "status": "running"}

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    """Telegram webhook endpoint"""
    try:
        data = await request.json()
        update = Update.model_validate(data)
        await dp.feed_update(bot, update)
        return JSONResponse({"ok": True})
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(status_code=400, detail="Invalid webhook data")

@app.on_event("startup")
async def on_startup():
    """Set webhook on startup"""
    if settings.webhook_url:
        await bot.set_webhook(settings.webhook_url)
        logger.info(f"Webhook set to: {settings.webhook_url}")
    else:
        logger.warning("WEBHOOK_URL not set, webhook not configured")

@app.on_event("shutdown") 
async def on_shutdown():
    """Cleanup on shutdown"""
    await bot.session.close()

# For local dev: polling (optional)
if __name__ == "__main__":
    async def main():
        await dp.start_polling(bot)
    asyncio.run(main())
