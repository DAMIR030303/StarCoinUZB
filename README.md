# StarCoinUZB Telegram Bot

Telegram Stars sotib olish va sotish uchun bot.

## Features

- ⭐ Telegram Stars sotib olish
- 💰 Telegram Stars sotish  
- 💳 PayMe va Click to'lov tizimlari
- 👥 Referral tizimi
- 🎟 Konkurslar
- 📊 Admin panel

## Deploy to Railway

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new)

## Tez start
1) `.env` faylini yarating:
   ```bash
   cp env_template.txt .env
   ```
   Keyin `.env` faylini ochib, barcha `your_*_here` qiymatlarini haqiqiy qiymatlar bilan almashtiring.

2) Kerakli kutubxonalarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```

3) Dasturni ishga tushiring:
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8000
   ```

4) Telegram webhook sozlang:
   ```
   https://your-app.railway.app/telegram/webhook
   ```

## .env fayli konfiguratsiyasi

Quyidagi o'zgaruvchilarni to'ldiring:

- `BOT_TOKEN` - @BotFather dan olingan Telegram bot token
- `SUPABASE_URL` - Supabase loyiha URL
- `SUPABASE_ANON_KEY` - Supabase anon key
- `SUPABASE_SERVICE_ROLE_KEY` - Supabase service role key
- `PAYME_MERCHANT_ID` - Payme merchant ID
- `PAYME_SECRET_KEY` - Payme secret key
- `CLICK_MERCHANT_ID` - Click merchant ID
- `CLICK_SECRET_KEY` - Click secret key
- `PROVIDER_API_URL` - Provider API URL
- `PROVIDER_API_KEY` - Provider API key
- `ADMIN_IDS` - Admin foydalanuvchilar ID lari (vergul bilan ajratilgan)
- `SENTRY_DSN` - Sentry DSN (ixtiyoriy)

## Papka sxemasi
- src/main.py — Aiogram + FastAPI entrypoint (webhook + REST)
- src/config.py — .env o‘qish
- src/db/supabase_client.py — Supabase bilan aloqa
- src/services/* — payments, stars_api, contests, referrals, antifraud, ledger
- src/handlers/* — user/admin handlerlar
- src/utils/* — logger, keyboards, validators
- src/middlewares/* — logging, throttling
- src/db/migrations — SQL migratsiyalar

## Railway
- Repo'ni Railway ga ulab build qiling (Nixpacks/Docker).
- `WEBHOOK_URL` ni production URLga moslang.
- FastAPI app `GET /healthz` bilan health chek beradi.
