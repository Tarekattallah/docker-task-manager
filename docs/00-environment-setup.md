# 00 — تجهيز بيئة العمل

المشروع متطور داخل Ubuntu على WSL 2، ومساره المحلي:
`/home/altarek/projects/docker-task-manager`.

من Windows يمكن فتحه عبر:
`\\wsl.localhost\Ubuntu\home\altarek\projects\docker-task-manager`.

## الأدوات

- Docker Desktop مع تفعيل WSL Integration لتوزيعة Ubuntu، أو Docker Engine على Linux.
- Docker Compose حديث يدعم `!reset` و`up --wait`. استخدم 2.24.4 أو أحدث.
- Git، وPython 3 لتشغيل اختبار التطبيق، ومحرر مثل VS Code.

نفّذ داخل Ubuntu:

```bash
docker version
docker compose version
git --version
python3 --version
```

وجود Docker CLI وحده لا يكفي؛ يجب أن يظهر قسم Server في `docker version`.
لو ظهر خطأ اتصال، شغّل Docker Desktop وراجع تكامل Ubuntu.

## أول تشغيل

```bash
cp .env.example .env
# عدّل POSTGRES_PASSWORD في .env قبل إنشاء قاعدة البيانات
docker volume create taskflow-postgres-data
docker compose up -d --build --wait
curl -fsS http://localhost:8080/health
```

افتح http://localhost:8080. ملف `.env` خاص بجهازك ولا يدخل Git.
لا تستبدل ملف `.env` الموجود أثناء تحديث مشروع قائم.
