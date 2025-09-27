from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ Stars olish", callback_data="buy_stars"),
         InlineKeyboardButton(text="💰 Stars sotish", callback_data="sell_stars")],
        [InlineKeyboardButton(text="📊 Hisobim", callback_data="account"),
         InlineKeyboardButton(text="🎟 Konkurslar", callback_data="contests")],
        [InlineKeyboardButton(text="👥 Referal", callback_data="referral"),
         InlineKeyboardButton(text="🏆 Reyting", callback_data="leaderboard")]
    ])
