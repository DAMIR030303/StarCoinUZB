from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    bot_token: str = os.getenv("BOT_TOKEN","")
    webhook_url: str = os.getenv("WEBHOOK_URL","")
    supabase_url: str = os.getenv("SUPABASE_URL","")
    supabase_anon_key: str = os.getenv("SUPABASE_ANON_KEY","")
    supabase_service_role_key: str = os.getenv("SUPABASE_SERVICE_ROLE_KEY","")
    payme_merchant_id: str = os.getenv("PAYME_MERCHANT_ID","")
    payme_secret_key: str = os.getenv("PAYME_SECRET_KEY","")
    click_merchant_id: str = os.getenv("CLICK_MERCHANT_ID","")
    click_secret_key: str = os.getenv("CLICK_SECRET_KEY","")
    provider_api_url: str = os.getenv("PROVIDER_API_URL","")
    provider_api_key: str = os.getenv("PROVIDER_API_KEY","")
    spread_default_pct: float = float(os.getenv("SPREAD_DEFAULT_PCT","0.12"))
    order_min_stars: float = float(os.getenv("ORDER_MIN_STARS","5"))
    order_max_stars: float = float(os.getenv("ORDER_MAX_STARS","10000"))
    admin_ids: list[int] = [int(x) for x in os.getenv("ADMIN_IDS","").split(",") if x.strip().isdigit()]
    sentry_dsn: str = os.getenv("SENTRY_DSN","")

settings = Settings()
