# 09 — Nginx Reverse Proxy

`frontend/default.conf` يقدّم الملفات الثابتة، ويمرر
`/api/` و`/health` إلى `backend:5000`.
استخدام نفس الأصل يسمح للواجهة باستدعاء `/api/tasks` دون إعداد CORS.

```bash
docker compose exec frontend nginx -t
curl -I http://localhost:8080/
curl -sD - http://localhost:8080/api/tasks -o /dev/null
curl -fsS http://localhost:8080/health
```

## إعدادات مهمة

- الاستماع على 8080 يسمح بالتشغيل دون root.
- resolver بعنوان `127.0.0.11` هو DNS الداخلي لـDocker.
- حد جسم الطلب 1MB، ومهلة الاتصال بالخلفية 5 ثوان.
- تمرير Host وX-Forwarded-* يساعد الخلفية على معرفة أصل الطلب.
- إخفاء إصدار Nginx ورفض تضمين الصفحة داخل Frame.
- Content Security Policy تسمح افتراضيًا بموارد نفس الأصل.
- ردود API تحمل `Cache-Control: no-store`؛ هذا مستقل عن كاش Redis.

في سلوك Nginx التقليدي، تعريف `add_header` داخل location يوقف وراثة
ترويسات المستوى الأعلى. لذلك ترويسات الأمان مكررة صراحة في مسار API.

بعد تعديل الإعداد، أعد بناء Frontend وأعد إنشاء الحاوية؛ الملف منسوخ
داخل الصورة وليس Bind Mount في بيئة التشغيل الحالية.
