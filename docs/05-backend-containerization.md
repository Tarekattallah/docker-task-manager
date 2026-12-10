# 05 — تشغيل Flask داخل حاوية

الملفات الأساسية:

- `app.py`: HTTP routes والتحقق من المدخلات.
- `database.py`: اتصال PostgreSQL باستخدام psycopg.
- `cache.py`: Redis وكاش قائمة المهام.
- `requirements.txt`: إصدارات المكتبات.

Gunicorn هو أمر التشغيل داخل الصورة، باستخدام Worker واحد ومنفذ 5000.
تشغيل `python app.py` يشغّل خادم Flask التطويري؛ ليس أمر الصورة الافتراضي.

```bash
docker compose logs --tail 50 backend
docker compose exec backend id
docker compose exec backend python -c "import app; print(app.app.url_map)"
curl -fsS http://localhost:8080/health
```

## إعدادات التشغيل

Compose يمرّر متغيرات قاعدة البيانات وRedis. `DB_HOST` مضبوط على
`postgres` و`REDIS_HOST` على `redis` داخل Compose.
`APP_ENV` يظهر في Health Response؛ لا يضيف حماية أو Debug تلقائيًا.

العنوان المطلوب نص بعد إزالة المسافات، بطول من 1 إلى 200 حرف.
JSON غير الصحيح يعيد 400، والمهمة غير الموجودة تعيد 404.
أخطاء PostgreSQL تعيد 503 برسالة عامة.

Health Check يشغّل `SELECT 1` ويتحقق من Redis.
انقطاع Redis يعيد 200 مع `status: degraded`؛ انقطاع قاعدة البيانات يعيد 503.
