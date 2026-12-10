# 12 — الأمان وحدود المشروع

## الحماية الموجودة

- Frontend UID 101 وBackend UID 10001.
- نظام ملفات التطبيق للقراءة فقط مع `/tmp` مؤقت قابل للكتابة.
- إسقاط جميع Linux capabilities من حاويتي التطبيق.
- `no-new-privileges` وحدود موارد.
- شبكة بيانات داخلية وعدم نشر منفذي PostgreSQL وRedis.
- المنفذ المنشور مربوط بـ127.0.0.1.
- SQL بمعاملات منفصلة، والتحقق من طول العناوين.
- إنشاء نص المهام في المتصفح باستخدام textContent.
- HTTP security headers واستبعاد ملفات الأسرار من Git وBuild Context.

```bash
docker compose exec backend id
docker compose exec frontend id
curl -sD - http://localhost:8080/ -o /dev/null
curl -sD - http://localhost:8080/api/tasks -o /dev/null
git check-ignore .env
```

PostgreSQL وRedis يستخدمان سلوك صورهما الرسمية؛ لا تفترض إسقاط
كل الصلاحيات أو Read-only لكل الخدمات.

## قبل نشر عام

المشروع المحلي لا يوفّر تسجيل دخول أو فصل مهام المستخدمين أو HTTPS
أو Rate Limiting. أي شخص يصل للـAPI يستطيع تعديل المهام.
حضّر هذه الوظائف وإدارة الأسرار ونسخًا احتياطية وخطة استعادة قبل فتحه للعامة.

متغيرات البيئة مناسبة للتجربة لكنها ليست Vault؛ مستخدم لديه صلاحيات Docker
يستطيع قراءتها. لا تضع Access Tokens في README أو صور الشاشة.
المراجعة الحالية ليست تدقيق ثغرات شاملًا أو فحص CVE لكل Dependencies.
