import secrets
import string
from decimal import Decimal
from typing import Optional
from ..db.supabase_client import get_supabase

def generate_referral_code() -> str:
    """Generate unique referral code"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(8))

async def create_user_with_referral(user_id: int, username: str = None, first_name: str = None, 
                                   last_name: str = None, referral_code: str = None) -> dict:
    """Create new user and handle referral logic"""
    supabase = get_supabase()
    
    # Generate unique referral code for new user
    user_referral_code = generate_referral_code()
    while True:
        existing = supabase.table("users").select("id").eq("referral_code", user_referral_code).execute()
        if not existing.data:
            break
        user_referral_code = generate_referral_code()
    
    # Find referrer if referral code provided
    referrer_id = None
    if referral_code:
        referrer = supabase.table("users").select("id").eq("referral_code", referral_code).single().execute()
        if referrer.data:
            referrer_id = referrer.data["id"]
    
    # Create user
    user_data = {
        "id": user_id,
        "username": username,
        "first_name": first_name,
        "last_name": last_name,
        "referral_code": user_referral_code,
        "referred_by": referrer_id
    }
    
    user_result = supabase.table("users").upsert(user_data).execute()
    
    # Give referral bonus if there's a referrer
    if referrer_id:
        await give_referral_bonus(referrer_id, user_id, "registration")
    
    return user_result.data[0] if user_result.data else None

async def give_referral_bonus(referrer_id: int, referred_id: int, reward_type: str) -> bool:
    """Give referral bonus to referrer"""
    supabase = get_supabase()
    
    # Check if bonus already given
    existing = supabase.table("referral_rewards").select("id").eq("referrer_id", referrer_id).eq("referred_id", referred_id).eq("reward_type", reward_type).execute()
    if existing.data:
        return False
    
    # Determine reward amount
    reward_amount = Decimal("10") if reward_type == "registration" else Decimal("50")  # registration: 10 stars, first_purchase: 50 stars
    
    # Create reward record
    reward_data = {
        "referrer_id": referrer_id,
        "referred_id": referred_id,
        "reward_type": reward_type,
        "reward_amount": float(reward_amount),
        "status": "paid"
    }
    
    supabase.table("referral_rewards").insert(reward_data).execute()
    
    # Add to referrer balance
    supabase.rpc("increment_user_balance", {
        "user_id": referrer_id,
        "stars_amount": float(reward_amount)
    }).execute()
    
    # Log transaction
    supabase.table("transactions").insert({
        "user_id": referrer_id,
        "type": "referral_bonus",
        "amount_stars": float(reward_amount),
        "description": f"Referral bonus: {reward_type}",
        "reference_id": str(referred_id)
    }).execute()
    
    return True

async def get_user_referrals(user_id: int) -> dict:
    """Get user's referral statistics"""
    supabase = get_supabase()
    
    # Get referrals count
    referrals = supabase.table("users").select("id,first_name,username,created_at").eq("referred_by", user_id).execute()
    
    # Get total rewards
    rewards = supabase.table("referral_rewards").select("reward_amount,reward_type").eq("referrer_id", user_id).eq("status", "paid").execute()
    
    total_earned = sum(r["reward_amount"] for r in rewards.data) if rewards.data else 0
    
    return {
        "referrals": referrals.data or [],
        "total_referrals": len(referrals.data) if referrals.data else 0,
        "total_earned": total_earned,
        "rewards_breakdown": rewards.data or []
    }

async def get_user_by_id(user_id: int) -> Optional[dict]:
    """Get user by ID"""
    supabase = get_supabase()
    result = supabase.table("users").select("*").eq("id", user_id).single().execute()
    return result.data if result.data else None

async def update_user_balance(user_id: int, stars_delta: Decimal = None, uzs_delta: Decimal = None) -> bool:
    """Update user balance"""
    supabase = get_supabase()
    
    updates = {}
    if stars_delta is not None:
        updates["balance_stars"] = f"balance_stars + {float(stars_delta)}"
    if uzs_delta is not None:
        updates["balance_uzs"] = f"balance_uzs + {float(uzs_delta)}"
    
    if updates:
        # This would need a custom RPC function in Supabase for atomic updates
        supabase.rpc("update_user_balance", {
            "user_id": user_id,
            "stars_delta": float(stars_delta) if stars_delta else 0,
            "uzs_delta": float(uzs_delta) if uzs_delta else 0
        }).execute()
        return True
    
    return False

def register_referral(inviter_tg_id: int, invitee_tg_id: int):
    sb = get_supabase()
    return sb.table("referrals").insert({"inviter_tg_id": inviter_tg_id, "invitee_tg_id": invitee_tg_id}).execute()
