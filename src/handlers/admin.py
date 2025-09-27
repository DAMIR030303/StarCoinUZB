from aiogram import Router, types, F
from ..config import settings

router = Router()

def is_admin(user_id: int) -> bool:
    """Admin ekanligini tekshirish"""
    return user_id in settings.admin_ids

@router.message(F.text == "/stats")
async def stats_handler(msg: types.Message):
    if not is_admin(msg.from_user.id):
        await msg.answer("❌ Sizda admin huquqi yo'q!")
        return
    
    await msg.answer("📊 Admin statistikasi:\n\n"
                    "👥 Jami foydalanuvchilar: 0\n"
                    "💰 Bugungi savdolar: 0\n"
                    "⭐ Jami Stars: 0")

@router.message(F.text == "/broadcast")  
async def broadcast_handler(msg: types.Message):
    if not is_admin(msg.from_user.id):
        await msg.answer("❌ Sizda admin huquqi yo'q!")
        return
        
    await msg.answer("📢 Broadcast funksiyasi ishlab chiqilmoqda")
