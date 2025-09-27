from datetime import datetime, timezone
from typing import List, Optional
from decimal import Decimal
from ..db.supabase_client import get_supabase

async def create_contest(title: str, description: str, reward_stars: Decimal, 
                        max_participants: int = None, end_date: datetime = None) -> dict:
    """Create a new contest"""
    supabase = get_supabase()
    
    contest_data = {
        "title": title,
        "description": description,
        "reward_stars": float(reward_stars),
        "max_participants": max_participants,
        "end_date": end_date.isoformat() if end_date else None,
        "status": "draft"
    }
    
    result = supabase.table("contests").insert(contest_data).execute()
    return result.data[0] if result.data else None

async def get_active_contests() -> List[dict]:
    """Get all active contests"""
    supabase = get_supabase()
    now = datetime.now(timezone.utc).isoformat()
    
    result = supabase.table("contests").select("*").eq("status", "active").lt("start_date", now).execute()
    return result.data or []

async def join_contest(contest_id: str, user_id: int, submission_text: str = None, 
                      submission_media: str = None) -> bool:
    """Join a contest"""
    supabase = get_supabase()
    
    # Check if user already joined
    existing = supabase.table("contest_participants").select("id").eq("contest_id", contest_id).eq("user_id", user_id).execute()
    if existing.data:
        return False
        
    # Check contest capacity
    contest = supabase.table("contests").select("max_participants").eq("id", contest_id).single().execute()
    if contest.data and contest.data.get("max_participants"):
        participants_count = supabase.table("contest_participants").select("id", count="exact").eq("contest_id", contest_id).execute()
        if participants_count.count >= contest.data["max_participants"]:
            return False
    
    # Join contest
    participant_data = {
        "contest_id": contest_id,
        "user_id": user_id,
        "submission_text": submission_text,
        "submission_media": submission_media
    }
    
    result = supabase.table("contest_participants").insert(participant_data).execute()
    return bool(result.data)

async def select_winners(contest_id: str, winner_user_ids: List[int]) -> bool:
    """Select winners for a contest"""
    supabase = get_supabase()
    
    # Mark winners
    supabase.table("contest_participants").update({"is_winner": True}).eq("contest_id", contest_id).in_("user_id", winner_user_ids).execute()
    
    # End contest
    supabase.table("contests").update({"status": "ended"}).eq("id", contest_id).execute()
    
    # Distribute rewards
    contest = supabase.table("contests").select("reward_stars").eq("id", contest_id).single().execute()
    if contest.data:
        reward_per_winner = Decimal(str(contest.data["reward_stars"])) / len(winner_user_ids)
        
        for user_id in winner_user_ids:
            # Add to balance
            supabase.rpc("increment_user_balance", {
                "user_id": user_id,
                "stars_amount": float(reward_per_winner)
            }).execute()
            
            # Log transaction
            supabase.table("transactions").insert({
                "user_id": user_id,
                "type": "contest_reward",
                "amount_stars": float(reward_per_winner),
                "description": f"Contest reward: {contest_id}",
                "reference_id": contest_id
            }).execute()
    
    return True

async def get_user_contests(user_id: int) -> List[dict]:
    """Get contests where user participated"""
    supabase = get_supabase()
    
    result = supabase.table("contest_participants").select("""
        *,
        contests:contest_id (
            title,
            description,
            reward_stars,
            status,
            created_at
        )
    """).eq("user_id", user_id).execute()
    
    return result.data or []

def create_contest(payload: dict):
    return get_supabase().table("contests").insert(payload).execute()

def draw_contest(contest_id: str):
    # TODO: fetch tickets, build seed, shuffle, pick winners, write winners + proof_hash
    pass
