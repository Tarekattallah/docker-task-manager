# 08 — Docker Compose

`compose.yaml` يصف الخدمات والشبكات والـVolume والـHealth Checks
وحدود الموارد وسياسات إعادة التشغيل. اسم المشروع الافتراضي `taskflow`.

```bash
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
docker compose logs -f --tail 50 backend
docker compose restart backend
docker compose down
```

`--wait` ينتظر تحقق Health Checks؛ مجرد حالة Running ليست دليل جاهزية.
`depends_on: condition: service_healthy` يرتب البداية لكنه لا يعيد تشغيل
Backend تلقائيًا عند كل عطل لاحق في قاعدة البيانات.

## ملف النشر

```bash
docker compose -f compose.yaml -f compose.release.yaml config --images
docker compose -f compose.yaml -f compose.release.yaml pull
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait
```

ملف Release يغيّر الصور إلى Docker Hub ويحذف `build` باستخدام `!reset`.
ترتيب `-f` مهم. المسارات النسبية تُحل بالنسبة لملف Compose الأساسي.
يتطلب النشر وجود `backend/init.sql` محليًا حتى عند استخدام الصور المنشورة.

`config --quiet` يتحقق من الإعداد من دون طباعة كلمات المرور.
لا تنشر إخراج `config` الكامل: قد يحتوي قيم أسرار بعد الاستبدال.
لتشغيل بيئة أخرى غيّر اسم المشروع بـ`-p` وكذلك `HOST_PORT`
و`POSTGRES_VOLUME_NAME`؛ تغيير اسم المشروع وحده لا يعزل الـExternal Volume.
