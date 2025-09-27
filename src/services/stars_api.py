import httpx
from ..config import settings

async def fetch_price():
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{settings.provider_api_url}/price", headers={"Authorization": f"Bearer {settings.provider_api_key}"})
        r.raise_for_status()
        return r.json()

async def order_buy(user_id: str, stars: float):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(f"{settings.provider_api_url}/buy", json={"user_id": user_id, "stars": stars},
                              headers={"Authorization": f"Bearer {settings.provider_api_key}"})
        r.raise_for_status()
        return r.json()

async def order_sell(user_id: str, stars: float):
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.post(f"{settings.provider_api_url}/sell", json={"user_id": user_id, "stars": stars},
                              headers={"Authorization": f"Bearer {settings.provider_api_key}"})
        r.raise_for_status()
        return r.json()
