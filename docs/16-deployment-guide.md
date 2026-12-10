# 16 — دليل التشغيل والتسليم

## تشغيل محلي من المصدر

بعد Clone، نفذ من جذر المشروع:

```bash
cp .env.example .env
# اضبط POSTGRES_PASSWORD بكلمة قوية قبل أول تشغيل
docker volume create taskflow-postgres-data
docker compose config --quiet
docker compose up -d --build --wait
python3 scripts/smoke-test.py
```

Smoke Test ينشئ مهمة مؤقتة ويحذفها، ويختبر CRUD والكاش والمدخلات وترويسات الأمان.
لنتائج مستقرة، نفذه على نسخة اختبار لا يستخدمها أشخاص آخرون.

## تشغيل صور Docker Hub

يجب وجود ملفات المشروع، وبالأخص `backend/init.sql`.
بعد تجهيز `.env` والـVolume:

```bash
docker compose -f compose.yaml -f compose.release.yaml pull
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait
curl -fsS http://localhost:8080/health
```

لإصدار جديد اضبط `IMAGE_TAG` قبل pull. لا تحتاج down أولًا؛
Compose يعيد إنشاء الخدمات المتغيرة. خذ Backup قبل ترقية قاعدة البيانات.

## إصدار 1.0.1

صور Frontend وBackend للإصدار 1.0.1 منشورة بالفعل على حساب
`altarek0attallah`. اضبط `IMAGE_TAG=1.0.1` في ملف `.env`
واستخدم أوامر pull وup أعلاه لتحديث بيئة موجودة دون بناء محلي.

احتفظ باسم الـVolume وكلمة مرور القاعدة الحاليين. تغيير Tag لا يحتاج
قاعدة جديدة أو حذف بيانات.

## GitHub

1. راجع `git status --short` و`git check-ignore .env`.
2. تأكد من أن الملفات المضافة لا تشمل `.env` أو Backups.
3. أنشئ أول Commit بعد المراجعة.
4. أنشئ Repository بالحساب والاسم ومستوى الظهور المطلوبين.
5. اربط عنوانه بـ`git remote add origin REPOSITORY_URL` ثم `git push -u origin main`.

Workflow `.github/workflows/ci.yaml` يبني ويختبر الخدمات ببيانات مؤقتة على GitHub.
لا ينشر صورًا ولا يحتاج Docker Hub Token. التشغيل الأول على GitHub نجح بعد أول Push.

## حالة التسليم

- إعدادات Source وRegistry، README، وأدلة التعلم موجودة.
- صور 1.0.1 منشورة على Docker Hub، والمشروع مرفوع على GitHub.
- لقطات الشاشة اختيارية ولم تُضف بعد؛ راجع screenshots/README.md.
- لم يُختر License للمصدر؛ اختره قبل إعادة توزيع الكود بشروط محددة.
