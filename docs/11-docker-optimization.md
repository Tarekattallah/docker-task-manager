# 11 — قياس وتحسين الصور

القياسات التالية محفوظة من تجربة التطوير السابقة، وليست Benchmark:

| الصورة | قبل | بعد |
| --- | ---: | ---: |
| Frontend | 102MB | 91.1MB |
| Backend | 211MB | 228MB |

الخلفية كبرت رغم استخدام Multi-stage؛ لا تصف النتيجة كتقليل لحجمها.
المراحل المتعددة وفرت فصلًا للبناء وتشغيلًا دون root، لكن الحجم يعتمد
على Base Image والمكتبات والطبقات.

```bash
docker image ls
docker history taskflow-backend:4.0
docker system df
docker compose stats --no-stream
```

## قرارات المشروع

- نسخ requirements قبل الكود للاستفادة من Build Cache.
- `pip --no-cache-dir` لمنع الاحتفاظ بكاش التنزيل.
- `.dockerignore` وCOPY لملفات محددة.
- Nginx يضغط النصوص بـgzip.
- Redis يقلل قراءات قائمة المهام من PostgreSQL.
- حدود CPU وMemory وPIDs لكل خدمة.

`docker stats` يقيس الحاويات في لحظة معينة؛ ليس إجمالي استهلاك Docker Desktop،
ولا يكفي لاستنتاج قدرة التطبيق تحت حمل.
تثبيت الإصدارات يسهّل التتبع، لكنه يتطلب متابعة تحديثات الأمان.
