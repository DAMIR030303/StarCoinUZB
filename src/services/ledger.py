from decimal import Decimal
from typing import List, Optional
from datetime import datetime, timedelta
from ..db.supabase_client import get_supabase

async def log_transaction(user_id: int, transaction_type: str, amount_uzs: Decimal = None, 
                         amount_stars: Decimal = None, description: str = None, 
                         reference_id: str = None) -> dict:
    """Log a transaction to the ledger"""
    supabase = get_supabase()
    
    transaction_data = {
        "user_id": user_id,
        "type": transaction_type,
        "amount_uzs": float(amount_uzs) if amount_uzs else 0,
        "amount_stars": float(amount_stars) if amount_stars else 0,
        "description": description,
        "reference_id": reference_id
    }
    
    result = supabase.table("transactions").insert(transaction_data).execute()
    return result.data[0] if result.data else None

async def get_user_transactions(user_id: int, limit: int = 50, offset: int = 0) -> List[dict]:
    """Get user's transaction history"""
    supabase = get_supabase()
    
    result = supabase.table("transactions").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(limit).offset(offset).execute()
    return result.data or []

async def get_user_balance(user_id: int) -> dict:
    """Get user's current balance"""
    supabase = get_supabase()
    
    result = supabase.table("users").select("balance_uzs,balance_stars").eq("id", user_id).single().execute()
    if result.data:
        return {
            "balance_uzs": Decimal(str(result.data["balance_uzs"])),
            "balance_stars": Decimal(str(result.data["balance_stars"]))
        }
    return {"balance_uzs": Decimal("0"), "balance_stars": Decimal("0")}

async def get_transaction_summary(user_id: int, days: int = 30) -> dict:
    """Get transaction summary for user"""
    supabase = get_supabase()
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Get transactions within date range
    result = supabase.table("transactions").select("type,amount_uzs,amount_stars").eq("user_id", user_id).gte("created_at", start_date.isoformat()).execute()
    
    transactions = result.data or []
    
    summary = {
        "total_deposits": 0,
        "total_withdrawals": 0,
        "total_stars_bought": 0,
        "total_stars_sold": 0,
        "total_referral_bonuses": 0,
        "total_contest_rewards": 0
    }
    
    for tx in transactions:
        if tx["type"] == "deposit":
            summary["total_deposits"] += tx["amount_uzs"]
        elif tx["type"] == "withdrawal":
            summary["total_withdrawals"] += tx["amount_uzs"]
        elif tx["type"] == "buy_stars":
            summary["total_stars_bought"] += tx["amount_stars"]
        elif tx["type"] == "sell_stars":
            summary["total_stars_sold"] += tx["amount_stars"]
        elif tx["type"] == "referral_bonus":
            summary["total_referral_bonuses"] += tx["amount_stars"]
        elif tx["type"] == "contest_reward":
            summary["total_contest_rewards"] += tx["amount_stars"]
    
    return summary

def post_entry(user_id: str, currency: str, amount: float, ref_type: str, ref_id: str, direction: str, description: str = ""):
    return get_supabase().table("ledger").insert({
        "user_id": user_id,
        "currency": currency,
        "amount": amount,
        "ref_type": ref_type,
        "ref_id": ref_id,
        "direction": direction,
        "description": description
    }).execute()
