import httpx
import hashlib
import hmac
import time
from decimal import Decimal
from ..config import settings
from ..db.supabase_client import get_supabase

class PayMeService:
    def __init__(self):
        self.merchant_id = settings.payme_merchant_id
        self.secret_key = settings.payme_secret_key
        
    def generate_signature(self, data: str) -> str:
        return hmac.new(
            self.secret_key.encode(),
            data.encode(),
            hashlib.sha256
        ).hexdigest()
    
    async def create_payment(self, amount: int, order_id: str) -> dict:
        # Create PayMe payment link
        url = f"https://checkout.paycom.uz/{self.merchant_id}"
        params = {
            "amount": amount * 100,  # PayMe expects amount in tiyin
            "account[order_id]": order_id
        }
        return {"payment_url": url, "params": params}

class ClickService:
    def __init__(self):
        self.merchant_id = settings.click_merchant_id
        self.secret_key = settings.click_secret_key
    
    async def create_payment(self, amount: int, order_id: str) -> dict:
        # Create Click payment link
        url = "https://my.click.uz/services/pay"
        params = {
            "service_id": self.merchant_id,
            "merchant_id": self.merchant_id,
            "amount": amount,
            "transaction_param": order_id
        }
        return {"payment_url": url, "params": params}

async def create_order(user_id: int, order_type: str, stars_amount: Decimal, rate: Decimal) -> dict:
    """Create a new order in database"""
    supabase = get_supabase()
    uzs_amount = stars_amount * rate
    
    order_data = {
        "user_id": user_id,
        "type": order_type,
        "stars_amount": float(stars_amount),
        "uzs_amount": float(uzs_amount),
        "rate": float(rate),
        "status": "pending"
    }
    
    result = supabase.table("orders").insert(order_data).execute()
    return result.data[0] if result.data else None

async def get_current_rate() -> Decimal:
    """Get current exchange rate for stars"""
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(f"{settings.provider_api_url}/rate", 
                               headers={"Authorization": f"Bearer {settings.provider_api_key}"})
            if r.status_code == 200:
                data = r.json()
                base_rate = Decimal(str(data.get("rate", 1000)))  # Default rate if API fails
            else:
                base_rate = Decimal("1000")  # Fallback rate
    except:
        base_rate = Decimal("1000")  # Fallback rate
    
    # Apply spread
    spread = Decimal(str(settings.spread_default_pct))
    return base_rate * (1 + spread)

async def process_payment_callback(provider: str, data: dict) -> bool:
    """Process payment callback from provider"""
    supabase = get_supabase()
    
    if provider == "payme":
        return await _process_payme_callback(data)
    elif provider == "click":
        return await _process_click_callback(data)
    
    return False

async def _process_payme_callback(data: dict) -> bool:
    # Process PayMe callback
    # Implementation depends on PayMe webhook format
    return True

async def _process_click_callback(data: dict) -> bool:
    # Process Click callback
    # Implementation depends on Click webhook format
    return True
