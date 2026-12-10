# Docker Commands Cheat Sheet

نفذ أوامر Compose من جذر المشروع داخل Ubuntu.

| الهدف | الأمر |
| --- | --- |
| نسخة المحرك | docker version |
| نسخة Compose | docker compose version |
| الصور | docker image ls |
| الحاويات العاملة | docker ps |
| كل الحاويات | docker ps -a |
| فحص إعدادات دون أسرار | docker compose config --quiet |
| إنشاء تخزين المشروع | docker volume create taskflow-postgres-data |
| بناء وتشغيل وانتظار الجاهزية | docker compose up -d --build --wait |
| حالة الخدمات | docker compose ps |
| آخر Logs | docker compose logs --tail 80 |
| متابعة Backend | docker compose logs -f backend |
| مستخدم Backend | docker compose exec backend id |
| مستخدم Frontend | docker compose exec frontend id |
| صلاحية إعداد Nginx | docker compose exec frontend nginx -t |
| ذاكرة وCPU | docker compose stats --no-stream |
| الصحة | curl -fsS http://localhost:8080/health |
| ترويسات الكاش | curl -sD - http://localhost:8080/api/tasks -o /dev/null |
| اختبارات التطبيق | python3 scripts/smoke-test.py |
| شبكات Docker | docker network ls |
| شبكة البيانات | docker network inspect taskflow_data-network |
| Volumes | docker volume ls |
| تفاصيل Volume | docker volume inspect taskflow-postgres-data |
| استهلاك قرص Docker | docker system df |
| إيقاف مع الاحتفاظ بالحاويات | docker compose stop |
| استئناف الحاويات | docker compose start |
| حذف حاويات وشبكات المشروع | docker compose down |

## Registry

```bash
docker login
bash scripts/release.sh build altarek0attallah 1.0.1
# نشر الصور فعليًا:
bash scripts/release.sh push altarek0attallah 1.0.1

docker compose -f compose.yaml -f compose.release.yaml config --images
docker compose -f compose.yaml -f compose.release.yaml pull
docker compose -f compose.yaml -f compose.release.yaml up -d --no-build --wait
```

لا تستخدم prune أو volume rm على بيانات المشروع المستخدمة.
down -v لا يحذف External Volume، لكنه يحذف Volumes أخرى يديرها Compose.
لا تشارك config كاملًا أو inspect كاملًا دون مراجعة؛ قد يكشف متغيرات سرية.
