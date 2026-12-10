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

```bash
bash scripts/release.sh build altarek0attallah 1.0.1
# بعد الاختبارات وتسجيل الدخول إلى الحساب الصحيح:
bash scripts/release.sh push altarek0attallah 1.0.1
```

لا تنفذ Push إلا عند اختيار نشر الإصدار. صور 1.0.0 موجودة،
لكنها لا تحتوي التعديلات المحلية الجديدة.

## GitHub

1. راجع `git status --short` و`git check-ignore .env`.
2. تأكد من أن الملفات المضافة لا تشمل `.env` أو Backups.
3. أنشئ أول Commit بعد المراجعة.
4. أنشئ Repository بالحساب والاسم ومستوى الظهور المطلوبين.
5. اربط عنوانه بـ`git remote add origin REPOSITORY_URL` ثم `git push -u origin main`.

Workflow `.github/workflows/ci.yaml` يبني ويختبر الخدمات ببيانات مؤقتة على GitHub.
لا ينشر صورًا ولا يحتاج Docker Hub Token؛ التشغيل الفعلي على GitHub ينتظر أول Push.

## حالة التسليم

- إعدادات Source وRegistry، README، وأدلة التعلم موجودة.
- النشر الجديد وGitHub Push خطوتان منفصلتان عن التجهيز المحلي.
- لقطات الشاشة اختيارية ولم تُضف بعد؛ راجع screenshots/README.md.
- لم يُختر License للمصدر؛ اختره قبل إعادة توزيع الكود بشروط محددة.
