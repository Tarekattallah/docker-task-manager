# 02 — Nginx وBind Mounts

Nginx يقدّم HTML وCSS وJavaScript. النسخة الحالية تضع الملفات داخل Image،
في `/usr/share/nginx/html`، وتعمل بمستخدم غير root على المنفذ 8080.

## تجربة تعليمية مستقلة

نفّذ من جذر المشروع؛ تستخدم التجربة منفذ 3000 ولا تغيّر خدمات Compose:

```bash
docker run -d --name taskflow-bind-demo \
  -p 127.0.0.1:3000:8080 \
  -v "$PWD/frontend:/usr/share/nginx/html:ro" \
  nginx/nginx-unprivileged:alpine
curl -I http://localhost:3000
docker stop taskflow-bind-demo
docker rm taskflow-bind-demo
```

هذه التجربة لعرض الملفات الثابتة فقط؛ إعداد Reverse Proxy الخاص بالمشروع
غير مركّب فيها، وبالتالي لا تتوقع عمل الـAPI.

## مقارنة

| النوع | الاستخدام |
| --- | --- |
| Bind mount | ربط مسار محدد من الجهاز؛ مناسب لتعديل ملفات التطوير |
| Named volume | بيانات تدير Docker مكانها؛ مناسب لقاعدة البيانات |
| COPY داخل Image | نسخة يمكن توزيعها من دون الاعتماد على ملفات واجهة جهاز المطور |

الربط فوق مسار موجود يحجب محتويات الصورة الأصلية في ذلك المسار.
`:ro` يجعل الربط للقراءة فقط؛ لا يجعل كل الحاوية للقراءة فقط.
