# 03 — Dockerfiles والصور

## الواجهة

`frontend/Dockerfile` يبدأ من `nginx/nginx-unprivileged:alpine`،
ينسخ الملفات وإعداد Nginx، ويعمل بالمستخدم 101 على المنفذ 8080.

## الخلفية

`backend/Dockerfile` يستخدم مرحلتين:

1. إنشاء virtualenv وتثبيت الإصدارات في `requirements.txt`.
2. نسخ البيئة والكود إلى Runtime يعمل بالمستخدم 10001 وتشغيل Gunicorn.

فصل نسخة المتطلبات عن الكود يساعد Docker على إعادة استخدام طبقات البناء.
Multi-stage لا يضمن صورة أصغر؛ قارن النتائج الفعلية.

```bash
docker compose build
docker image ls
docker history taskflow-backend:4.0
docker image inspect taskflow-frontend:4.0 --format '{{.Config.User}}'
```

## تعليمات مهمة

| التعليمة | الوظيفة |
| --- | --- |
| FROM | اختيار الصورة الأساسية |
| WORKDIR | تحديد مسار العمل |
| COPY | نسخ ملفات من Build Context |
| RUN | تنفيذ خطوة أثناء البناء |
| ENV | متغير افتراضي في الصورة |
| USER | مستخدم التشغيل |
| EXPOSE | توثيق منفذ |
| CMD | أمر التشغيل الافتراضي |

`.dockerignore` يقلل Build Context ويستبعد الأسرار.
الملفات المنسوخة محددة صراحة؛ لا تضف `.env` أو Tokens إلى الصورة.
إصدارات Python مثبتة، لكن Base Image tags قابلة للتغيّر؛ استخدم digests إذا احتجت إعادة بناء متطابقة تمامًا.
