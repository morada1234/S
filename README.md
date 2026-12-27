# PlayVane — التشغيل

الموقع: https://playvane.pages.dev

## 1) الرفع إلى GitHub
ارفع **كل محتويات** المجلد إلى مستودع عام، بما فيها المجلد المخفي `.github`.
إن لم يظهر على هاتفك، أنشئ الملفين من Add file ← Create new file:
`.github/workflows/build.yml` و `publish.yml` و `youtube-token.yml`
ثم في Settings ← Actions ← General ← Workflow permissions اختر **Read and write**.

## 2) بريد التواصل
ضع بريداً حقيقياً في `contact_email` داخل `config.json` (مطلوب لسياسة الخصوصية وطلبات حقوق الملكية).

## 3) Cloudflare Pages
اربط المستودع باسم المشروع `playvane`. ‏Build command فارغ، و Output directory هو `/`.

## 4) Secrets
Settings ← Secrets and variables ← Actions:

| الاسم | من أين |
|---|---|
| GEMINI_API_KEY | aistudio.google.com |
| YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN | الخطوات أدناه |
| TG_BOT_TOKEN | @BotFather |
| TG_CHAT_ID | أرسل رسالة للبوت ثم افتح `api.telegram.org/bot<TOKEN>/getUpdates` وانسخ chat.id |

### مفاتيح يوتيوب
1. console.cloud.google.com ← فعّل YouTube Data API v3.
2. OAuth consent screen: External، ثم **Publish app** (In production).
3. OAuth client ID من نوع **Desktop app** ← ضع المعرف والسر في YT_CLIENT_ID و YT_CLIENT_SECRET.
4. أضف أيضاً TG_BOT_TOKEN و TG_CHAT_ID، وأرسل رسالة للبوت.
5. Actions ← **youtube-token** ← Run workflow والخانة فارغة: يصلك رابط الموافقة على تيليجرام.
6. افتح الرابط ووافق بحساب القناة. ستفشل صفحة localhost في التحميل، وهذا طبيعي: انسخ عنوانها كاملاً.
7. شغّل youtube-token ثانية والصق العنوان: يصلك Refresh token على تيليجرام.
8. ضعه في YT_REFRESH_TOKEN واحذف الرسالة.

## 5) أول تشغيل (تجربة)
Actions ← publish-video ← Run workflow مع **dry_run مفعّل**. حمّل الفيديو من Artifacts وشاهده.
ثم شغّله مرة أخرى مع إلغاء dry_run للنشر الحقيقي.

## 6) بعدها تلقائياً
- Short يومياً 15:17 UTC، وفيديو طويل كل سبت 16:43 UTC.
- إشعار تيليجرام بعد كل نشر أو عند أي خطأ.
- أضف رابط الموقع في روابط القناة (البايو).

## لقطات اللعب (اختياري ومستحسن)
أرسل مقطعاً للبوت (أقل من 20MB) وفي الوصف اسم اللعبة بالضبط، مثل `Valorant`.
يُستعمل في التشغيل التالي. بدون مقطع يُصنع الفيديو من صور اللعبة.

## اختيارات (Variables)
GEMINI_MODEL، ‏GEMINI_TTS_MODEL، ‏YT_PRIVACY (public / unlisted / private).

## إيقاف النشر
Actions ← publish-video ← ⋯ ← Disable workflow.
