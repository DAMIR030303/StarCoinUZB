# 🚀 Railway Deploy - READY TO GO!

## ✅ Repository Information
- **GitHub URL:** https://github.com/DAMIR030303/StarCoinUZB
- **Branch:** master
- **Status:** ✅ All files uploaded

## 🎯 Next Steps - Railway Deployment

### Step 1: Railway'ga o'ting
1. Brauzerda oching: https://railway.app
2. "Login with GitHub" tugmasini bosing

### Step 2: Yangi proyekt yarating
1. "New Project" tugmasini bosing
2. "Deploy from GitHub repo" ni tanlang
3. "DAMIR030303/StarCoinUZB" repository'ni tanlang
4. "Deploy Now" tugmasini bosing

### Step 3: Environment Variables sozlang
Railway dashboard'da **Variables** bo'limiga o'tib, quyidagi o'zgaruvchilarni qo'shing:

```env
# REQUIRED - MUHIM
BOT_TOKEN=your_telegram_bot_token_here
WEBHOOK_URL=https://your-app-name.up.railway.app/telegram/webhook

# DATABASE
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key

# PAYMENT SYSTEMS (Optional for testing)
PAYME_MERCHANT_ID=test_merchant_id
PAYME_SECRET_KEY=test_secret_key
CLICK_MERCHANT_ID=test_click_merchant
CLICK_SECRET_KEY=test_click_secret

# PROVIDER API (Optional for testing)
PROVIDER_API_URL=https://api.example.com
PROVIDER_API_KEY=test_api_key

# SETTINGS
SPREAD_DEFAULT_PCT=0.12
ORDER_MIN_STARS=5
ORDER_MAX_STARS=10000
ADMIN_IDS=YOUR_TELEGRAM_USER_ID

# MONITORING (Optional)
SENTRY_DSN=
```

### Step 4: Deploy'ni kuzating
1. **Deployments** tabida build jarayonini kuzating
2. Build muvaffaqiyatli tugaganidan keyin URL paydo bo'ladi
3. URL ni `WEBHOOK_URL` ga qo'ying va qayta deploy qiling

### Step 5: Test qiling
1. Railway URL'ni oching: `https://your-app.up.railway.app/healthz`
2. `{"ok": true, "status": "running"}` javobini kutang
3. Telegram botingizga `/start` yuboring

## 🔧 Configuration Files (Already Ready!)
- ✅ `railway.json` - Railway build configuration
- ✅ `Procfile` - Start command
- ✅ `requirements.txt` - Python dependencies
- ✅ `.gitignore` - Git ignore rules

## 📞 Support
Agar deploy'da muammo bo'lsa:
1. Railway logs'ni tekshiring
2. Environment variables to'g'ri kiritilganligini tekshiring
3. BOT_TOKEN va WEBHOOK_URL eng muhim!

**DEPLOY QILING VA ISHLATIB KO'RING!** 🎉