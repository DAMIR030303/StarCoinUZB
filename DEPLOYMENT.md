# 🚀 StarCoinUZB Bot - Railway Deploy Guide

Bu qo'llanma orqali dasturni Railway'ga deploy qilishingiz mumkin.

## 📋 Oldindan tayyorgarlik

### 1. Kerakli hisob-kitoblar:
- ✅ [GitHub](https://github.com) hisobi
- ✅ [Railway](https://railway.app) hisobi
- ✅ [Telegram Bot](https://t.me/BotFather) token
- ✅ [Supabase](https://supabase.com) database

### 2. Loyiha fayllarni tekshiring:
- ✅ `railway.json` - Railway konfiguratsiyasi
- ✅ `Procfile` - Railway start command
- ✅ `requirements.txt` - Python dependencies
- ✅ `.env.example` - Environment variables namuna

## 🔧 Deploy qilish jarayoni

### Qadam 1: GitHub Repository yarating

```bash
# GitHub.com'da yangi repository yarating
# Repository nomi: starcoincuzb-bot (yoki boshqa nom)

# Local repository'ni GitHub'ga push qiling:
git remote add origin https://github.com/YOUR_USERNAME/starcoincuzb-bot.git
git branch -M main  
git push -u origin main
```

### Qadam 2: Railway'da proyekt yarating

1. 🌐 https://railway.app ga o'ting
2. 🔑 GitHub hisobingiz orqali login qiling
3. ➕ "New Project" tugmasini bosing
4. 📂 "Deploy from GitHub repo" ni tanlang
5. 🔍 Repository'ni tanlang (starcoincuzb-bot)
6. ✅ "Deploy Now" tugmasini bosing

### Qadam 3: Environment Variables sozlang

Railway dashboardda **Variables** tabiga o'tib, quyidagi o'zgaruvchilarni qo'shing:

```env
# TELEGRAM BOT
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
WEBHOOK_URL=https://starcoincuzb-production.up.railway.app/telegram/webhook

# DATABASE (Supabase)
SUPABASE_URL=https://abcdefghijk.supabase.co
SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SUPABASE_SERVICE_ROLE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# PAYMENT SYSTEMS
PAYME_MERCHANT_ID=your_payme_merchant_id
PAYME_SECRET_KEY=your_payme_secret_key
CLICK_MERCHANT_ID=your_click_merchant_id
CLICK_SECRET_KEY=your_click_secret_key

# PROVIDER API
PROVIDER_API_URL=https://stars-provider.example.com/api
PROVIDER_API_KEY=your_provider_api_key

# BUSINESS SETTINGS
SPREAD_DEFAULT_PCT=0.12
ORDER_MIN_STARS=5
ORDER_MAX_STARS=10000

# ADMIN SETTINGS
ADMIN_IDS=123456789,987654321

# MONITORING (ixtiyoriy)
SENTRY_DSN=https://your-sentry-dsn
```

### Qadam 4: Deploy statusini kuzating

1. 📊 **Deployments** tabida deploy jarayonini kuzating
2. ✅ Build muvaffaqiyatli tugaganidan keyin, app ishga tushadi
3. 🌐 Railway sizga public URL beradi (masalan: `https://starcoincuzb-production.up.railway.app`)

### Qadam 5: Telegram Webhook sozlang

1. 🔄 `WEBHOOK_URL` o'zgaruvchisini yangi Railway URL bilan yangilang:
   ```
   https://your-app-name.up.railway.app/telegram/webhook
   ```

2. ✅ Variables'ni saqlash va deploy qayta ishga tushirish

## 🧪 Deploy'ni tekshirish

### Health Check:
```bash
curl https://your-app-name.up.railway.app/healthz
# Response: {"ok": true, "status": "running"}
```

### Bot ishlayotganligini tekshirish:
1. 📱 Telegram'da botingizga `/start` yuboring
2. ✅ Bot javob berishi kerak

## 🔧 Troubleshooting

### 1. Build fails
- ✅ `requirements.txt` to'g'ri ekanligini tekshiring
- ✅ Python versiyasi mos ekanligini tekshiring

### 2. Bot javob bermaydi
- ✅ `BOT_TOKEN` to'g'ri ekanligini tekshiring
- ✅ `WEBHOOK_URL` to'g'ri ekanligini tekshiring
- ✅ Railway logs'ni tekshiring

### 3. Database error
- ✅ Supabase credentials to'g'ri ekanligini tekshiring
- ✅ Database migration'lar ishga tushgan ekanligini tekshiring

## 📊 Monitoring

### Railway Dashboard
- 📈 **Metrics** - CPU, Memory, Network
- 📋 **Logs** - Application logs
- ⚙️ **Settings** - Domain, Environment variables

### Optional: Sentry integration
`SENTRY_DSN` o'zgaruvchisini qo'shsangiz, error tracking ishlaydi.

## 🔄 Updates

Kodda o'zgarish qilganingizdan keyin:

```bash
git add .
git commit -m "Update: description of changes"
git push origin main
```

Railway avtomatik ravishda yangi deploy qiladi.

---

## 📞 Yordam

Agar muammolar bo'lsa:
1. 📋 Railway logs'ni tekshiring
2. 🔍 GitHub issues'ga qarang
3. 📧 Develop team bilan bog'laning

**Deploy muvaffaqiyatli!** 🎉