# 15 — REST API

الأساس المحلي: `http://localhost:8080`. الطلبات JSON.
شكل المهمة: `{"id":1,"title":"Learn Docker","completed":false}`.
حقل created_at موجود في القاعدة ولا يعاد في ردود المهام الحالية.

| Method | المسار | النجاح | التفاصيل |
| --- | --- | --- | --- |
| GET | /health | 200 | اتصال القاعدة والكاش |
| GET | /api/tasks | 200 | قائمة مرتبة بالـid مع X-Cache |
| GET | /api/tasks/ID | 200 | مهمة واحدة |
| POST | /api/tasks | 201 | إنشاء title |
| PUT | /api/tasks/ID | 200 | تغيير title فقط |
| PATCH | /api/tasks/ID/toggle | 200 | عكس completed |
| DELETE | /api/tasks/ID | 204 | حذف بلا جسم رد |

```bash
curl -i http://localhost:8080/health
curl -i http://localhost:8080/api/tasks
curl -i -X POST http://localhost:8080/api/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Learn Docker"}'
# استخدم id المعاد من الإنشاء بدل 1 في الأمثلة التالية
curl -i -X PUT http://localhost:8080/api/tasks/1 \
  -H 'Content-Type: application/json' -d '{"title":"Learn Compose"}'
curl -i -X PATCH http://localhost:8080/api/tasks/1/toggle
curl -i -X DELETE http://localhost:8080/api/tasks/1
```

## الأخطاء والحدود

- 400: JSON ليس Object، أو title ليس نصًا صالحًا بطول 1–200 بعد Trim.
- 404: ID صحيح رقميًا لكنه غير موجود.
- 503: قاعدة البيانات غير متاحة.
- 413: Nginx يرفض جسم طلب أكبر من 1MB.

الفلاتر والإحصائيات محسوبة في المتصفح؛ لا توجد Query Parameters للفلترة
ولا Pagination أو Authentication في الـAPI الحالي.
Redis غير متاح: Health يعيد 200 مع degraded وتستمر قراءات وكتابات القاعدة.
