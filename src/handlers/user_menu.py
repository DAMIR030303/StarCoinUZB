from aiogram import Router, types, F
from aiogram.filters import Command
from ..utils.keyboards import main_menu_kb
from ..config import settings

router = Router()

@router.message(Command("start"))
async def start_handler(msg: types.Message):
    """Bot ishga tushganda birinchi xabar"""
    await msg.answer(
        f"Salom {msg.from_user.first_name}! 👋\n\n"
        "StarCoinUZB botiga xush kelibsiz!\n"
        "Bu yerda siz Telegram Stars sotib olish va sotishingiz mumkin.",
        reply_markup=main_menu_kb()
    )

@router.message(F.text=="Menu")
async def show_menu(msg: types.Message):
    await msg.answer("Asosiy menyu:", reply_markup=main_menu_kb())

# Callback query handlerlar
@router.callback_query(F.data == "buy_stars")
async def buy_stars_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "⭐ Stars olish\n\n"
        "Qancha Stars sotib olmoqchisiz?\n"
        f"Minimal: {settings.order_min_stars}\n"
        f"Maksimal: {settings.order_max_stars}"
    )
    await callback.answer()

@router.callback_query(F.data == "sell_stars")
async def sell_stars_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "💰 Stars sotish\n\n"
        "Qancha Stars sotmoqchisiz?\n"
        "Hisobingizdagi Stars miqdorini tekshiring."
    )
    await callback.answer()

@router.callback_query(F.data == "account")
async def account_handler(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "💳 Hisobingiz\n\n"
        "UZS balans: 0 so'm\n"
        "Stars balans: 0 ⭐"
    )
    await callback.answer()

@router.callback_query(F.data == "contests")
async def contests_handler(callback: types.CallbackQuery):
    await callback.message.edit_text("🎟 Konkurslar hozircha mavjud emas")
    await callback.answer()

@router.callback_query(F.data == "referral")
async def referral_handler(callback: types.CallbackQuery):
    await callback.message.edit_text("👥 Referal sistema ishlab chiqilmoqda")
    await callback.answer()

@router.callback_query(F.data == "leaderboard")
async def leaderboard_handler(callback: types.CallbackQuery):
    await callback.message.edit_text("🏆 Reyting tez orada")
    await callback.answer()
