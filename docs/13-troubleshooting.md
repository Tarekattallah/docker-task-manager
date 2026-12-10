# 13 — حل المشكلات

| العرض | السبب المحتمل | الفحص |
| --- | --- | --- |
| Cannot connect to Docker daemon | Docker غير شغال أو WSL Integration | docker version |
| External volume not found | Volume لم يُنشأ | docker volume create taskflow-postgres-data |
| Port already allocated | 8080 مستخدم | غيّر HOST_PORT في .env |
| Backend غير Healthy | اتصال PostgreSQL أو إعداداته | docker compose logs --tail 80 backend |
| password authentication failed | كلمة المرور لا تطابق قاعدة موجودة | راجع بيانات القاعدة الأصلية |
| Nginx 502 | Backend غير جاهز أو عنوان DNS | راجع logs و/health |
| X-Cache دائمًا MISS | Redis غير متاح أو TTL قصير | /health وredis-cli TTL |
| pull access denied | اسم حساب أو Tag خاطئ أو صورة خاصة | config --images ثم docker login |
| جدول tasks غير موجود | init.sql لم يُنفذ على Volume قائم | فحص الجداول والـSQL بدون حذف البيانات |

```bash
docker compose ps
docker compose logs --tail 80
docker compose config --quiet
curl -sS http://localhost:8080/health
docker compose exec frontend nginx -t
```

لا تنشر logs قبل التأكد من خلوّها من البيانات الحساسة.
لا تعالج مشكلة كلمة مرور بحذف Volume؛ تغيير `.env` لا يعيد تهيئة القاعدة.

لو ظهرت ملفات CRLF في سكربت Bash، شغّله من Ubuntu وتأكد من تطبيق
`.gitattributes`. لو الملف التنفيذي لا يعمل، استخدم `bash scripts/release.sh`.

اختبارات Smoke تختبر الحالة الفعلية. شغّلها على بيئة معزولة لتجنب تداخل
الكاش مع مستخدم يغيّر المهام أثناء الاختبار.
