# 07 — Redis Cache-Aside

`GET /api/tasks` يبحث عن المفتاح `taskflow:tasks`:

1. المفتاح موجود: يعيد JSON مع `X-Cache: HIT`.
2. المفتاح غير موجود: يقرأ PostgreSQL ويخزّن النتيجة لمدة `CACHE_TTL`،
   ويعيد `X-Cache: MISS`.

طلبات إنشاء وتعديل وتبديل وحذف المهام تبطل الكاش بعد نجاح Transaction.
قراءة مهمة واحدة لا تستخدم الكاش.

```bash
curl -sD - http://localhost:8080/api/tasks -o /dev/null
curl -sD - http://localhost:8080/api/tasks -o /dev/null
docker compose exec redis redis-cli TTL taskflow:tasks
docker compose exec redis redis-cli INFO memory
```

قد يكون الطلب الأول HIT لو الكاش موجود بالفعل.
الإعداد الحالي: حد بيانات Redis يبلغ 64MB، مع `allkeys-lru`،
وحد ذاكرة الحاوية 128MB. الفرق يترك مساحة لعمليات Redis الإضافية.

## فشل الكاش

أخطاء اتصال Redis لا توقف CRUD؛ التطبيق يرجع لقاعدة البيانات.
Health Response يصبح `degraded` مع HTTP 200.
Compose ينتظر Redis Healthy أثناء الإقلاع الأول، رغم دعم الفشل أثناء التشغيل.

Redis هنا لا يحتفظ Snapshot أو AOF. ليس مصدر الحقيقة ولا بديلًا لـPostgreSQL.
الإبطال بسيط ومناسب للتجربة؛ القراءات والكتابات المتزامنة أو عودة Redis بعد
انقطاع قد تعرض بيانات قديمة حتى TTL. تصميم إنتاجي يحتاج ضمانات أقوى.
