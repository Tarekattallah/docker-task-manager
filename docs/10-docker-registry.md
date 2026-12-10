# 10 — النشر على Docker Hub

الصور المنشورة التي تم التحقق منها يوم 10 ديسمبر 2026:

- [taskflow-frontend:1.0.1](https://hub.docker.com/r/altarek0attallah/taskflow-frontend/tags)
- [taskflow-backend:1.0.1](https://hub.docker.com/r/altarek0attallah/taskflow-backend/tags)

الإصدار `1.0.1` منشور بالفعل. للتعديلات المستقبلية استخدم Tag جديدًا مثل
`1.0.2` بدل استبدال الصور المنشورة بنفس Tag.

## بناء ونشر إصدار

```bash
bash scripts/release.sh build altarek0attallah 1.0.2
# راجع نتائج الاختبار قبل أمر النشر
docker login
bash scripts/release.sh push altarek0attallah 1.0.2
```

خطوة build لا تنشر أي شيء. خطوة push تنشر Frontend وBackend فقط.
الصور مبنية لمعمارية الجهاز؛ لم نختبر صورًا متعددة المعماريات.
لا يستخدم السكربت Tag `latest` تلقائيًا.

## تشغيل الإصدار

اضبط `DOCKERHUB_USERNAME` و`IMAGE_TAG` في `.env`، ثم:

```bash
docker compose -f compose.yaml -f compose.release.yaml config --images
docker compose -f compose.yaml -f compose.release.yaml pull
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait
```

لا حاجة لنشر PostgreSQL أو Redis؛ Compose يستخدم الصور الرسمية.
لا تُرفع بيانات الـVolume أو ملف `.env` مع الصور.
راجع [قواعد دمج Compose الرسمية](https://docs.docker.com/reference/compose-file/merge/)
و[أمر push الرسمي](https://docs.docker.com/reference/cli/docker/compose/push/).
