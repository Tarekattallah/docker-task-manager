# 06 — PostgreSQL والتخزين المستمر

المشروع يستخدم External Named Volume افتراضيًا باسم
`taskflow-postgres-data`. يجب إنشاؤه قبل أول تشغيل:

```bash
docker volume create taskflow-postgres-data
docker volume inspect taskflow-postgres-data
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"'
```

`backend/init.sql` مركّب للقراءة فقط في مجلد التهيئة.
يعمل عند تهيئة مجلد بيانات فارغ فقط؛ تعديل الملف لا يحدّث قاعدة قائمة.
متغيرات POSTGRES الخاصة بالاسم والمستخدم وكلمة المرور تهيئ قاعدة جديدة؛
تغييرها في `.env` لا يغيّر حسابات قاعدة موجودة.

## Backup وRestore

```bash
mkdir -p backups
docker compose exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > backups/taskflow.sql
```

النسخة قد تحتوي بيانات شخصية؛ مجلد `backups/` مستبعد من Git.
استعدها إلى قاعدة جديدة أو بيئة اختبار محددة، بعد مراجعة محتواها:

```bash
docker compose exec -T postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < backups/taskflow.sql
```

لا تنفذ الاستعادة فوق قاعدة مستخدمة بدون خطة؛ قد تتعارض الجداول والبيانات.
`docker compose down` لا يحذف الـExternal Volume.
متغير `POSTGRES_VOLUME_NAME` يسمح بإنشاء بيئة مستقلة للاختبار.
