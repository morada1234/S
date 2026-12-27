# PlayVane — المرحلة الأولى (الموقع بالإنجليزية)

## أولاً: عدّل config.json
ضع بريدك في contact_email، ورابط موقعك في base_url، ثم أعد البناء (`python3 build.py`).
بدون حاسوب: عدّل الملف على GitHub، والـ workflow المرفق يعيد البناء تلقائياً.

## 1) GitHub
أنشئ مستودعاً وارفع **محتويات** المجلد (index.html في الجذر). تأكد من رفع مجلد .github؛ إن لم يظهر، أنشئ الملف `.github/workflows/build.yml` يدوياً.

## 2) Cloudflare Pages
Workers & Pages ← Create ← Pages ← اربط المستودع. اترك Build command فارغاً، و Output directory هو `/`.
ستحصل على رابط مثل name.pages.dev. ضعه في config.json.

## 3) Adsterra
أضف الموقع بعد أن يصبح على الإنترنت ببريد حقيقي. (الأفضل بدومينك النهائي إن كان جاهزاً.)

## 4) مفاتيح يوتيوب
1. console.cloud.google.com ← مشروع جديد ← فعّل YouTube Data API v3.
2. شاشة موافقة OAuth: External، وأضف روابط /privacy/ و /terms/.
3. انشر التطبيق **In production** (في وضع Testing تنتهي صلاحية الرمز بعد 7 أيام).
4. Credentials ← OAuth client ID ← Web application، وأضف Redirect URI:
   `https://developers.google.com/oauthplayground`
5. افتح OAuth Playground ← الترس ← Use your own OAuth credentials ← ضع المعرف والسر.
6. اختر النطاق `https://www.googleapis.com/auth/youtube.upload` ← Authorize ← سجّل بحساب القناة (سيظهر تحذير تطبيق غير موثق، وهو متوقع لتطبيقك الخاص).
7. Exchange authorization code for tokens ← انسخ Refresh token.
8. القناة: فعّل الميزات المتقدمة، وأضف رابط الموقع في روابط القناة.

## 5) باقي المفاتيح
- Gemini: aistudio.google.com ← Get API key.
- Telegram: راسل @BotFather ← /newbot.

احفظ كل المفاتيح في Settings ← Secrets and variables ← Actions. لا تضعها في أي ملف.
